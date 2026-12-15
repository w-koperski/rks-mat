#!/usr/bin/env python3
"""Short-lived read-only Google Calendar v3 -> public schedule snapshot helper.

Only Python standard library is used. Output is the exact public snapshot contract:
{updatedAt, weekdays, trainings[], tournaments[]}.
"""

from __future__ import annotations

import argparse
import fcntl
import json
import logging
import os
import re
import sys
import tempfile
from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Any, Callable, Mapping, NamedTuple
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

WARSAW = ZoneInfo("Europe/Warsaw")
API_BASE = "https://www.googleapis.com/calendar/v3"
DEFAULT_SCHEDULE_PATH = "/data/schedule.json"
USER_AGENT = "rks-mat-schedule-sync/1.0"

WINDOW_DAYS = 365
MAX_PAGES = 10
MAX_EVENTS_PER_CALENDAR = 2000
MAX_RESULTS_PER_PAGE = 2500
MAX_MASTERS = 50
MAX_TRAININGS = 2000
MAX_TOURNAMENTS = 1000
MAX_LINKS_PER_TOURNAMENT = 10
MAX_TITLE_LENGTH = 200
MAX_LINK_LENGTH = 500
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
MAX_SNAPSHOT_BYTES = 2 * 1024 * 1024
HTTP_TIMEOUT = 20

KINDS = {"training", "notice", "cancelled", "moved", "grand-prix"}
SNAPSHOT_KEYS = {"updatedAt", "weekdays", "trainings", "tournaments"}
TRAINING_KEYS = {"title", "start", "end", "kind"}
TOURNAMENT_KEYS = {"title", "start", "end", "links"}
LINK_KEYS = {"label", "url"}

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CALENDAR_ID_RE = re.compile(r"^[A-Za-z0-9._%+@-]{1,256}$")
EVENT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,1024}$")
API_KEY_RE = re.compile(r"[\x21-\x7e]{1,512}$")
URL_RE = re.compile(r"https?://[^\s<>\"']+")
KEY_REDACT_RE = re.compile(r"([?&]key=)[^&\s]+", re.IGNORECASE)
BIDI_OR_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")
WHITESPACE_RE = re.compile(r"\s+")

DAY_INDEX = {"MO": 1, "TU": 2, "WE": 3, "TH": 4, "FR": 5, "SA": 6, "SU": 7}
PROVIDER_HOSTS = (
    "chessarbiter.com",
    "www.chessarbiter.com",
    "chessmanager.com",
    "www.chessmanager.com",
)

# Partial-response field allowlists. Never request organizer, attendees, guests,
# private extended properties or other private/contact fields.
TRAINING_FIELDS = (
    "timeZone,nextPageToken,items(id,status,visibility,summary,start,end,"
    "originalStartTime,recurringEventId)"
)
TOURNAMENT_FIELDS = (
    "timeZone,nextPageToken,items(id,status,visibility,summary,start,end,"
    "originalStartTime,recurringEventId,description,location)"
)
MASTER_FIELDS = "id,status,visibility,start,end,recurrence"
GROUP_RE = re.compile(
    r"(?:^|[^\w])(Open|U(?:8|10|12|14|16|18|20))[\s:\-\(\),]*$",
    re.IGNORECASE,
)


class SyncError(Exception):
    """Safe, non-secret error suitable for operator logs."""


class ValidationError(SyncError):
    """Snapshot or event validation failed."""


class Config(NamedTuple):
    api_key: str
    training_calendar_id: str
    tournament_calendar_id: str
    schedule_path: Path


Fetcher = Callable[[str], dict[str, Any]]


def clean_title(value: Any, fallback: str = "") -> str:
    if not isinstance(value, str):
        return fallback
    text = BIDI_OR_CONTROL_RE.sub(" ", value)
    text = WHITESPACE_RE.sub(" ", text).strip()
    if len(text) > MAX_TITLE_LENGTH:
        text = text[:MAX_TITLE_LENGTH].rstrip()
    return text or fallback


def sanitize_message(message: str, secret: str = "") -> str:
    text = str(message)
    if secret:
        text = text.replace(secret, "[redacted]")
    text = KEY_REDACT_RE.sub(r"\1[redacted]", text)
    text = BIDI_OR_CONTROL_RE.sub(" ", text)
    return text[:500]


