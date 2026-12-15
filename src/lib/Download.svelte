<script lang="ts">
	import { playable, type Training, type Tournament } from './schedule';
	import { exportCalendar } from './export';
	let { events, name }: { events: (Training | Tournament)[]; name: string } = $props();
	function download() {
		const file = new Blob([exportCalendar(events, Date.now())], {
			type: 'text/calendar;charset=utf-8'
		});
		const link = document.createElement('a');
		link.download = `rks-mat-${name}.ics`;
		link.href = URL.createObjectURL(file);
		link.click();
		setTimeout(() => URL.revokeObjectURL(link.href), 10000);
	}
</script>

{#if events.some(playable)}
	<button class="link underline underline-offset-4" onclick={download}>
		Pobierz terminy do kalendarza (.ics)
	</button>
{/if}
