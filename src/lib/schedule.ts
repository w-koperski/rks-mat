const days = ['', 'poniedziałki', 'wtorki', 'środy', 'czwartki', 'piątki', 'soboty', 'niedziele'];
const timeZone = 'Europe/Warsaw';
const calendarDay = new Intl.DateTimeFormat('sv-SE', { timeZone });
const date = new Intl.DateTimeFormat('pl-PL', {
	timeZone,
	day: 'numeric',
	month: 'long',
	year: 'numeric'
});
const hour = new Intl.DateTimeFormat('pl-PL', { timeZone, hour: '2-digit', minute: '2-digit' });

export const kinds = {
	training: 'Trening',
	notice: 'Ogłoszenie',
	cancelled: 'Odwołane',
	moved: 'Zmiana terminu',
	'grand-prix': 'Grand Prix'
};
type Event = { title: string; start: string; end: string };
export type Training = Event & { kind: keyof typeof kinds };
export type Tournament = Event & { links: { label: string; url: string }[] };
export function playable(event: Training | Tournament) {
	return !('kind' in event) || (event.kind !== 'cancelled' && event.kind !== 'notice');
}
type Snapshot = {
	updatedAt: string;
	weekdays: number[];
	trainings: Training[];
	tournaments: Tournament[];
};

function day(value: string) {
	return (
		typeof value === 'string' &&
		/^\d{4}-\d{2}-\d{2}$/.test(value) &&
		Number.isFinite(Date.parse(value)) &&
		new Date(value).toISOString().startsWith(value)
	);
}
function timestamp(value: string) {
	return (
		typeof value === 'string' &&
		day(value.slice(0, 10)) &&
		/^.{10}T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:\d{2})$/.test(value) &&
		Number.isFinite(Date.parse(value))
	);
}
export function provider(url: string) {
	if (/^https:\/\/(www\.)?chessmanager\.com\//i.test(url)) return 'ChessManager';
	if (/^https:\/\/(www\.)?chessarbiter\.com\//i.test(url)) return 'ChessArbiter';
}

export function valid(snapshot: unknown): snapshot is Snapshot {
	const data = snapshot as Snapshot;
	return (
		timestamp(data?.updatedAt) &&
		Array.isArray(data.weekdays) &&
		data.weekdays.every((i) => Number.isInteger(i) && i >= 1 && i <= 7) &&
		Array.isArray(data.trainings) &&
		data.trainings.every(
			(t) =>
				typeof t?.title === 'string' &&
				typeof t.kind === 'string' &&
				Object.hasOwn(kinds, t.kind) &&
				((day(t.start) && day(t.end)) || (timestamp(t.start) && timestamp(t.end))) &&
				Date.parse(t.start) < Date.parse(t.end)
		) &&
		Array.isArray(data.tournaments) &&
		data.tournaments.every(
			(t) =>
				typeof t?.title === 'string' &&
				day(t.start) &&
				day(t.end) &&
				t.start <= t.end &&
				Array.isArray(t.links) &&
				t.links.every(
					(l) => typeof l?.label === 'string' && typeof l.url === 'string' && provider(l.url)
				)
		)
	);
}

export function dateRange({ start, end }: Event) {
	return start === end
		? date.format(Date.parse(start))
		: date.formatRange(Date.parse(start), Date.parse(end));
}

export function when(t: Training) {
	if (day(t.start)) {
		// Google all-day end dates are exclusive; tournament end dates are inclusive.
		return dateRange({
			...t,
			end: new Date(Date.parse(t.end) - 86400000).toISOString().slice(0, 10)
		});
	}
	const start = Date.parse(t.start),
		end = Date.parse(t.end);
	return `${date.format(start)}, ${hour.format(start)}–${calendarDay.format(start) === calendarDay.format(end) ? '' : date.format(end) + ', '}${hour.format(end)}`;
}

export function agenda(snapshot: unknown, now: number) {
	const data = valid(snapshot) ? snapshot : null;
	const age = data ? now - Date.parse(data.updatedAt) : Infinity;
	const fresh = age >= -60000 && age < 86400000;
	const today = calendarDay.format(now);
	const trainings = (fresh && data ? data.trainings : [])
		.filter((t) => (day(t.end) ? t.end > today : Date.parse(t.end) > now))
		.sort((a, b) => Date.parse(a.start) - Date.parse(b.start));
	const weekly = new Intl.ListFormat('pl').format((data?.weekdays ?? [2, 4]).map((i) => days[i]));
	const tournaments = data?.tournaments ?? [];
	return {
		days:
			data && !fresh
				? 'Potwierdź terminy'
				: weekly
					? weekly[0].toUpperCase() + weekly.slice(1)
					: trainings.some(playable)
						? 'Według kalendarza'
						: fresh
							? 'Przerwa w zajęciach'
							: 'Potwierdź terminy',
		fresh,
		available: !!data,
		trainings,
		upcoming: tournaments
			.filter((t) => fresh && t.end >= today)
			.sort((a, b) => a.start.localeCompare(b.start)),
		past: tournaments.filter((t) => t.end < today).sort((a, b) => b.end.localeCompare(a.end))
	};
}