def sanitize_url(url: str) -> str | None:
    """Return a validated public ChessArbiter/ChessManager URL or None."""
    if not isinstance(url, str):
        return None
    if url != url.strip():
        return None
    raw = url
    if not raw or len(raw) > MAX_LINK_LENGTH:
        return None
    if any(ch.isspace() or ord(ch) < 0x20 or ord(ch) == 0x7F for ch in raw):
        return None
    if "\\" in raw or "@" in raw:
        return None
    try:
        parts = urlsplit(raw)
        port = parts.port
        host = (parts.hostname or "").lower()
    except ValueError:
        return None
    if parts.scheme.lower() != "https" or port not in (None, 443):
        return None
    if parts.username is not None or parts.password is not None:
        return None
    if not host or not host.isascii():
        return None
    if not all(ch.isalnum() or ch in ".-" for ch in host):
        return None
    if host.startswith(".") or host.endswith(".") or ".." in host:
        return None
    if host not in PROVIDER_HOSTS:
        return None
    # Normalize :443 away and keep only lower-case scheme/host.
    path = parts.path or "/"
    return parts._replace(scheme="https", netloc=host, path=path).geturl()


def extract_safe_links(description: Any, location: Any) -> list[dict[str, str]]:
    text_parts: list[str] = []
    for value in (description, location):
        if isinstance(value, str):
            text_parts.append(value[:20000])
    text = "\n".join(text_parts)
    urls: list[tuple[str, str | None]] = []
    seen: set[str] = set()
    for match in URL_RE.finditer(text):
        raw = match.group(0).rstrip(".,;:!?)]}")
        safe = sanitize_url(raw)
        if safe and safe not in seen:
            seen.add(safe)
            group_match = GROUP_RE.search(
                text[max(0, match.start() - 80) : match.start()]
            )
            group = None
            if group_match:
                token = group_match.group(1)
                group = "Open" if token.casefold() == "open" else token.upper()
            urls.append((safe, group))
            if len(urls) >= MAX_LINKS_PER_TOURNAMENT:
                break
    counts: dict[str, int] = {}
    for url, _ in urls:
        provider = _provider_name(url)
        counts[provider] = counts.get(provider, 0) + 1
    indexes: dict[str, int] = {}
    links: list[dict[str, str]] = []
    for url, group in urls:
        provider = _provider_name(url)
        if counts[provider] > 1:
            if group:
                label = f"{provider} {group}"
            else:
                indexes[provider] = indexes.get(provider, 0) + 1
                label = f"{provider} {indexes[provider]}"
        else:
            label = provider
        links.append({"label": label, "url": url})
    return links


def _provider_name(url: str) -> str:
    host = (urlsplit(url).hostname or "").lower()
    if host == "chessarbiter.com" or host.endswith(".chessarbiter.com"):
        return "ChessArbiter"
    return "ChessManager"


def parse_api_time(obj: Any, field: str) -> tuple[str, Any]:
    if not isinstance(obj, dict):
        raise ValidationError(f"event missing {field}")
    has_date = obj.get("date") is not None
    has_datetime = obj.get("dateTime") is not None
    if has_date == has_datetime:
        raise ValidationError(f"invalid event {field}")
    if has_date:
        raw = obj.get("date")
        if not isinstance(raw, str) or not DATE_RE.fullmatch(raw):
            raise ValidationError(f"invalid event {field}")
        try:
            parsed_date = date.fromisoformat(raw)
        except ValueError:
            raise ValidationError(f"invalid event {field}") from None
        if not (2000 <= parsed_date.year <= 2100):
            raise ValidationError(f"event {field} out of bounds")
        return ("date", parsed_date)
    raw = obj.get("dateTime")
    if not isinstance(raw, str) or len(raw) > 64:
        raise ValidationError(f"invalid event {field}")
    text = raw[:-1] + "+00:00" if raw.endswith(("Z", "z")) else raw
    try:
        parsed_dt = datetime.fromisoformat(text)
    except ValueError:
        raise ValidationError(f"invalid event {field}") from None
    if parsed_dt.tzinfo is None:
        tz_name = obj.get("timeZone")
        tz = WARSAW
        if isinstance(tz_name, str) and tz_name:
            try:
                tz = ZoneInfo(tz_name)
            except Exception:
                raise ValidationError(f"invalid event {field} timezone") from None
        parsed_dt = parsed_dt.replace(tzinfo=tz)
    if not (2000 <= parsed_dt.year <= 2100):
        raise ValidationError(f"event {field} out of bounds")
    return ("datetime", parsed_dt)


def _warsaw_now(now: datetime | None) -> datetime:
    if now is None:
        return datetime.now(WARSAW).replace(microsecond=0)
    if now.tzinfo is None:
        return now.replace(tzinfo=WARSAW).replace(microsecond=0)
    return now.astimezone(WARSAW).replace(microsecond=0)


def _parse_snapshot_datetime(raw: Any) -> datetime:
    if not isinstance(raw, str) or len(raw) > 64 or BIDI_OR_CONTROL_RE.search(raw):
        raise ValidationError("invalid timestamp")
    if "T" not in raw and "t" not in raw:
        raise ValidationError("invalid timestamp")
    text = raw[:-1] + "+00:00" if raw.endswith(("Z", "z")) else raw
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        raise ValidationError("invalid timestamp") from None
    if parsed.tzinfo is None:
        raise ValidationError("timestamp requires offset")
    return parsed


