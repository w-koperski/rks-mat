#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import schedule_sync as ss  # noqa: E402

API_KEY = "secret-test-key-123"
TRAINING_ID = "trening@group.calendar.google.com"
TOURNAMENT_ID = "turnieje@group.calendar.google.com"
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "sample-snapshot.json"


def dt(value: str, tz: str = "Europe/Warsaw") -> dict:
    return {"dateTime": value, "timeZone": tz}


def day(value: str) -> dict:
    return {"date": value}


class FakeApi:
    def __init__(self, trainings=None, tournaments=None, masters=None, pages=None):
        self.trainings = trainings or []
        self.tournaments = tournaments or []
        self.masters = masters or {}
        self.pages = pages or {}
        self.urls = []

    def __call__(self, url):
        self.urls.append(url)
        parts = urlsplit(url)
        params = parse_qs(parts.query)
        assert params.get("key") == [API_KEY]
        if "/events/" in parts.path:
            event_id = parts.path.rsplit("/", 1)[-1]
            if event_id not in self.masters:
                raise ss.SyncError("Google API HTTP 404")
            return self.masters[event_id]
        if URL_TRAINING_ENCODED in parts.path or "trening%40group" in parts.path:
            items = self.trainings
        elif "turnieje%40group" in parts.path:
            items = self.tournaments
        else:
            raise AssertionError(f"unexpected calendar URL path: {parts.path}")
        token = params.get("pageToken", [None])[0]
        if token:
            next_token, page_items = self.pages[token]
        else:
            next_token, page_items = None, items
        result = {"items": page_items}
        if next_token:
            result["nextPageToken"] = next_token
        return result


URL_TRAINING_ENCODED = "trening%40group"


class HelpersTest(unittest.TestCase):
    def test_clean_title_strips_controls_and_bounds_length(self):
        self.assertEqual(ss.clean_title("  Trening\u202e\n  grupy  "), "Trening grupy")
        self.assertEqual(len(ss.clean_title("x" * 500)), ss.MAX_TITLE_LENGTH)
        self.assertEqual(ss.clean_title(None, "Domyślny"), "Domyślny")

    def test_sanitize_message_redacts_key(self):
        secret = "abc123"
        msg = ss.sanitize_message("fail https://x/events?key=abc123&x=1 abc123", secret)
        self.assertNotIn("abc123", msg)
        self.assertIn("key=[redacted]", msg)

    def test_sanitize_url_allows_only_https_provider_links(self):
        good = "https://www.chessarbiter.com/turnieje/1/?lang=pl"
        self.assertEqual(ss.sanitize_url(good), good)
        self.assertEqual(
            ss.sanitize_url("https://chessmanager.com/pl/tournament/abc"),
            "https://chessmanager.com/pl/tournament/abc",
        )
        self.assertEqual(
            ss.sanitize_url("https://www.chessarbiter.com:443/x"),
            "https://www.chessarbiter.com/x",
        )
        bad = [
            "http://www.chessarbiter.com/x",
            "https://chessarbiter.com.evil.example/x",
            "https://evilchessarbiter.com/x",
            "https://static.chessarbiter.com/x",
            "https://user:pass@www.chessarbiter.com/x",
            "https://www.chessarbiter.com:444/x",
            "javascript:alert(1)",
            "https://www.chessarbiter.com/x\n",
            "https://www.chessarbiter.com/ x",
            "https://www.chessarbiter.com\\@evil.com",
            None,
        ]
        for url in bad:
            self.assertIsNone(ss.sanitize_url(url), url)

    def test_extract_safe_links_labels_and_caps(self):
        description = (
            "Zapisy: https://www.chessarbiter.com/a, "
            "https://chessmanager.com/b; "
            "http://www.chessarbiter.com/unsafe "
            "https://www.chessarbiter.com/a"
        )
        links = ss.extract_safe_links(description, "https://chessmanager.com/c")
        self.assertEqual(
            [link["label"] for link in links],
            ["ChessArbiter", "ChessManager 1", "ChessManager 2"],
        )
        self.assertEqual(len(links), 3)
        grouped = ss.extract_safe_links(
            "Open: https://chessmanager.com/open\n"
            "U10 https://chessmanager.com/u10\n"
            "U12 - https://chessmanager.com/u12",
            "",
        )
        self.assertEqual(
            [link["label"] for link in grouped],
            ["ChessManager Open", "ChessManager U10", "ChessManager U12"],
        )

    def test_config_requires_valid_secret_and_calendars(self):
        env = {
            "GOOGLE_API_KEY": API_KEY,
            "TRAINING_CALENDAR_ID": TRAINING_ID,
            "TOURNAMENT_CALENDAR_ID": TOURNAMENT_ID,
        }
        config = ss.load_config(env)
        self.assertEqual(str(config.schedule_path), "/data/schedule.json")
        for missing in (
            "GOOGLE_API_KEY",
            "TRAINING_CALENDAR_ID",
            "TOURNAMENT_CALENDAR_ID",
        ):
            broken = dict(env)
            broken[missing] = ""
            with self.assertRaises(ss.SyncError) as ctx:
                ss.load_config(broken)
            self.assertIn(missing, str(ctx.exception))
        broken = dict(env, GOOGLE_API_KEY="key with space")
        with self.assertRaises(ss.SyncError):
            ss.load_config(broken)
        broken = dict(env, TRAINING_CALENDAR_ID="bad/id")
        with self.assertRaises(ss.SyncError):
            ss.load_config(broken)


