<script lang="ts">
	const paths = {
		arrow: 'M3 12h18m-7-7 7 7-7 7',
		external: 'M5 19 19 5M6 5h13v13',
		calendar:
			'M7 2v5m10-5v5M3 10h18M5 4h14q2 0 2 2v13q0 2-2 2H5q-2 0-2-2V6q0-2 2-2ZM8 14h2m4 0h2m-8 3h2',
		pin: 'M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0ZM15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z',
		phone: 'M7 3H4Q2 3 3 8q3 10 13 13 5 1 5-1v-4l-5-2-2 2q-4-2-6-6l2-2Z',
		mail: 'M2 5h20v14H2zM2 5l10 8L22 5',
		plus: 'M4 12h16M12 4v16',
		replay: 'M4 4v6h6M4 10a8.5 8.5 0 1 1 .5 6'
	};
	let { name, size = 21 }: { name: keyof typeof paths; size?: number } = $props();
</script>

<svg
	aria-hidden="true"
	width={size}
	height={size}
	viewBox="0 0 24 24"
	stroke="currentColor"
	stroke-width="1.7"
	stroke-linecap="round"
	stroke-linejoin="round"
	fill="none"
>
	<path d={paths[name]} />
</svg>