def validate_snapshot(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict) or set(data.keys()) != SNAPSHOT_KEYS:
        raise ValidationError("snapshot must contain exactly the contract fields")
    _parse_snapshot_datetime(data.get("updatedAt"))

    weekdays = data.get("weekdays")
    if not isinstance(weekdays, list) or len(weekdays) > 7:
        raise ValidationError("invalid weekdays")
    previous_day = 0
    for day in weekdays:
        if isinstance(day, bool) or not isinstance(day, int) or not (1 <= day <= 7):
            raise ValidationError("invalid weekdays")
        if day <= previous_day:
            raise ValidationError("weekdays must be unique and sorted")
        previous_day = day

    trainings = data.get("trainings")
    if not isinstance(trainings, list) or len(trainings) > MAX_TRAININGS:
        raise ValidationError("invalid trainings")
    for item in trainings:
        if not isinstance(item, dict) or set(item.keys()) != TRAINING_KEYS:
            raise ValidationError("invalid training entry")
        _validate_title(item.get("title"))
        kind = item.get("kind")
        if kind not in KINDS:
            raise ValidationError("invalid training kind")
        start_raw, end_raw = item.get("start"), item.get("end")
        if not isinstance(start_raw, str) or not isinstance(end_raw, str):
            raise ValidationError("invalid training time")
        start_is_date = DATE_RE.fullmatch(start_raw) is not None
        end_is_date = DATE_RE.fullmatch(end_raw) is not None
        if start_is_date != end_is_date:
            raise ValidationError("training start/end form mismatch")
        if start_is_date:
            try:
                start_d, end_d = (
                    date.fromisoformat(start_raw),
                    date.fromisoformat(end_raw),
                )
            except ValueError:
                raise ValidationError("invalid training date") from None
            if end_d <= start_d:
                raise ValidationError("training end must be after start")
        else:
            start_dt = _parse_snapshot_datetime(start_raw)
            end_dt = _parse_snapshot_datetime(end_raw)
            if end_dt <= start_dt:
                raise ValidationError("training end must be after start")

    tournaments = data.get("tournaments")
    if not isinstance(tournaments, list) or len(tournaments) > MAX_TOURNAMENTS:
        raise ValidationError("invalid tournaments")
    for item in tournaments:
        if not isinstance(item, dict) or set(item.keys()) != TOURNAMENT_KEYS:
            raise ValidationError("invalid tournament entry")
        _validate_title(item.get("title"))
        start_raw, end_raw = item.get("start"), item.get("end")
        if (
            not isinstance(start_raw, str)
            or not isinstance(end_raw, str)
            or not DATE_RE.fullmatch(start_raw)
            or not DATE_RE.fullmatch(end_raw)
        ):
            raise ValidationError("invalid tournament date")
        try:
            start_d, end_d = date.fromisoformat(start_raw), date.fromisoformat(end_raw)
        except ValueError:
            raise ValidationError("invalid tournament date") from None
        if end_d < start_d:
            raise ValidationError("tournament end must not be before start")
        links = item.get("links")
        if not isinstance(links, list) or len(links) > MAX_LINKS_PER_TOURNAMENT:
            raise ValidationError("invalid tournament links")
        for link in links:
            if not isinstance(link, dict) or set(link.keys()) != LINK_KEYS:
                raise ValidationError("invalid tournament link")
            label = link.get("label")
            if (
                not isinstance(label, str)
                or not label.strip()
                or len(label) > 100
                or BIDI_OR_CONTROL_RE.search(label)
            ):
                raise ValidationError("invalid tournament link label")
            url = link.get("url")
            if not isinstance(url, str) or sanitize_url(url) != url:
                raise ValidationError("invalid tournament link url")
    return data


def _validate_title(title: Any) -> None:
    if (
        not isinstance(title, str)
        or not title.strip()
        or len(title) > MAX_TITLE_LENGTH
        or BIDI_OR_CONTROL_RE.search(title)
    ):
        raise ValidationError("invalid title")


def serialize_snapshot(snapshot: dict[str, Any]) -> bytes:
    validate_snapshot(snapshot)
    raw = (
        json.dumps(snapshot, ensure_ascii=False, separators=(",", ":")) + "\n"
    ).encode("utf-8")
    if len(raw) > MAX_SNAPSHOT_BYTES:
        raise ValidationError("snapshot too large")
    return raw


