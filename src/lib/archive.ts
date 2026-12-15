import type { Tournament } from './schedule';

const manager = 'https://www.chessmanager.com/pl-pl/tournaments/';
const arbiter = 'https://www.chessarbiter.com/turnieje/';

export const anniversary: Tournament = {
	title: '20-lecie RKS „Mat” Ruda Śląska',
	start: '2025-12-13',
	end: '2025-12-13',
	links: [
		{ label: 'Open', url: manager + '5973140147273728' },
		{ label: 'Do lat 8', url: manager + '6711662306131968' },
		{ label: 'Do lat 10', url: manager + '5116980992147456' },
		{ label: 'Do lat 12', url: manager + '5691908502061056' }
	]
};

export const archive: Tournament[] = [
	anniversary,
	{
		title: 'Gramy dla WOŚP',
		start: '2025-01-24',
		end: '2025-01-24',
		links: [
			{ label: 'Open', url: arbiter + '2025/ti_77/' },
			{ label: 'Do lat 9', url: arbiter + '2025/ti_79/' },
			{ label: 'Do lat 12', url: arbiter + '2025/ti_78/' }
		]
	},
	{
		title: 'Rudzka Jesień',
		start: '2024-11-08',
		end: '2024-11-10',
		links: [
			{ label: 'Open', url: arbiter + '2024/ti_5402/' },
			{ label: 'Do lat 12', url: arbiter + '2024/ti_5401/' }
		]
	}
];
