<script lang="ts">
	import { base } from '$app/paths';
	import Icon from './Icon.svelte';
	import { onMount } from 'svelte';
	const pieces = {
		skoczek: { label: 'skoczka', width: 800, height: 1290, small: 360, file: 1, rank: 2 },
		pion: { label: 'piona', width: 520, height: 913, small: 260, file: 0, rank: 2 },
		wieza: { label: 'wieży', width: 520, height: 897, small: 260, file: 1, rank: 0 }
	};
	let { name }: { name: keyof typeof pieces } = $props();
	const model = $derived(pieces[name]);

	// Project a square board onto the studio floor. The destination is (0,0).
	function point(file: number, rank: number) {
		const scale = 1 / (1 + 0.38 * rank);
		return `${(500 + 540 * file * scale).toFixed(1)},${(820 - 134 * rank * scale).toFixed(1)}`;
	}
	const tiles = Array.from({ length: 64 }, (_, i) => {
		const file = (i % 8) - 4,
			rank = Math.floor(i / 8) - 1;
		const x = file - 0.5,
			y = rank - 0.5;
		return {
			points: [point(x, y), point(x + 1, y), point(x + 1, y + 1), point(x, y + 1)].join(' '),
			light: (file + rank) % 2 === 0,
			home: file === 0 && rank === 0,
			file,
			rank,
			distance: Math.abs(file) + Math.abs(rank)
		};
	});
	let move = $state(0);
	let canReplay = $state(false);
	onMount(() => {
		canReplay = true;
	});
</script>

