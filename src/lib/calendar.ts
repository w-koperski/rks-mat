import { base } from '$app/paths';
import { readable } from 'svelte/store';
import { agenda, valid } from './schedule';

export const calendar = readable(agenda(null, Date.now()), (set) => {
	if (typeof window === 'undefined') return;
	let last: unknown = null;
	let request: AbortController | undefined;
	function update() {
		set(agenda(last, Date.now()));
	}
	async function refresh() {
		update();
		request?.abort();
		const controller = new AbortController();
		request = controller;
		const timer = setTimeout(() => controller.abort(), 8000);
		try {
			const response = await fetch(`${base}/schedule.json`, {
				cache: 'no-store',
				signal: controller.signal
			});
			if (!response.ok) return;
			const data: unknown = await response.json();
			if (valid(data) && !controller.signal.aborted) {
				last = data;
				update();
			}
		} catch {
			// The previous snapshot still expires on the local clock, even offline.
		} finally {
			clearTimeout(timer);
		}
	}
	function resume() {
		if (!document.hidden) void refresh();
	}
	const minute = setInterval(update, 60000);
	const sync = setInterval(resume, 900000);
	document.addEventListener('visibilitychange', resume);
	void refresh();
	return () => {
		request?.abort();
		clearInterval(minute);
		clearInterval(sync);
		document.removeEventListener('visibilitychange', resume);
	};
});
