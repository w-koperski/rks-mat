<script lang="ts">
	import { resolve } from '$app/paths';
	import { onMount } from 'svelte';
	import Icon from './Icon.svelte';
	import Piece from './Piece.svelte';

	let stage: HTMLDivElement;
	let waiting = $state(true);
	onMount(() => {
		if (!('IntersectionObserver' in window)) {
			waiting = false;
			return;
		}
		const observer = new IntersectionObserver(
			([entry]) => {
				if (entry.intersectionRatio < 0.6) return;
				waiting = false;
				observer.disconnect();
			},
			{ threshold: 0.6 }
		);
		observer.observe(stage);
		return () => observer.disconnect();
	});
</script>

<section class="results band">
	<div class="wrap split">
		<div class="caption">
			<h2>Przy szachownicy</h2>
			<a class="link mt-6" href={resolve('/turnieje')}>Turnieje i wyniki <Icon name="arrow" /></a>
			<div class="stage" bind:this={stage} class:waiting>
				<Piece name="hetman" />
			</div>
		</div>
		<div class="record">
			<div>
				<h3>Mistrzostwa międzywojewódzkie juniorów</h3>
				<p>
					Hanna Urban nie przegrała ani jednej partii. Zajęła drugie miejsce i awansowała do
					mistrzostw Polski 2026.
				</p>
			</div>
			<div>
				<h3>Puchar Śląska w Ustroniu</h3>
				<p>
					Wśród zawodników do lat 12 Leon Lewiński zajął pierwsze miejsce, a Szymon Ekiert trzecie.
					W grupie do lat 10 zagrał Miłosz Tyrka.
				</p>
			</div>
			<div>
				<h3>Puchar Prezydenta Miasta Chorzowa</h3>
				<p>
					Laura Bukowiecka była druga wśród dziewcząt do lat 10. Leon Lewiński zajął czwarte miejsce
					wśród chłopców do lat 12.
				</p>
			</div>
			<div>
				<h3>Półfinały mistrzostw Polski</h3>
				<p>W Jastrzębiej Górze nasz klub reprezentował Adam Żyznowski.</p>
			</div>
		</div>
	</div>
</section>

<style>
	.results {
		background: #e2eee5;
	}
	.caption {
		position: relative;
	}
	.stage {
		position: relative;
		height: min(23vw, 21rem);
		margin-top: 1.5rem;
		overflow: clip;
		pointer-events: none;
		mask-image:
			linear-gradient(to right, transparent, black 18% 82%, transparent),
			linear-gradient(to top, transparent, black 14%);
		mask-composite: intersect;
	}
	@media (scripting: enabled) {
		.waiting {
			--queen-motion: paused;
		}
	}
	.record > div {
		position: relative;
		padding-block: 1.75rem;
	}
	.record > div:first-child {
		padding-top: 0.25rem;
	}
	.record > div:last-child {
		padding-bottom: 0;
	}
	.record > div + div::before {
		content: '';
		position: absolute;
		inset: 0 0 auto;
		height: 1px;
		background: #32534955;
		transform-origin: left;
	}
	@supports (animation-timeline: view()) {
		@media (prefers-reduced-motion: no-preference) {
			.record > div + div::before {
				animation: rule linear both;
				animation-timeline: view();
				animation-range: entry 0% cover 16%;
			}
		}
	}
	@media (max-width: 760px) {
		.caption {
			padding-right: 33%;
			min-height: min(40vw, 11rem);
			display: flex;
			flex-direction: column;
			align-items: flex-start;
			justify-content: center;
		}
		.caption h2 {
			font-size: clamp(1.85rem, 7.8vw, 3rem);
		}
		.stage {
			position: absolute;
			top: 50%;
			transform: translateY(-50%);
			right: 0;
			margin: 0;
			width: 31%;
			height: min(40vw, 11rem);
		}
	}
	p {
		margin-top: 0.55rem;
	}
</style>