{#key move}
	<div class="scene {name}" aria-hidden="true" style:--mask={`url('${base}/${name}-small.webp')`}>
		<div class="studio"></div>
		<svg viewBox="0 0 1000 1000" class="board">
			<defs>
				<linearGradient id="glaze" x2="0.25" y2="1">
					<stop stop-color="#fff4d7" /><stop offset="1" stop-color="#d68b70" />
				</linearGradient>
			</defs>
			{#each tiles as tile (tile.points)}
				<polygon
					class:landing={tile.home}
					style:--delay={`${tile.distance * 48}ms`}
					points={tile.points}
					fill={tile.home
						? 'url(#glaze)'
						: tile.file === model.file && tile.rank === model.rank
							? '#de8c73'
							: tile.light
								? '#b84454'
								: '#41071b'}
				/>
			{/each}
		</svg>
		<div class="floor-shadow play"></div>
		<div class="glow"></div>
		<div class="piece play">
			<div class="porcelain">
				<img
					alt=""
					src={`${base}/${name}-bykowina.webp`}
					srcset={`${base}/${name}-small.webp ${model.small}w, ${base}/${name}-bykowina.webp ${model.width}w`}
					sizes={name === 'skoczek'
						? '(max-width:760px) 36vw, (max-width:1350px) 24vw, 375px'
						: '(max-width:760px) 20vw, (max-width:1440px) 14vw, 200px'}
					width={model.width}
					height={model.height}
					fetchpriority="high"
				/>
			</div>
		</div>
	</div>
{/key}
{#if canReplay}
	<button
		class:compact={name !== 'skoczek'}
		aria-label={`Powtórz ruch ${model.label}`}
		onclick={() => move++}
	>
		{#key move}<span class="dial" class:spinning={move > 0}>
				<Icon name="replay" size={18} />
			</span>{/key}
		<span>Powtórz ruch</span>
	</button>
{/if}

<style>
	.scene,
	.piece,
	.floor-shadow,
	.board,
	button {
		position: absolute;
	}
	.scene {
		--from-x: 30.7%;
		height: 100%;
		aspect-ratio: 1;
		left: 75%;
		transform: translateX(-50%);
		bottom: 0;
		pointer-events: none;
	}
	.studio {
		position: absolute;
		inset: -10% -55% 0;
		background: linear-gradient(
			115deg,
			transparent 26%,
			#ffad7b21 42%,
			transparent 49%,
			#ffcc8a0f 55%,
			transparent 64%
		);
		mask-image: radial-gradient(closest-side, black 35%, transparent);
		animation: light 1.65s var(--settle) backwards;
	}
	@keyframes light {
		from {
			transform: translateX(-22%);
			opacity: 0.2;
		}
	}
	.board {
		width: 300%;
		left: -100%;
		bottom: 0;
		height: 100%;
		overflow: visible;
		mask-image:
			linear-gradient(transparent 56%, #000 80%),
			linear-gradient(90deg, transparent 11%, black 42%, black 73%, transparent 93%);
		mask-composite: intersect;
	}
	polygon {
		animation: tiles 0.68s var(--settle) var(--delay) backwards;
	}
	polygon.landing {
		animation: land 1.4s ease-out backwards;
	}
	@keyframes tiles {
		from {
			opacity: 0.2;
			transform: translateY(25px);
		}
	}
	@keyframes land {
		0%,
		30% {
			opacity: 0.38;
		}
		66% {
			opacity: 0.72;
		}
		75%,
		100% {
			opacity: 1;
		}
	}
	.glow {
		position: absolute;
		left: 22%;
		bottom: 11%;
		width: 58%;
		height: 13%;
		border-radius: 50%;
		background: radial-gradient(ellipse, #ffe2ae6b, transparent 71%);
		opacity: 0;
		animation: impact 0.72s ease-out 1s;
	}
	@keyframes impact {
		from {
			opacity: 1;
			transform: scale(0.7);
		}
		to {
			opacity: 0;
			transform: scale(1.7);
		}
	}
	.piece,
	.floor-shadow {
		inset: 0;
		transform-origin: 50% 82%;
	}
	.porcelain {
		width: 47%;
		position: absolute;
		left: 25%;
		bottom: 13.6%;
		filter: drop-shadow(0.25rem 0.4rem 0.4rem #48071d33);
	}
	.porcelain::after {
		content: '';
		position: absolute;
		inset: 0;
		mask: var(--mask) center / 100% 100% no-repeat;
		background: linear-gradient(
				108deg,
				transparent 36%,
				#fff5cd26 44%,
				#fffdfa9e 49%,
				#fff6d633 53%,
				transparent 62%
			)
			145% 0 / 300% 100%;
		animation: shine 1.05s ease-in-out 0.89s;
	}
	@keyframes shine {
		to {
			background-position: -45% 0;
		}
	}
	.floor-shadow {
		background: radial-gradient(ellipse 25% 5% at 51% 82%, #2b0010 50%, transparent 98%);
	}
	/* Let the cast shadow fade beyond the scene without changing the move's origin. */
	.floor-shadow::after {
		content: '';
		position: absolute;
		left: 28%;
		top: 77%;
		width: 80%;
		height: 12%;
		background: radial-gradient(ellipse closest-side, #38071fc9, transparent);
	}
	.play {
		animation: mat-knight-jump 1s cubic-bezier(0.4, 0.04, 0.27, 1) 0.22s backwards;
	}
	.floor-shadow.play {
		animation-name: cast;
	}
	/* On the chapter pages the sliding piece and its shadow stay in contact. */
	.scene:is(.pion, .wieza) {
		left: 74%;
		height: min(calc(100% - 1.75rem), 32vw, 29rem);
	}
	.pion .porcelain {
		width: 39%;
		left: 30.5%;
		bottom: 14%;
	}
	.wieza .porcelain {
		width: 43%;
		left: 28.5%;
		bottom: 14%;
	}
	.scene:is(.pion, .wieza) .board {
		transform: none;
	}
	.pion .play {
		animation-name: mat-pawn-advance;
	}
	.wieza .play {
		animation-name: mat-rook-slide;
	}
	@keyframes -global-mat-pawn-advance {
		from {
			transform: translateY(-15.2%) scale(0.568);
		}
		to {
			transform: none;
		}
	}
	@keyframes -global-mat-rook-slide {
		from {
			transform: translateX(54%);
		}
		to {
			transform: none;
		}
	}
	/* Origin (1,2) projects to (807,668); the shadow stays on the board. */
	@keyframes -global-mat-knight-jump {
		from {
			transform: translate(var(--from-x), -15.2%) scale(0.568);
		}
		47% {
			transform: translate(calc(var(--from-x) * 0.52), -23%) scale(0.75) rotate(-5deg);
		}
		87% {
			transform: translateY(0.5%) scale(1.005, 0.99);
		}
		to {
			transform: none;
		}
	}
	@keyframes cast {
		from {
			transform: translate(var(--from-x), -15.2%) scale(0.568);
		}
		47% {
			transform: translate(calc(var(--from-x) * 0.52), -8%) scale(0.72);
			opacity: 0.2;
			filter: blur(8px);
		}
		87%,
		to {
			transform: none;
		}
	}
	button {
		display: flex;
		z-index: 2;
		align-items: center;
		gap: 0.55rem;
		left: 0;
		bottom: 3%;
		font-size: 0.875rem;
		font-weight: 620;
		height: 44px;
	}
	.dial {
		display: grid;
		place-items: center;
		width: 32px;
		height: 32px;
		border-radius: 50%;
		border: 1px solid #fff9ed99;
		transition:
			transform 0.48s var(--settle),
			background 0.25s,
			color 0.25s;
	}
	button.compact {
		left: auto;
		right: 0;
		top: 0.55rem;
		bottom: auto;
	}
	.compact .dial {
		background: #540923b3;
		width: 44px;
		height: 44px;
	}
	.compact span + span {
		display: none;
	}
	button:is(:hover, :focus-visible) .dial {
		color: var(--color-glaze);
		background: var(--color-ivory);
		transform: rotate(-40deg);
	}
	.spinning {
		animation: dial 1.22s var(--settle);
	}
	@keyframes dial {
		from {
			rotate: 1turn;
		}
	}
	@media (min-width: 761px) and (max-width: 970px) {
		button {
			bottom: 1.2%;
		}
	}
	@media (max-width: 760px) {
		.scene.pion {
			left: 78%;
			height: min(49vw, 15rem);
		}
		.scene.wieza {
			left: 72%;
			height: min(37vw, 15rem, calc(100% - 3rem));
		}
		.scene {
			height: var(--scene-height);
			left: 78%;
			/* Shear the far ranks left by one horizontal unit per vertical unit. */
			--from-x: 15.5%;
		}
		.board {
			transform-origin: 50% 82%;
			transform: skewX(45deg);
		}
		button {
			bottom: 3%;
			font-size: 0.81rem;
		}
	}
	@media (prefers-reduced-motion: reduce) {
		button {
			display: none;
		}
	}
</style>