class FetchSnapshotTest(unittest.TestCase):
    def test_private_master_hides_even_default_visibility_occurrences(self):
        event = {
            "summary": "Private series",
            "recurringEventId": "series",
            "start": dt("2027-01-05T17:15:00+01:00"),
            "end": dt("2027-01-05T19:00:00+01:00"),
        }
        master = {**event, "visibility": "private", "recurrence": ["RRULE:FREQ=WEEKLY"]}
        self.assertEqual(
            ss.parse_training_events(
                [event], {"series": master}, datetime(2027, 1, 5).date()
            ),
            ([], []),
        )

    def build_api(self):
        masters = {
            "series-tue": {
                "id": "series-tue",
                "status": "confirmed",
                "start": dt("2026-03-24T18:00:00+01:00"),
                "end": dt("2026-03-24T20:00:00+01:00"),
                "recurrence": ["RRULE:FREQ=WEEKLY;BYDAY=TU"],
            },
            "series-thu": {
                "id": "series-thu",
                "status": "confirmed",
                "start": dt("2026-03-19T18:00:00+01:00"),
                "end": dt("2026-03-19T20:00:00+01:00"),
                "recurrence": ["RRULE:FREQ=WEEKLY;BYDAY=TH"],
            },
            "series-cancelled": {
                "id": "series-cancelled",
                "status": "cancelled",
                "start": dt("2026-03-23T17:00:00+01:00"),
                "end": dt("2026-03-23T19:00:00+01:00"),
                "recurrence": ["RRULE:FREQ=WEEKLY;BYDAY=MO"],
            },
        }
        trainings = [
            {
                "id": "series-tue_20260326",
                "status": "confirmed",
                "summary": "Trening",
                "start": dt("2026-03-26T18:00:00+01:00"),
                "end": dt("2026-03-26T20:00:00+01:00"),
                "recurringEventId": "series-tue",
                "originalStartTime": dt("2026-03-26T18:00:00+01:00"),
                "description": "private note email@example.com",
                "attendees": [{"email": "private@example.com"}],
            },
            {
                "id": "series-tue_20260329",
                "status": "confirmed",
                "summary": "Trening po DST",
                "start": dt("2026-03-29T18:00:00+02:00"),
                "end": dt("2026-03-29T20:00:00+02:00"),
                "recurringEventId": "series-tue",
                "originalStartTime": dt("2026-03-29T18:00:00+02:00"),
            },
            {
                "id": "series-tue_20260331",
                "status": "confirmed",
                "summary": "Trening przeniesiony",
                "start": dt("2026-04-02T18:00:00+02:00"),
                "end": dt("2026-04-02T20:00:00+02:00"),
                "recurringEventId": "series-tue",
                "originalStartTime": dt("2026-03-31T18:00:00+02:00"),
            },
            {
                "id": "series-tue_20260407",
                "status": "cancelled",
                "summary": "Trening",
                "recurringEventId": "series-tue",
                "originalStartTime": dt("2026-04-07T18:00:00+02:00"),
            },
            {
                "id": "series-thu_20260409",
                "status": "confirmed",
                "summary": "Trening",
                "start": dt("2026-04-09T18:00:00+02:00"),
                "end": dt("2026-04-09T20:00:00+02:00"),
                "recurringEventId": "series-thu",
                "originalStartTime": dt("2026-04-09T18:00:00+02:00"),
            },
            {
                "id": "series-cancelled_1",
                "status": "cancelled",
                "summary": "Trening",
                "recurringEventId": "series-cancelled",
                "originalStartTime": dt("2026-04-13T17:00:00+02:00"),
            },
            {
                "id": "notice-1",
                "status": "confirmed",
                "summary": "Obóz szachowy",
                "start": day("2026-05-01"),
                "end": day("2026-05-03"),
            },
            {
                "id": "gp-1",
                "status": "confirmed",
                "summary": "Grand Prix klubu",
                "start": dt("2026-06-01T10:00:00+02:00"),
                "end": dt("2026-06-01T16:00:00+02:00"),
            },
        ]
        tournaments = [
            {
                "id": "t-1",
                "status": "confirmed",
                "summary": "Turniej majowy",
                "start": day("2026-05-02"),
                "end": day("2026-05-04"),
                "description": (
                    "Grupa A https://www.chessarbiter.com/turnieje/a/"
                    " Grupa B https://chessmanager.com/pl/tournament/b"
                    " Zły http://www.chessarbiter.com/zle/"
                ),
                "location": "https://www.chessarbiter.com",
                "attendees": [{"email": "private@example.com"}],
            },
            {
                "id": "t-2",
                "status": "confirmed",
                "summary": "Turniej jednodniowy",
                "start": dt("2026-06-13T09:00:00+02:00"),
                "end": dt("2026-06-13T18:00:00+02:00"),
            },
            {
                "id": "t-3",
                "status": "cancelled",
                "summary": "Odwołany turniej",
                "start": day("2026-06-01"),
                "end": day("2026-06-02"),
            },
        ]
        return FakeApi(trainings=trainings, tournaments=tournaments, masters=masters)

    def test_fetch_snapshot_expands_exceptions_and_sanitizes(self):
        api = self.build_api()
        config = ss.Config(
            API_KEY, TRAINING_ID, TOURNAMENT_ID, Path("/tmp/schedule.json")
        )
        now = datetime(2026, 3, 25, 10, 0, tzinfo=ss.WARSAW)
        snapshot = ss.fetch_snapshot(config, now=now, fetch_json=api)
        ss.validate_snapshot(snapshot)
        self.assertEqual(snapshot["updatedAt"], "2026-03-25T10:00:00+01:00")
        self.assertEqual(snapshot["weekdays"], [2, 4])

        by_title = {item["title"]: item for item in snapshot["trainings"]}
        training = next(
            item for item in snapshot["trainings"] if item["kind"] == "training"
        )
        self.assertEqual(training["title"], "Trening")
        self.assertEqual(training["start"], "2026-03-26T18:00:00+01:00")
        self.assertEqual(
            by_title["Trening po DST"]["start"], "2026-03-29T18:00:00+02:00"
        )
        self.assertEqual(by_title["Trening przeniesiony"]["kind"], "moved")
        self.assertEqual(
            by_title["Trening przeniesiony"]["start"], "2026-04-02T18:00:00+02:00"
        )
        cancelled = next(
            item for item in snapshot["trainings"] if item["kind"] == "cancelled"
        )
        self.assertEqual(cancelled["title"], "Trening")
        self.assertEqual(cancelled["end"], "2026-04-07T20:00:00+02:00")
        self.assertEqual(by_title["Obóz szachowy"]["kind"], "notice")
        self.assertEqual(by_title["Obóz szachowy"]["start"], "2026-05-01")
        self.assertEqual(by_title["Obóz szachowy"]["end"], "2026-05-03")
        self.assertEqual(by_title["Grand Prix klubu"]["kind"], "grand-prix")

        self.assertEqual(len(snapshot["tournaments"]), 2)
        first = snapshot["tournaments"][0]
        self.assertEqual(first["start"], "2026-05-02")
        self.assertEqual(first["end"], "2026-05-03")
        self.assertEqual(
            first["links"],
            [
                {
                    "label": "ChessArbiter 1",
                    "url": "https://www.chessarbiter.com/turnieje/a/",
                },
                {
                    "label": "ChessManager",
                    "url": "https://chessmanager.com/pl/tournament/b",
                },
                {"label": "ChessArbiter 2", "url": "https://www.chessarbiter.com/"},
            ],
        )
        second = snapshot["tournaments"][1]
        self.assertEqual((second["start"], second["end"]), ("2026-06-13", "2026-06-13"))
        self.assertEqual(second["links"], [])

        serialized = json.dumps(snapshot, ensure_ascii=False)
        self.assertNotIn("private@example.com", serialized)
        self.assertNotIn("private note", serialized)
        self.assertNotIn("attendees", serialized)
        self.assertNotIn("organizer", serialized)
        self.assertNotIn(API_KEY, serialized)

        query = parse_qs(urlsplit(api.urls[0]).query)
        self.assertEqual(query["singleEvents"], ["true"])
        self.assertEqual(query["timeMin"], ["2026-03-25T00:00:00+01:00"])
        self.assertEqual(query["timeMax"], ["2027-03-25T00:00:00+01:00"])
        self.assertIn("timeMin", query)
        self.assertIn("visibility", query["fields"][0])
        self.assertNotIn("attendees", query["fields"][0])
        self.assertNotIn("organizer", query["fields"][0])
        tournament_url = next(
            url for url in api.urls if "turnieje%40group" in url and "/events?" in url
        )
        tournament_query = parse_qs(urlsplit(tournament_url).query)
        self.assertEqual(tournament_query["timeMin"], ["2025-03-25T00:00:00+01:00"])
        self.assertEqual(tournament_query["timeMax"], ["2027-03-25T00:00:00+01:00"])
        self.assertTrue(
            any("/events/series-tue?" in url for url in api.urls),
            "master of active recurring series must be fetched",
        )

    def test_all_cancelled_series_produces_break_and_no_weekday(self):
        api = FakeApi(
            trainings=[
                {
                    "id": "m_1",
                    "status": "cancelled",
                    "summary": "Trening",
                    "recurringEventId": "m",
                    "originalStartTime": dt("2026-04-07T18:00:00+02:00"),
                }
            ],
            masters={
                "m": {
                    "id": "m",
                    "status": "confirmed",
                    "start": dt("2026-03-24T18:00:00+01:00"),
                    "end": dt("2026-03-24T20:00:00+01:00"),
                    "recurrence": ["RRULE:FREQ=WEEKLY;BYDAY=TU"],
                }
            },
        )
        config = ss.Config(
            API_KEY, TRAINING_ID, TOURNAMENT_ID, Path("/tmp/schedule.json")
        )
        snapshot = ss.fetch_snapshot(
            config, now=datetime(2026, 4, 1, 12, 0, tzinfo=ss.WARSAW), fetch_json=api
        )
        self.assertEqual(snapshot["weekdays"], [])
        self.assertEqual(snapshot["trainings"][0]["kind"], "cancelled")

    def test_future_series_does_not_change_current_weekdays(self):
        api = FakeApi(
            trainings=[
                {
                    "id": "new_1",
                    "status": "confirmed",
                    "summary": "Trening",
                    "start": dt("2026-05-07T18:00:00+02:00"),
                    "end": dt("2026-05-07T20:00:00+02:00"),
                    "recurringEventId": "new-series",
                    "originalStartTime": dt("2026-05-07T18:00:00+02:00"),
                },
                {
                    "id": "old_1",
                    "status": "confirmed",
                    "summary": "Trening",
                    "start": dt("2026-04-07T18:00:00+02:00"),
                    "end": dt("2026-04-07T20:00:00+02:00"),
                    "recurringEventId": "old-series",
                    "originalStartTime": dt("2026-04-07T18:00:00+02:00"),
                },
                {
                    "id": "monthly_1",
                    "status": "confirmed",
                    "summary": "Trening miesięczny",
                    "start": dt("2026-04-08T18:00:00+02:00"),
                    "end": dt("2026-04-08T20:00:00+02:00"),
                    "recurringEventId": "monthly",
                    "originalStartTime": dt("2026-04-08T18:00:00+02:00"),
                },
                {
                    "id": "notice-master_1",
                    "status": "confirmed",
                    "summary": "Obóz",
                    "start": day("2026-04-10"),
                    "end": day("2026-04-11"),
                    "recurringEventId": "notice-master",
                    "originalStartTime": day("2026-04-10"),
                },
            ],
            masters={
                "old-series": {
                    "id": "old-series",
                    "status": "confirmed",
                    "start": dt("2026-03-24T18:00:00+01:00"),
                    "end": dt("2026-03-24T20:00:00+01:00"),
                    "recurrence": ["RRULE:FREQ=WEEKLY;BYDAY=TU"],
                },
                "new-series": {
                    "id": "new-series",
                    "status": "confirmed",
                    "start": dt("2026-05-07T18:00:00+02:00"),
                    "end": dt("2026-05-07T20:00:00+02:00"),
                    "recurrence": ["RRULE:FREQ=WEEKLY;BYDAY=TH"],
                },
                "monthly": {
                    "id": "monthly",
                    "status": "confirmed",
                    "start": dt("2026-04-08T18:00:00+02:00"),
                    "end": dt("2026-04-08T20:00:00+02:00"),
                    "recurrence": ["RRULE:FREQ=MONTHLY;BYDAY=WE"],
                },
                "notice-master": {
                    "id": "notice-master",
                    "status": "confirmed",
                    "start": day("2026-04-10"),
                    "end": day("2026-04-11"),
                    "recurrence": ["RRULE:FREQ=WEEKLY"],
                },
            },
        )
        config = ss.Config(
            API_KEY, TRAINING_ID, TOURNAMENT_ID, Path("/tmp/schedule.json")
        )
        snapshot = ss.fetch_snapshot(
            config, now=datetime(2026, 4, 1, 12, 0, tzinfo=ss.WARSAW), fetch_json=api
        )
        self.assertEqual(snapshot["weekdays"], [2])

    def test_przerwa_suppresses_regular_sessions_only(self):
        api = FakeApi(
            trainings=[
                {
                    "id": "break",
                    "status": "confirmed",
                    "summary": "Przerwa wakacyjna",
                    "start": day("2026-07-01"),
                    "end": day("2026-08-01"),
                },
                {
                    "id": "other-notice",
                    "status": "confirmed",
                    "summary": "Obóz szachowy",
                    "start": day("2026-07-10"),
                    "end": day("2026-07-12"),
                },
                {
                    "id": "training-inside",
                    "status": "confirmed",
                    "summary": "Trening",
                    "start": dt("2026-07-07T18:00:00+02:00"),
                    "end": dt("2026-07-07T20:00:00+02:00"),
                },
                {
                    "id": "training-outside",
                    "status": "confirmed",
                    "summary": "Trening",
                    "start": dt("2026-08-04T18:00:00+02:00"),
                    "end": dt("2026-08-04T20:00:00+02:00"),
                },
            ]
        )
        config = ss.Config(
            API_KEY, TRAINING_ID, TOURNAMENT_ID, Path("/tmp/schedule.json")
        )
        snapshot = ss.fetch_snapshot(
            config, now=datetime(2026, 6, 1, 12, 0, tzinfo=ss.WARSAW), fetch_json=api
        )
        titles = [item["title"] for item in snapshot["trainings"]]
        self.assertIn("Przerwa wakacyjna", titles)
        self.assertIn("Obóz szachowy", titles)
        dates = [
            item["start"][:10]
            for item in snapshot["trainings"]
            if item["kind"] == "training"
        ]
        self.assertEqual(dates, ["2026-08-04"])

    def test_tombstones_private_tentative_are_skipped(self):
        api = FakeApi(
            trainings=[
                {"id": "deleted-single", "status": "cancelled"},
                {
                    "id": "private",
                    "status": "confirmed",
                    "visibility": "private",
                    "summary": "Prywatne",
                    "start": dt("2026-04-07T18:00:00+02:00"),
                    "end": dt("2026-04-07T20:00:00+02:00"),
                },
                {
                    "id": "tentative",
                    "status": "tentative",
                    "visibility": "public",
                    "summary": "Wstępne",
                    "start": dt("2026-04-08T18:00:00+02:00"),
                    "end": dt("2026-04-08T20:00:00+02:00"),
                },
                {
                    "id": "public",
                    "status": "confirmed",
                    "visibility": "public",
                    "summary": "Trening",
                    "start": dt("2026-04-09T18:00:00+02:00"),
                    "end": dt("2026-04-09T20:00:00+02:00"),
                },
            ],
            tournaments=[
                {"id": "deleted-tournament", "status": "cancelled"},
                {
                    "id": "private-tournament",
                    "status": "confirmed",
                    "visibility": "private",
                    "summary": "Prywatny turniej",
                    "start": day("2026-05-01"),
                    "end": day("2026-05-02"),
                },
                {
                    "id": "tournament",
                    "status": "confirmed",
                    "visibility": "public",
                    "summary": "Turniej",
                    "start": day("2026-05-02"),
                    "end": day("2026-05-03"),
                },
            ],
        )
        config = ss.Config(
            API_KEY, TRAINING_ID, TOURNAMENT_ID, Path("/tmp/schedule.json")
        )
        snapshot = ss.fetch_snapshot(
            config, now=datetime(2026, 4, 1, 12, 0, tzinfo=ss.WARSAW), fetch_json=api
        )
        self.assertEqual([item["title"] for item in snapshot["trainings"]], ["Trening"])
        self.assertEqual(
            [item["title"] for item in snapshot["tournaments"]], ["Turniej"]
        )

    def test_year_and_dst_boundaries_use_warsaw_offsets(self):
        api = FakeApi()
        config = ss.Config(
            API_KEY, TRAINING_ID, TOURNAMENT_ID, Path("/tmp/schedule.json")
        )
        ss.fetch_snapshot(
            config, now=datetime(2026, 12, 30, 23, 30, tzinfo=ss.WARSAW), fetch_json=api
        )
        first_query = parse_qs(urlsplit(api.urls[0]).query)
        self.assertEqual(first_query["timeMin"], ["2026-12-30T00:00:00+01:00"])
        self.assertEqual(first_query["timeMax"], ["2027-12-30T00:00:00+01:00"])

    def test_naive_now_is_treated_as_warsaw(self):
        snapshot = ss.fetch_snapshot(
            ss.Config(API_KEY, TRAINING_ID, TOURNAMENT_ID, Path("/tmp/schedule.json")),
            now=datetime(2026, 7, 1, 12, 0),
            fetch_json=FakeApi(),
        )
        self.assertEqual(snapshot["updatedAt"], "2026-07-01T12:00:00+02:00")

    def test_pagination_is_bounded(self):
        pages = {f"t{i}": (f"t{i + 1}", []) for i in range(1, ss.MAX_PAGES + 1)}
        api = FakeApi(pages=pages)
        original = api.__call__

        def paged(url):
            if "pageToken" not in url and "/turnieje" in url:
                return {"items": [], "nextPageToken": "t1"}
            return original(url)

        config = ss.Config(
            API_KEY, TRAINING_ID, TOURNAMENT_ID, Path("/tmp/schedule.json")
        )
        with self.assertRaises(ss.SyncError):
            ss.fetch_snapshot(
                config, now=datetime(2026, 4, 1, tzinfo=ss.WARSAW), fetch_json=paged
            )

    def test_malformed_event_raises_safe_error(self):
        good_event = {
            "id": "1",
            "status": "confirmed",
            "summary": "Trening",
            "start": dt("2026-04-01T18:00:00+02:00"),
            "end": dt("2026-04-01T20:00:00+02:00"),
        }
        config = ss.Config(
            API_KEY, TRAINING_ID, TOURNAMENT_ID, Path("/tmp/schedule.json")
        )
        bad_events = [
            dict(
                good_event,
                start={"date": "2026-04-01", "dateTime": "2026-04-01T18:00:00+02:00"},
            ),
            dict(good_event, end=dt("2026-04-01T17:00:00+02:00")),
            dict(good_event, recurringEventId="missing-master"),
            dict(
                good_event,
                start={
                    "dateTime": "2026-04-01T18:00:00",
                    "timeZone": "Not/AZone",
                },
                end={
                    "dateTime": "2026-04-01T20:00:00",
                    "timeZone": "Not/AZone",
                },
            ),
        ]
        for event in bad_events:
            api = FakeApi(trainings=[event])
            with self.assertRaises(ss.SyncError):
                ss.fetch_snapshot(
                    config, now=datetime(2026, 4, 1, tzinfo=ss.WARSAW), fetch_json=api
                )


