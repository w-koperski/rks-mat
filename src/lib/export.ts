import { playable, type Training, type Tournament } from './schedule';

const utc = (ms: number) =>
	new Date(ms)
		.toISOString()
		.replace(/[-:]/g, '')
		.replace(/\.\d+Z$/, 'Z');

// RFC 5545 folds UTF-8 by octets, never inside a character.
function fold(line: string) {
	const encoder = new TextEncoder();
	let out = '',
		bytes = 0;
	for (const char of line) {
		const length = encoder.encode(char).length;
		if (bytes + length > 75) {
			out += '\r\n ';
			bytes = 1;
		}
		out += char;
		bytes += length;
	}
	return out;
}

export function exportCalendar(events: (Training | Tournament)[], now: number) {
	const lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//RKS Mat//Bykowina//PL'];
	for (const event of events.filter(playable)) {
		const { title, start, end } = event;
		const summary = title.replace(/[\\;,]/g, '\\$&').replace(/\r\n?|\n/g, '\\n');
		const uid = encodeURIComponent(`${start}-${title}`);
		lines.push('BEGIN:VEVENT', `UID:${uid}@rksmat.pl`, `DTSTAMP:${utc(now)}`, `SUMMARY:${summary}`);
		if (start.length === 10) {
			const exclusiveEnd = Date.parse(end) + ('links' in event ? 86400000 : 0);
			lines.push(
				'DTSTART;VALUE=DATE:' + start.replaceAll('-', ''),
				'DTEND;VALUE=DATE:' + utc(exclusiveEnd).slice(0, 8)
			);
		} else {
			lines.push('DTSTART:' + utc(Date.parse(start)), 'DTEND:' + utc(Date.parse(end)));
		}
		lines.push('END:VEVENT');
	}
	return [...lines, 'END:VCALENDAR', ''].map(fold).join('\r\n');
}
