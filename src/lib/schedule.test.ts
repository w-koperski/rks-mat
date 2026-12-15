import { expect, test } from 'vitest';
import { agenda, when } from './schedule';
import { exportCalendar } from './export';

const now = Date.parse('2026-12-31T23:10:00Z');
const empty = {
	updatedAt: new Date(now).toISOString(),
	weekdays: [],
	trainings: [],
	tournaments: []
};

test('a calendar with only cancellations and notices shows a break', () => {
	const cancelled = {
		title: 'Trening',
		kind: 'cancelled',
		start: '2027-01-02T16:30:00Z',
		end: '2027-01-02T18:00:00Z'
	};
	expect(agenda({ ...empty, trainings: [cancelled] }, now)).toMatchObject({
		days: 'Przerwa w zajęciach',
		trainings: [cancelled]
	});
});

test('a Warsaw all-day break uses inclusive display dates across DST', () => {
	const event = {
		title: 'Przerwa',
		kind: 'notice',
		start: '2027-03-27',
		end: '2027-03-29'
	} as const;
	expect(when(event)).toMatch(/27\D+28 marca 2027/);
	expect(when({ ...event, start: '2027-03-28T15:15:00Z', end: '2027-03-28T17:00:00Z' })).toContain(
		'17:15–19:00'
	);
});

test('a missing snapshot gives normal days, a fresh empty calendar never invents sessions', () => {
	expect(agenda(null, now).days).toBe('Wtorki i czwartki');
	expect(agenda(empty, now)).toMatchObject({
		days: 'Przerwa w zajęciach',
		trainings: [],
		fresh: true
	});
});

test('weekday changes come from the series, not a rescheduled session', () => {
	const moved = {
		title: 'Juniorzy',
		kind: 'moved',
		start: '2027-01-02T16:30:00Z',
		end: '2027-01-02T18:00:00Z'
	};
	const notice = { title: 'Przerwa', kind: 'notice', start: '2026-12-24', end: '2027-01-01' };
	const snapshot = { ...empty, weekdays: [3, 5], trainings: [notice, moved] };
	expect(agenda(snapshot, now)).toMatchObject({ days: 'Środy i piątki', trainings: [moved] });
	expect(agenda(snapshot, now + 86400000)).toMatchObject({
		days: 'Potwierdź terminy',
		fresh: false,
		trainings: []
	});
});

test('calendar export preserves Warsaw offsets and Polish names without publishing cancellations', () => {
	const title = 'Szachy, ' + 'Łąka'.repeat(20);
	const training = {
		kind: 'training',
		title,
		start: '2027-01-03T17:15:00+01:00',
		end: '2027-01-03T19:00:00+01:00'
	} as const;
	const result = exportCalendar(
		[
			training,
			{ ...training, title: 'Odwołane', kind: 'cancelled' },
			{ title: 'Open', start: '2027-01-03', end: '2027-01-05', links: [] }
		],
		now
	);
	expect(result).toContain('DTSTART:20270103T161500Z');
	expect(result).toContain('DTEND;VALUE=DATE:20270106');
	expect(result.replaceAll('\r\n ', '')).toContain('SUMMARY:Szachy\\, ' + 'Łąka'.repeat(20));
	expect(result).not.toContain('Odwołane');
	for (const line of result.split('\r\n'))
		expect(new TextEncoder().encode(line).length).toBeLessThanOrEqual(75);
});

test('finished events move to results only after their last Warsaw day', () => {
	const cup = { title: 'Puchar', start: '2026-12-12', end: '2027-01-01', links: [] };
	const snapshot = { ...empty, tournaments: [cup] };
	expect(agenda(snapshot, now)).toMatchObject({ upcoming: [cup], past: [] });
	expect(agenda(snapshot, Date.parse('2027-01-01T23:00:00Z'))).toMatchObject({
		upcoming: [],
		past: [cup]
	});
});

test('a malformed or untrusted snapshot cannot inject links or claim a break', () => {
	const links = [{ label: 'Open', url: 'https://chessmanager.com.attacker.test/' }];
	for (const value of [
		{ ...empty, weekdays: [8] },
		{ ...empty, trainings: [{}] },
		{ ...empty, tournaments: [{ title: 'Cup', start: '2027-01-02', end: '2027-01-02', links }] }
	]) {
		expect(agenda(value, now).fresh).toBe(false);
	}
});