class SnapshotPersistenceTest(unittest.TestCase):
    def valid_snapshot(self, updated="2026-05-01T08:00:00+02:00", title="Trening"):
        return {
            "updatedAt": updated,
            "weekdays": [2],
            "trainings": [
                {
                    "title": title,
                    "start": "2026-05-05T18:00:00+02:00",
                    "end": "2026-05-05T20:00:00+02:00",
                    "kind": "training",
                }
            ],
            "tournaments": [],
        }

    def test_validate_snapshot_contract(self):
        good = self.valid_snapshot()
        self.assertIs(ss.validate_snapshot(good), good)
        bad_variants = [
            dict(good, extra=1),
            dict(good, updatedAt="2026-05-01T08:00:00"),
            dict(good, weekdays=[2, 2]),
            dict(good, weekdays=[0]),
            dict(good, weekdays=[True]),
            dict(good, trainings=[dict(good["trainings"][0], kind="other")]),
            dict(
                good,
                trainings=[
                    dict(good["trainings"][0], end=good["trainings"][0]["start"])
                ],
            ),
            dict(good, trainings=[dict(good["trainings"][0], title="")]),
            dict(
                good,
                tournaments=[
                    {
                        "title": "T",
                        "start": "2026-05-01",
                        "end": "2026-04-30",
                        "links": [],
                    }
                ],
            ),
            dict(
                good,
                tournaments=[
                    {
                        "title": "T",
                        "start": "2026-05-01",
                        "end": "2026-05-01",
                        "links": [{"label": "X", "url": "http://x"}],
                    }
                ],
            ),
        ]
        for bad in bad_variants:
            with self.assertRaises(ss.ValidationError):
                ss.validate_snapshot(bad)

    def test_install_keeps_previous_and_recovers_corrupt_current(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "schedule.json"
            first = self.valid_snapshot(title="Pierwszy")
            second = self.valid_snapshot("2026-05-02T08:00:00+02:00", "Drugi")
            ss.install_snapshot(path, first)
            self.assertEqual(
                json.loads(path.read_text())["trainings"][0]["title"], "Pierwszy"
            )
            self.assertFalse(ss.previous_snapshot_path(path).exists())
            ss.install_snapshot(path, second)
            self.assertEqual(
                json.loads(path.read_text())["trainings"][0]["title"], "Drugi"
            )
            self.assertEqual(
                json.loads(ss.previous_snapshot_path(path).read_text())["trainings"][0][
                    "title"
                ],
                "Pierwszy",
            )
            path.write_text("{broken")
            recovered, restored = ss.recover_snapshot(path)
            self.assertTrue(restored)
            self.assertEqual(recovered["trainings"][0]["title"], "Pierwszy")
            self.assertEqual(
                json.loads(path.read_text())["trainings"][0]["title"], "Pierwszy"
            )
            again, restored_again = ss.recover_snapshot(path)
            self.assertFalse(restored_again)
            self.assertEqual(again["trainings"][0]["title"], "Pierwszy")

    def test_main_success_and_failure_keep_last_good_and_restore_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "schedule.json"
            env = {
                "GOOGLE_API_KEY": API_KEY,
                "TRAINING_CALENDAR_ID": TRAINING_ID,
                "TOURNAMENT_CALENDAR_ID": TOURNAMENT_ID,
                "SCHEDULE_PATH": str(path),
            }
            good = self.valid_snapshot("2026-05-01T08:00:00+02:00", "Zapisany")
            for _ in range(2):
                self.assertEqual(
                    ss.main(
                        [],
                        env=env,
                        now=datetime(2026, 5, 1, 8, tzinfo=ss.WARSAW),
                        fetch_json=lambda url: self._fake_ok(url),
                    ),
                    0,
                )
            self.assertTrue(ss.previous_snapshot_path(path).exists())
            stored = json.loads(path.read_text())
            self.assertIn("trainings", stored)

            before = path.read_bytes()

            def failing(url):
                raise ss.SyncError(
                    f"network fail key {API_KEY} https://x?key={API_KEY}"
                )

            with self.assertLogs(level="ERROR") as logs:
                code = ss.main(
                    [],
                    env=env,
                    now=datetime(2026, 5, 2, 8, tzinfo=ss.WARSAW),
                    fetch_json=failing,
                )
            self.assertEqual(code, 1)
            self.assertNotIn(API_KEY, "\n".join(logs.output))
            self.assertEqual(path.read_bytes(), before)
            self.assertTrue(ss.previous_snapshot_path(path).exists())

            path.write_text("corrupt")
            with self.assertLogs(level="WARNING"):
                code = ss.main(
                    [],
                    env=env,
                    now=datetime(2026, 5, 2, 8, tzinfo=ss.WARSAW),
                    fetch_json=failing,
                )
            self.assertEqual(code, 1)
            self.assertEqual(path.read_bytes(), before)

            export_file = Path(tmp) / "export.json"
            fixture = json.loads(FIXTURE.read_text())
            export_file.write_text(json.dumps(fixture, ensure_ascii=False))
            self.assertEqual(ss.main(["--restore", str(export_file)], env=env), 0)
            self.assertEqual(json.loads(path.read_text()), fixture)

            link_export = Path(tmp) / "links.json"
            links_snapshot = json.loads(json.dumps(fixture))
            links_snapshot["tournaments"] = [
                {
                    "title": "Turniej z linkami",
                    "start": "2026-05-01",
                    "end": "2026-05-01",
                    "links": [
                        {"label": "Zły", "url": "http://evil.example/x"},
                        {
                            "label": "ChessArbiter",
                            "url": "https://www.chessarbiter.com:443/a",
                        },
                    ],
                }
            ]
            link_export.write_text(json.dumps(links_snapshot, ensure_ascii=False))
            self.assertEqual(ss.main(["--restore", str(link_export)], env=env), 0)
            restored_links = json.loads(path.read_text())["tournaments"][0]["links"]
            self.assertEqual(
                restored_links,
                [
                    {
                        "label": "ChessArbiter",
                        "url": "https://www.chessarbiter.com/a",
                    }
                ],
            )

            bad_export = Path(tmp) / "bad.json"
            bad_export.write_text('{"weekdays": []}')
            code = ss.main(["--restore", str(bad_export)], env=env)
            self.assertEqual(code, 1)
            self.assertEqual(
                json.loads(path.read_text())["tournaments"][0]["title"],
                "Turniej z linkami",
            )

    def _fake_ok(self, url):
        parts = urlsplit(url)
        if "/events/" in parts.path:
            return {
                "id": "series-1",
                "status": "confirmed",
                "start": dt("2026-05-05T18:00:00+02:00"),
                "end": dt("2026-05-05T20:00:00+02:00"),
                "recurrence": ["RRULE:FREQ=WEEKLY;BYDAY=TU"],
            }
        if "trening%40group" in parts.path:
            return {
                "items": [
                    {
                        "id": "series-1_1",
                        "status": "confirmed",
                        "summary": "Trening",
                        "start": dt("2026-05-05T18:00:00+02:00"),
                        "end": dt("2026-05-05T20:00:00+02:00"),
                        "recurringEventId": "series-1",
                        "originalStartTime": dt("2026-05-05T18:00:00+02:00"),
                    }
                ]
            }
        return {"items": []}

    def test_lock_prevents_concurrent_operation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "schedule.json"
            fd = ss._acquire_lock(path)
            self.assertIsNotNone(fd)
            try:
                self.assertIsNone(ss._acquire_lock(path))
            finally:
                os.close(fd)
            fd2 = ss._acquire_lock(path)
            self.assertIsNotNone(fd2)
            os.close(fd2)

    def test_http_error_does_not_leak_key(self):
        url = f"{ss.API_BASE}/calendars/x/events?key={API_KEY}"
        error = HTTPError(url, 403, "Forbidden", {}, None)
        with mock.patch("schedule_sync.urlopen", side_effect=error):
            with self.assertRaises(ss.SyncError) as ctx:
                ss.http_get_json(url)
        message = str(ctx.exception)
        self.assertNotIn(API_KEY, message)
        self.assertIn("403", message)


if __name__ == "__main__":
    unittest.main()
