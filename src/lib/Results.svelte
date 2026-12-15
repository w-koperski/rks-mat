<script lang="ts">
	import { resolve } from '$app/paths';
	import Icon from './Icon.svelte';
</script>

<section class="results band">
	<div class="wrap split">
		<div class="caption">
			<h2>Przy szachownicy</h2>
			<a class="link mt-6" href={resolve('/turnieje')}>Turnieje i wyniki <Icon name="arrow" /></a>
			<svg aria-hidden="true" viewBox="0 0 240 240" class="diagram">
				<defs>
					<pattern id="squares" width="60" height="60" patternUnits="userSpaceOnUse">
						<path d="M0 0h30v30H0zM30 30h30v30H30z" fill="#eff5ea" />
					</pattern>
				</defs>
				<rect width="240" height="240" fill="#bcd7cb" />
				<rect width="240" height="240" fill="url(#squares)" />
				<!-- b1 – c3 – e4 – f6 – h7 -->
				<path
					class="path"
					d="M45 225L75 165L135 135L165 75L225 45"
					stroke="currentColor"
					stroke-width="2"
					fill="none"
					pathLength="1"
				/>
				<g fill="currentColor">
					<circle cx="45" cy="225" r="4" /><circle cx="75" cy="165" r="4" /><circle
						cx="135"
						cy="135"
						r="4"
					/><circle cx="165" cy="75" r="4" />
					<g class="marker">
						<circle r="15" />
						<path
							fill="var(--color-ivory)"
							d="M-8 9H8V6H-8ZM-6 4Q-7 1-2-2L-2-4Q-11 0-9-5L-3-9L-1-12L0-9Q9-6 6 4Z"
						/>
						<circle cx="-4" cy="-6" r="1" />
					</g>
				</g>
			</svg>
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
	.diagram {
		width: min(14rem, 58%);
		margin-top: 2.5rem;
		color: var(--color-glaze);
	}
	.marker {
		transform: translate(225px, 45px);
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
	@keyframes line {
		from {
			stroke-dashoffset: 1;
		}
		to {
			stroke-dashoffset: 0;
		}
	}
	@keyframes moves {
		from {
			transform: translate(45px, 225px);
		}
		25% {
			transform: translate(75px, 165px);
		}
		50% {
			transform: translate(135px, 135px);
		}
		75% {
			transform: translate(165px, 75px);
		}
		to {
			transform: translate(225px, 45px);
		}
	}
	@supports (animation-timeline: view()) {
		@media (prefers-reduced-motion: no-preference) {
			.diagram {
				view-timeline-name: --diagram;
			}
			.path {
				stroke-dasharray: 1;
				animation: line linear both;
			}
			.marker {
				animation: moves linear both;
			}
			.path,
			.marker {
				animation-timeline: --diagram;
				animation-range: entry 0% cover 42%;
			}
			.record > div + div::before {
				animation: rule linear both;
				animation-timeline: view();
				animation-range: entry 0% cover 16%;
			}
		}
	}
	@media (max-width: 760px) {
		.caption {
			padding-right: 29%;
		}
		.caption h2 {
			font-size: clamp(1.85rem, 7.8vw, 3rem);
		}
		.diagram {
			position: absolute;
			top: 0;
			right: 0;
			margin: 0;
			width: 27%;
		}
	}
	p {
		margin-top: 0.55rem;
	}
</style>
