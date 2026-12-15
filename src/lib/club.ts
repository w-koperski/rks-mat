export const club = {
	phone: '+48 537 884 283',
	tel: 'tel:+48537884283',
	email: 'rks.mat.szachy@gmail.com',
	map: 'https://goo.gl/maps/sSFe8TpYa4q77qAN8',
	facebook: 'https://www.facebook.com/rks.mat.rsl',
	venue: 'ODK RSM Country',
	address: 'ul. Sztygarska 9, 41-705 Ruda Śląska',
	timetable: 'https://www.rsm.com.pl/country/harmonogram-zajec/'
};

export const pages = [
	{
		path: '/',
		name: 'Szachy na Bykowinie',
		description:
			'Rudzki Klub Sportowy „Mat” w Rudzie Śląskiej. Poznaj szkoleniowców, sprawdź terminy treningów na Bykowinie i zapytaj o pierwsze zajęcia.'
	},
	{
		path: '/treningi',
		name: 'Treningi',
		description:
			'Plan zajęć szachowych w ODK RSM Country, zmiany terminów, Grand Prix i informacje przed pierwszym treningiem.'
	},
	{
		path: '/turnieje',
		name: 'Turnieje',
		description:
			'Turnieje szachowe RKS „Mat” w Rudzie Śląskiej. Terminy, grupy, zapisy i wyniki w ChessArbiter i ChessManager.'
	},
	{
		path: '/klub',
		name: 'Klub',
		description:
			'Od pierwszych zajęć w 2005 roku po jubileuszowy turniej w Bykowinie. Historia i szkoleniowcy RKS „Mat”.'
	},
	{
		path: '/kontakt',
		name: 'Kontakt',
		description:
			'Zadzwoń lub napisz do RKS „Mat”. Trenujemy w ODK RSM Country przy ul. Sztygarskiej 9 w Rudzie Śląskiej.'
	}
] as const;
export const origin = 'https://rksmat.pl';
