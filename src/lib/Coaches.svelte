<script lang="ts">
	import { base } from '$app/paths';
	import Icon from './Icon.svelte';
	const coaches = [
		{
			name: 'Anna Hampel',
			id: 'anna-hampel',
			intro: 'Instruktorka szachowa, wychowanka RKS „Mat”.',
			email: 'aniahampel8@gmail.com',
			bio: 'Zaczynała jako zawodniczka naszego klubu. Wielokrotnie zdobywała medale mistrzostw Śląska i grała w finałach mistrzostw Polski. Dziś jako instruktorka uczy kolejne pokolenie szachistów.'
		},
		{
			name: 'Dariusz Smagacz',
			id: 'dariusz-smagacz',
			intro: 'Instruktor szachowy, kandydat na mistrza krajowego.',
			email: 'dariuszszachista@onet.pl',
			bio: 'Trenował juniorów KŚ AZS Politechniki Śląskiej Gliwice. Nadal gra w rozgrywkach ligowych i pełni funkcję kapitana drużyny seniorów RKS „Mat”.'
		},
		{
			name: 'Marian Twardoń',
			id: 'marian-twardon',
			intro: 'Trener klasy pierwszej, mistrz FIDE.',
			email: 'mtwardon@interia.pl',
			bio: 'W latach 1993–2000 prowadził reprezentację Polski juniorów na mistrzostwach świata i Europy. Pracował z medalistkami: Dalią Blimke, Moniką Bobrowską (dziś Soćko), Joanną Worek, Agnieszką Szczygieł i Mariolą Woźniak. W 2020 roku wprowadził KSz „Skoczek” Czerwionka-Leszczyny do I ligi juniorów. W 2023 roku z UKS „Goniec” Staniątki zajął w niej szóste miejsce. Kierował szkoleniem w Śląskiej Akademii Szachowej.'
		}
	];
</script>

<section class="wrap band" id="szkoleniowcy">
	<h2>Szkoleniowcy</h2>
	<div class="team">
		{#each coaches as coach (coach.id)}
			<article>
				<img
					loading="lazy"
					src={`${base}/${coach.id}.webp`}
					srcset={`${base}/${coach.id}-small.webp 480w, ${base}/${coach.id}.webp 840w`}
					sizes="(max-width:760px) 89vw, (max-width:1450px) 27vw, 394px"
					alt={coach.name}
					width="840"
					height="560"
				/>
				<h3>{coach.name}</h3>
				<p>{coach.intro}</p>
				<details>
					<summary data-testid={coach.id}>
						<span class="label">Pełny biogram <span class="sr-only">– {coach.name}</span></span>
						<Icon name="plus" />
					</summary>
					<div class="bio">
						<p>{coach.bio}</p>
						<a class="link" href={'mailto:' + coach.email}>{coach.email}</a>
					</div>
				</details>
			</article>
		{/each}
	</div>
	<p class="mt-6 text-sm">Zdjęcie Anny Hampel: Walusza Fotografia</p>
</section>

<style>
	.team {
		display: grid;
		grid-template-columns: repeat(3, minmax(0, 1fr));
		gap: clamp(1.2rem, 2.4vw, 2.9rem);
		margin-top: clamp(1.9rem, 3.8vw, 4rem);
	}
	article {
		display: grid;
		grid-template-rows: subgrid;
		grid-row: span 4;
		gap: 0.65rem;
	}
	img {
		aspect-ratio: 3/2;
		object-fit: cover;
		filter: grayscale(1) sepia(0.18) contrast(1.04);
	}
	/* All photos travel together on wide screens. No featured or delayed profile. */
	@supports (animation-timeline: view()) {
		@media (prefers-reduced-motion: no-preference) {
			img {
				animation: develop linear both;
				animation-timeline: view();
				animation-range: entry 0% entry 75%;
			}
		}
	}
	@keyframes develop {
		from {
			clip-path: inset(0 0 16%);
			transform: translateY(1.25rem);
		}
		to {
			clip-path: inset(0);
			transform: none;
		}
	}
	h3 {
		margin-top: 0.75rem;
	}
	details {
		border-block: 1px solid #640c2938;
		margin-top: 0.7rem;
		align-self: start;
		interpolate-size: allow-keywords;
	}
	summary {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 1rem;
		font-weight: 650;
		color: var(--color-crimson);
		padding-block: 1rem;
		list-style: none;
		border-radius: 3px;
		transition: color 0.22s ease;
	}
	summary::-webkit-details-marker {
		display: none;
	}
	summary:hover {
		color: var(--color-glaze);
	}
	summary:focus-visible {
		outline: 2px solid var(--color-crimson);
		outline-offset: 3px;
	}
	summary :global(svg) {
		transition: transform 0.34s cubic-bezier(0.34, 1.3, 0.64, 1);
	}
	summary:hover :global(svg) {
		transform: rotate(90deg);
	}
	details[open] summary :global(svg),
	details[open] summary:hover :global(svg) {
		transform: rotate(45deg);
	}
	details::details-content {
		block-size: 0;
		opacity: 0;
		overflow-y: clip;
		transition:
			block-size 0.34s cubic-bezier(0.22, 1, 0.36, 1),
			opacity 0.24s ease,
			content-visibility 0.34s allow-discrete;
	}
	details[open]::details-content {
		block-size: auto;
		opacity: 1;
	}
	.bio {
		padding-top: 1px;
	}
	details .link {
		margin: 0.5rem 0 1rem;
	}
	@media (prefers-reduced-motion: reduce) {
		details::details-content,
		summary,
		summary :global(svg) {
			transition: none;
		}
	}
	@media (max-width: 760px) {
		.team {
			grid-template-columns: 1fr;
			gap: 2.5rem;
		}
		article {
			grid-template-rows: auto;
			grid-row: auto;
		}
	}
</style>