def http_get_json(url: str, *, timeout: float = HTTP_TIMEOUT) -> dict[str, Any]:
    request = Request(
        url, headers={"Accept": "application/json", "User-Agent": USER_AGENT}
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            status = getattr(response, "status", None)
            if status != 200:
                raise SyncError("Google API returned non-200 response")
            raw = response.read(MAX_RESPONSE_BYTES + 1)
    except SyncError:
        raise
    except HTTPError as exc:
        raise SyncError(f"Google API HTTP {exc.code}") from None
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise SyncError(f"Google API connection error ({type(exc).__name__})") from None
    if len(raw) > MAX_RESPONSE_BYTES:
        raise SyncError("Google API response too large")
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise SyncError("Google API returned invalid JSON") from None
    if not isinstance(data, dict):
        raise SyncError("Google API returned unexpected JSON")
    return data


def _calendar_events_url(calendar_id: str, event_id: str | None = None) -> str:
    url = f"{API_BASE}/calendars/{quote(calendar_id, safe='')}/events"
    if event_id is not None:
        url += "/" + quote(event_id, safe="")
    return url


def fetch_calendar_expansion(
    api_key: str,
    calendar_id: str,
    time_min: str,
    time_max: str,
    fields: str,
    fetch_json: Fetcher,
) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    page_token: str | None = None
    pages = 0
    while True:
        pages += 1
        if pages > MAX_PAGES:
            raise SyncError("Google API returned too many pages")
        params: dict[str, str] = {
            "key": api_key,
            "timeMin": time_min,
            "timeMax": time_max,
            "singleEvents": "true",
            "showDeleted": "true",
            "orderBy": "startTime",
            "maxResults": str(MAX_RESULTS_PER_PAGE),
            "timeZone": "Europe/Warsaw",
            "fields": fields,
        }
        if page_token:
            params["pageToken"] = page_token
        url = _calendar_events_url(calendar_id) + "?" + urlencode(params)
        data = fetch_json(url)
        if not isinstance(data, dict):
            raise SyncError("Google API returned unexpected JSON")
        page_items = data.get("items", [])
        if not isinstance(page_items, list):
            raise SyncError("Google API returned invalid items")
        for item in page_items:
            if not isinstance(item, dict):
                raise SyncError("Google API returned invalid event")
            items.append(item)
            if len(items) > MAX_EVENTS_PER_CALENDAR:
                raise SyncError("Google API returned too many events")
        token = data.get("nextPageToken")
        if not token:
            break
        if not isinstance(token, str) or len(token) > 1024:
            raise SyncError("Google API returned invalid page token")
        page_token = token
    return items


def fetch_master(
    api_key: str, calendar_id: str, event_id: str, fetch_json: Fetcher
) -> dict[str, Any]:
    if not isinstance(event_id, str) or not EVENT_ID_RE.fullmatch(event_id):
        raise ValidationError("invalid recurring event id")
    params = {"key": api_key, "fields": MASTER_FIELDS}
    url = _calendar_events_url(calendar_id, event_id) + "?" + urlencode(params)
    master = fetch_json(url)
    if not isinstance(master, dict):
        raise SyncError("Google API returned invalid recurring master")
    return master


def _parse_rrule_weekdays(recurrence: Any) -> tuple[set[int], bool]:
    days: set[int] = set()
    has_weekly = False
    if not isinstance(recurrence, list):
        return days, has_weekly
    for line in recurrence:
        if not isinstance(line, str) or not line.upper().startswith("RRULE:"):
            continue
        for part in line[6:].split(";"):
            if "=" not in part:
                continue
            key, value = part.split("=", 1)
            key = key.strip().upper()
            if key == "FREQ" and value.strip().upper() == "WEEKLY":
                has_weekly = True
            if key == "BYDAY":
                for token in value.split(","):
                    match = re.fullmatch(r"[+-]?\d*([A-Z]{2})", token.strip().upper())
                    if match and match.group(1) in DAY_INDEX:
                        days.add(DAY_INDEX[match.group(1)])
    return days, has_weekly


def _master_info(master: dict[str, Any]) -> dict[str, Any]:
    status = master.get("status", "confirmed")
    if not isinstance(status, str):
        raise ValidationError("invalid recurring master status")
    visibility = master.get("visibility")
    hidden = status in {"cancelled", "tentative"} or (
        visibility is not None and visibility not in {"default", "public"}
    )
    start_kind, start_val = parse_api_time(master.get("start"), "start")
    end_kind, end_val = parse_api_time(master.get("end"), "end")
    if start_kind != end_kind:
        raise ValidationError("recurring master start/end form mismatch")
    duration = end_val - start_val
    if duration <= timedelta(0):
        raise ValidationError("recurring master end must be after start")
    start_day = (
        start_val if start_kind == "date" else start_val.astimezone(WARSAW).date()
    )
    days, has_weekly = _parse_rrule_weekdays(master.get("recurrence"))
    if not days and has_weekly:
        days = {start_day.isoweekday()}
    return {
        "hidden": hidden,
        "kind": start_kind,
        "duration": duration,
        "days": days,
        "weekly": has_weekly,
        "start_day": start_day,
    }


def _format_training_time(kind: str, value: Any) -> str:
    if kind == "date":
        return value.isoformat()
    return value.astimezone(WARSAW).isoformat(timespec="seconds")


def _training_sort_key(entry: dict[str, Any]) -> tuple[Any, ...]:
    start = entry["start"]
    if DATE_RE.fullmatch(start):
        day = date.fromisoformat(start)
        return (
            day,
            0,
            datetime.combine(day, time.min),
            entry["title"].casefold(),
            entry["kind"],
        )
    parsed = datetime.fromisoformat(start).astimezone(WARSAW)
    return (
        parsed.date(),
        1,
        parsed.replace(tzinfo=None),
        entry["title"].casefold(),
        entry["kind"],
    )


def _event_day(kind: str, value: Any) -> date:
    return value if kind == "date" else value.astimezone(WARSAW).date()


def parse_training_events(
    raw_events: list[dict[str, Any]],
    masters: Mapping[str, dict[str, Any]],
    today: date,
) -> tuple[list[dict[str, Any]], list[int]]:
    master_infos = {mid: _master_info(master) for mid, master in masters.items()}
    entries: list[tuple[tuple[Any, ...], dict[str, Any]]] = []
    active_masters: set[str] = set()
    series_last: dict[str, date] = {}
    break_ranges: list[tuple[date, date]] = []

    def mark_series(recurring_id: str, kind: str, value: Any) -> None:
        day_value = _event_day(kind, value)
        previous = series_last.get(recurring_id)
        if previous is None or day_value > previous:
            series_last[recurring_id] = day_value

    for event in raw_events:
        status = event.get("status", "confirmed")
        if not isinstance(status, str):
            raise ValidationError("invalid event status")
        visibility = event.get("visibility")
        if status == "tentative" or (
            visibility is not None and visibility not in {"default", "public"}
        ):
            continue
        original_raw = event.get("originalStartTime")
        start_obj = event.get("start")
        end_obj = event.get("end")
        if (
            status == "cancelled"
            and start_obj is None
            and end_obj is None
            and original_raw is None
        ):
            continue
        recurring_id = event.get("recurringEventId")
        if recurring_id is not None:
            if not isinstance(recurring_id, str) or recurring_id not in master_infos:
                raise ValidationError("missing recurring master")
            if master_infos[recurring_id]["hidden"]:
                continue
        moved = False
        occ_kind, occ_val = None, None

        if status == "cancelled":
            if start_obj is not None and end_obj is not None:
                start_kind, start_val = parse_api_time(start_obj, "start")
                end_kind, end_val = parse_api_time(end_obj, "end")
                if start_kind != end_kind:
                    raise ValidationError("event start/end form mismatch")
            else:
                base_obj = original_raw if original_raw is not None else start_obj
                if base_obj is None:
                    raise ValidationError("cancelled event missing start")
                start_kind, start_val = parse_api_time(base_obj, "start")
                master = master_infos.get(recurring_id) if recurring_id else None
                if start_kind == "date":
                    duration = (
                        master["duration"]
                        if master and master["kind"] == "date"
                        else timedelta(days=1)
                    )
                    end_kind, end_val = "date", start_val + duration
                else:
                    duration = (
                        master["duration"]
                        if master and master["kind"] == "datetime"
                        else timedelta(hours=1)
                    )
                    end_kind, end_val = "datetime", start_val + duration
            if end_val <= start_val:
                raise ValidationError("event end must be after start")
            if recurring_id is not None:
                if original_raw is not None:
                    occ_kind, occ_val = parse_api_time(original_raw, "start")
                else:
                    occ_kind, occ_val = start_kind, start_val
        else:
            start_kind, start_val = parse_api_time(start_obj, "start")
            if end_obj is None and start_kind == "date":
                end_kind, end_val = "date", start_val + timedelta(days=1)
            else:
                end_kind, end_val = parse_api_time(end_obj, "end")
            if start_kind != end_kind:
                raise ValidationError("event start/end form mismatch")
            if end_val <= start_val:
                raise ValidationError("event end must be after start")
            occ_kind, occ_val = start_kind, start_val
            if original_raw is not None and recurring_id is not None:
                original_kind, original_val = parse_api_time(original_raw, "start")
                occ_kind, occ_val = original_kind, original_val
                if original_kind != start_kind:
                    moved = True
                elif start_kind == "date":
                    moved = original_val != start_val
                else:
                    moved = original_val.astimezone(WARSAW) != start_val.astimezone(
                        WARSAW
                    )

        if recurring_id is not None and occ_kind is not None:
            mark_series(recurring_id, occ_kind, occ_val)

        if start_kind == "datetime":
            start_ws = start_val.astimezone(WARSAW)
            end_ws = end_val.astimezone(WARSAW)
            if end_ws.replace(microsecond=0) <= start_ws.replace(microsecond=0):
                raise ValidationError("event duration too short")

        title = clean_title(event.get("summary"), "")
        if status == "cancelled":
            kind = "cancelled"
            fallback = "Odwołane"
        elif "grand prix" in title.casefold():
            kind = "grand-prix"
            fallback = "Grand Prix"
        elif moved:
            kind = "moved"
            fallback = "Przeniesione"
        elif start_kind == "date":
            kind = "notice"
            fallback = ""
        else:
            kind = "training"
            fallback = "Trening"
        title = title or fallback
        if not title:
            continue
        if (
            kind == "notice"
            and start_kind == "date"
            and title.casefold().startswith("przerwa")
        ):
            break_ranges.append((start_val, end_val))
        if recurring_id and kind in {"training", "moved"}:
            active_masters.add(recurring_id)

        entry = {
            "title": title,
            "start": _format_training_time(start_kind, start_val),
            "end": _format_training_time(end_kind, end_val),
            "kind": kind,
        }
        entries.append((_training_sort_key(entry), entry))

    if break_ranges:
        kept = []
        for sort_key, entry in entries:
            if entry["kind"] == "training":
                start_raw = entry["start"]
                entry_day = (
                    date.fromisoformat(start_raw)
                    if DATE_RE.fullmatch(start_raw)
                    else datetime.fromisoformat(start_raw).astimezone(WARSAW).date()
                )
                if any(start <= entry_day < end for start, end in break_ranges):
                    continue
            kept.append((sort_key, entry))
        entries = kept

    entries.sort(key=lambda pair: pair[0])
    trainings = [entry for _, entry in entries]

    weekdays_set: set[int] = set()
    for recurring_id in active_masters:
        info = master_infos.get(recurring_id)
        last_day = series_last.get(recurring_id)
        if (
            info
            and not info["hidden"]
            and info["weekly"]
            and last_day is not None
            and info["start_day"] <= today <= last_day
        ):
            weekdays_set.update(info["days"])
    return trainings, sorted(weekdays_set)


def parse_tournament_events(raw_events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    entries: list[tuple[tuple[Any, ...], dict[str, Any]]] = []
    for event in raw_events:
        status = event.get("status", "confirmed")
        if not isinstance(status, str):
            raise ValidationError("invalid event status")
        visibility = event.get("visibility")
        if (
            status == "cancelled"
            or status == "tentative"
            or (visibility is not None and visibility not in {"default", "public"})
        ):
            continue
        title = clean_title(event.get("summary"), "")
        if not title:
            continue
        start_obj = event.get("start")
        end_obj = event.get("end")
        start_kind, start_val = parse_api_time(start_obj, "start")
        if end_obj is None and start_kind == "date":
            end_kind, end_val = "date", start_val + timedelta(days=1)
        else:
            end_kind, end_val = parse_api_time(end_obj, "end")
        if start_kind != end_kind:
            raise ValidationError("event start/end form mismatch")
        if start_kind == "date":
            if end_val <= start_val:
                raise ValidationError("event end must be after start")
            start_day = start_val
            end_day = end_val - timedelta(days=1)
        else:
            if end_val <= start_val:
                raise ValidationError("event end must be after start")
            start_ws = start_val.astimezone(WARSAW)
            end_ws = end_val.astimezone(WARSAW)
            start_day = start_ws.date()
            end_day = end_ws.date()
            if end_ws.time() == time(0, 0) and end_day > start_day:
                end_day -= timedelta(days=1)
            if end_day < start_day:
                end_day = start_day
        if end_day < start_day:
            raise ValidationError("invalid tournament date range")
        links = extract_safe_links(event.get("description"), event.get("location"))
        entry = {
            "title": title,
            "start": start_day.isoformat(),
            "end": end_day.isoformat(),
            "links": links,
        }
        sort_key = (
            start_day,
            end_day,
            title.casefold(),
            title,
        )
        entries.append((sort_key, entry))
    entries.sort(key=lambda pair: pair[0])
    return [entry for _, entry in entries]


def fetch_snapshot(
    config: Config,
    *,
    now: datetime | None = None,
    fetch_json: Fetcher | None = None,
) -> dict[str, Any]:
    fetcher = fetch_json or http_get_json
    now_ws = _warsaw_now(now)
    start_day = now_ws.date()
    time_min = datetime.combine(start_day, time.min, tzinfo=WARSAW)
    time_max = datetime.combine(
        start_day + timedelta(days=WINDOW_DAYS), time.min, tzinfo=WARSAW
    )
    tournament_min = datetime.combine(
        start_day - timedelta(days=WINDOW_DAYS), time.min, tzinfo=WARSAW
    )
    min_iso = time_min.isoformat(timespec="seconds")
    max_iso = time_max.isoformat(timespec="seconds")
    tournament_min_iso = tournament_min.isoformat(timespec="seconds")

    training_raw = fetch_calendar_expansion(
        config.api_key,
        config.training_calendar_id,
        min_iso,
        max_iso,
        TRAINING_FIELDS,
        fetcher,
    )
    tournament_raw = fetch_calendar_expansion(
        config.api_key,
        config.tournament_calendar_id,
        tournament_min_iso,
        max_iso,
        TOURNAMENT_FIELDS,
        fetcher,
    )

    master_ids: list[str] = []
    seen_master_ids: set[str] = set()
    for event in training_raw:
        recurring_id = event.get("recurringEventId")
        if recurring_id is None:
            continue
        if not isinstance(recurring_id, str) or not EVENT_ID_RE.fullmatch(recurring_id):
            raise ValidationError("invalid recurring event id")
        if recurring_id not in seen_master_ids:
            seen_master_ids.add(recurring_id)
            master_ids.append(recurring_id)
            if len(master_ids) > MAX_MASTERS:
                raise ValidationError("too many recurring series")

    masters: dict[str, dict[str, Any]] = {}
    for master_id in master_ids:
        masters[master_id] = fetch_master(
            config.api_key, config.training_calendar_id, master_id, fetcher
        )

    trainings, weekdays = parse_training_events(training_raw, masters, start_day)
    tournaments = parse_tournament_events(tournament_raw)
    snapshot = {
        "updatedAt": now_ws.isoformat(timespec="seconds"),
        "weekdays": weekdays,
        "trainings": trainings,
        "tournaments": tournaments,
    }
    validate_snapshot(snapshot)
    return snapshot


def previous_snapshot_path(path: Path) -> Path:
    path = Path(path)
    return path.with_name(path.stem + ".previous" + path.suffix)


def _atomic_write_bytes(path: Path, raw: bytes) -> None:
    path = Path(path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(
            prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent)
        )
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(raw)
                handle.flush()
                os.fsync(handle.fileno())
            os.chmod(tmp_name, 0o644)
            os.replace(tmp_name, path)
            try:
                dir_fd = os.open(str(path.parent), os.O_RDONLY)
                try:
                    os.fsync(dir_fd)
                finally:
                    os.close(dir_fd)
            except OSError:
                pass
        except BaseException:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise
    except OSError as exc:
        raise SyncError(f"snapshot write failed ({type(exc).__name__})") from None


def read_json_file(path: Path) -> Any:
    path = Path(path)
    try:
        with path.open("rb") as handle:
            raw = handle.read(MAX_SNAPSHOT_BYTES + 1)
    except OSError as exc:
        raise SyncError(f"cannot read {path.name} ({type(exc).__name__})") from None
    if len(raw) > MAX_SNAPSHOT_BYTES:
        raise ValidationError("snapshot too large")
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ValidationError("invalid JSON snapshot") from None


def normalize_snapshot_links(data: Any) -> Any:
    """Drop malformed URL links and normalize valid ones before restore."""
    if not isinstance(data, dict) or not isinstance(data.get("tournaments"), list):
        return data
    tournaments = []
    for item in data["tournaments"]:
        if not isinstance(item, dict) or not isinstance(item.get("links"), list):
            tournaments.append(item)
            continue
        cleaned = []
        for link in item["links"]:
            if not isinstance(link, dict):
                cleaned.append(link)
                continue
            safe = sanitize_url(link.get("url"))
            if safe is None:
                continue
            new_link = dict(link)
            new_link["url"] = safe
            cleaned.append(new_link)
        new_item = dict(item)
        new_item["links"] = cleaned
        tournaments.append(new_item)
    result = dict(data)
    result["tournaments"] = tournaments
    return result


def _try_load_valid(path: Path) -> dict[str, Any] | None:
    try:
        data = read_json_file(path)
        return validate_snapshot(data)
    except (SyncError, OSError):
        return None


def install_snapshot(path: Path, snapshot: dict[str, Any]) -> None:
    """Atomically replace current snapshot, keeping last valid current as previous."""
    path = Path(path)
    raw = serialize_snapshot(snapshot)
    current = _try_load_valid(path)
    if current is not None:
        _atomic_write_bytes(previous_snapshot_path(path), serialize_snapshot(current))
    _atomic_write_bytes(path, raw)


def recover_snapshot(path: Path) -> tuple[dict[str, Any] | None, bool]:
    """Ensure current is valid, restoring from previous if needed.

    Returns (snapshot, restored_from_previous).
    """
    path = Path(path)
    current = _try_load_valid(path)
    if current is not None:
        return current, False
    previous = _try_load_valid(previous_snapshot_path(path))
    if previous is None:
        return None, False
    _atomic_write_bytes(path, serialize_snapshot(previous))
    return previous, True


def validate_calendar_id(value: Any, env_name: str) -> str:
    if not isinstance(value, str) or not CALENDAR_ID_RE.fullmatch(value.strip()):
        raise SyncError(f"missing or invalid {env_name}")
    return value.strip()


def load_config(env: Mapping[str, str]) -> Config:
    api_key = env.get("GOOGLE_API_KEY", "")
    if not isinstance(api_key, str) or not API_KEY_RE.fullmatch(api_key.strip()):
        raise SyncError("missing or invalid GOOGLE_API_KEY")
    api_key = api_key.strip()
    training_id = validate_calendar_id(
        env.get("TRAINING_CALENDAR_ID"), "TRAINING_CALENDAR_ID"
    )
    tournament_id = validate_calendar_id(
        env.get("TOURNAMENT_CALENDAR_ID"), "TOURNAMENT_CALENDAR_ID"
    )
    raw_path = env.get("SCHEDULE_PATH") or DEFAULT_SCHEDULE_PATH
    if (
        not isinstance(raw_path, str)
        or not raw_path.strip()
        or len(raw_path) > 4096
        or BIDI_OR_CONTROL_RE.search(raw_path)
    ):
        raise SyncError("invalid SCHEDULE_PATH")
    return Config(api_key, training_id, tournament_id, Path(raw_path))


def _sync_and_install(
    config: Config, fetch_json: Fetcher, now: datetime | None = None
) -> dict[str, Any]:
    path = Path(config.schedule_path)
    try:
        snapshot = fetch_snapshot(config, now=now, fetch_json=fetch_json)
    except Exception:
        try:
            _, restored = recover_snapshot(path)
            if restored:
                logging.warning("sync failed; restored previous valid snapshot")
            else:
                logging.warning("sync failed; last valid snapshot kept")
        except Exception:
            logging.warning("sync failed; snapshot recovery failed")
        raise
    install_snapshot(path, snapshot)
    return snapshot


def _acquire_lock(path: Path) -> int | None:
    lock_path = Path(str(path) + ".lock")
    try:
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(str(lock_path), os.O_CREAT | os.O_RDWR, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            os.close(fd)
            return None
        return fd
    except OSError as exc:
        raise SyncError(f"cannot open sync lock ({type(exc).__name__})") from None


def main(
    argv: list[str] | None = None,
    env: Mapping[str, str] | None = None,
    fetch_json: Fetcher | None = None,
    now: datetime | None = None,
) -> int:
    parser = argparse.ArgumentParser(
        description="Synchronizuje publiczne kalendarze Google do snapshotu /data/schedule.json"
    )
    parser.add_argument(
        "--restore",
        metavar="FILE",
        help="Zwaliduj plik snapshotu i atomowo zainstaluj jako aktualny",
    )
    args = parser.parse_args(argv)
    environment = os.environ if env is None else env
    secret = environment.get("GOOGLE_API_KEY", "")
    if not logging.getLogger().handlers:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(message)s",
            stream=sys.stderr,
        )

    try:
        schedule_path = Path(environment.get("SCHEDULE_PATH") or DEFAULT_SCHEDULE_PATH)
        if args.restore:
            data = normalize_snapshot_links(read_json_file(Path(args.restore)))
            validate_snapshot(data)
            lock_fd = _acquire_lock(schedule_path)
            if lock_fd is None:
                logging.info("another schedule operation is running; skipping")
                return 0
            try:
                install_snapshot(schedule_path, data)
            finally:
                os.close(lock_fd)
            logging.info("schedule snapshot restored")
            return 0

        config = load_config(environment)
        lock_fd = _acquire_lock(config.schedule_path)
        if lock_fd is None:
            logging.info("another schedule sync is running; skipping")
            return 0
        try:
            snapshot = _sync_and_install(config, fetch_json or http_get_json, now=now)
        finally:
            os.close(lock_fd)
        logging.info(
            "schedule snapshot updated: %d trainings, %d tournaments, %d weekdays",
            len(snapshot["trainings"]),
            len(snapshot["tournaments"]),
            len(snapshot["weekdays"]),
        )
        return 0
    except SyncError as exc:
        logging.error("schedule sync failed: %s", sanitize_message(str(exc), secret))
        return 1
    except Exception as exc:
        logging.error(
            "schedule sync failed: %s",
            sanitize_message(f"{type(exc).__name__}: {exc}", secret),
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
