import { registerStore, registerCapabilities } from '@reticlehq/browser';
import { get } from 'svelte/store';
import { calendar } from '$lib/calendar';

registerStore(
	'calendar',
	() => get(calendar),
	(notify) => calendar.subscribe(notify)
);
registerCapabilities({
	stores: ['calendar'],
	testids: ['first-visit', 'training-times', 'club-phone', 'club-email'],
	signals: []
});
