<script lang="ts">
	import { resolve } from '$app/paths';
	import Piece from '$lib/Piece.svelte';
	import Coaches from '$lib/Coaches.svelte';
	import Results from '$lib/Results.svelte';
	import Icon from '$lib/Icon.svelte';
	import { calendar } from '$lib/calendar';
	import { club } from '$lib/club';
	import { when, kinds, playable } from '$lib/schedule';
	const first = $derived($calendar.trainings[0]);
	const next = $derived($calendar.trainings.find(playable));
</script>

<section class="hero">
	<div class="wrap stage">
		<div class="copy">
			<h1><span>Szachy na</span> <span>Bykowinie.</span></h1>
			<p>Rudzki Klub Sportowy „Mat”<br />Ruda Śląska, <span>od 2005 roku.</span></p>
			<a class="action" data-testid="first-visit" href={resolve('/kontakt')}>
				Zapytaj o pierwszy trening <Icon name="arrow" />
			</a>
		</div>
		<Piece name="skoczek" />
	</div>
</section>
<section class="wrap info" aria-label="Treningi i dojazd">
	<div class="fact">
		<Icon name="calendar" size={34} />
		<div>
			<a class="headline" data-testid="training-times" href={resolve('/treningi')}>
				{$calendar.days}
			</a>
			{#if first && first !== next}
				<p>
					<strong>{kinds[first.kind]}</strong>{first.title !== kinds[first.kind]
						? ` · ${first.title}`
						: ''}: {when(first)}
				</p>
			{/if}
			{#if next}<p>{next.title}: {when(next)}</p>{/if}
			<p>
				{#if $calendar.available && !$calendar.fresh}<a href={club.tel} rel="external">
						Zadzwoń: {club.phone}
					</a>{:else}<a href={resolve('/treningi')}>Sprawdź plan treningów</a>{/if}
			</p>
		</div>
	</div>
	<div class="fact">
		<Icon name="pin" size={34} />
		<div>
			<strong class="headline">{club.venue}</strong>
			<p>ul. Sztygarska 9, Ruda Śląska</p>
		</div>
	</div>
	<a class="link" rel="external" href={club.map}>Jak dojechać <Icon name="external" /></a>
</section>

<Coaches />
<Results />

<style>
	.hero {
		background: radial-gradient(ellipse 67% 106% at 73% 37%, #c74556 0%, #971335 43%, #600821 95%);
		color: var(--color-ivory);
		overflow: hidden;
	}
	.stage {
		position: relative;
		min-height: clamp(29rem, 44.5vw, 41.5rem);
		display: flex;
		align-items: center;
	}
	.copy {
		padding-block: 3.65rem 5.25rem;
		position: relative;
		z-index: 1;
		width: 55%;
	}
	h1 {
		font-size: clamp(4.5rem, 8.85vw, 8.25rem);
		line-height: 0.99;
		font-weight: 510;
		letter-spacing: -0.052em;
	}
	h1 span {
		display: block;
		animation: letterpress 0.86s var(--settle) backwards;
	}
	h1 span + span {
		animation-delay: 0.105s;
	}
	@keyframes letterpress {
		from {
			transform: translateY(0.14em);
			clip-path: inset(-20% -5% 76%);
		}
		to {
			transform: none;
			clip-path: inset(-20% -5% -35%);
		}
	}
	.copy p {
		font-size: clamp(1.18rem, 1.58vw, 1.5rem);
		line-height: 1.38;
		margin-block: 1.75rem 2rem;
		animation: invitation 0.7s var(--settle) 0.18s backwards;
	}
	.copy p span {
		white-space: nowrap;
	}
	@keyframes invitation {
		from {
			transform: translateX(-0.6rem);
			opacity: 0.72;
		}
	}
	.info {
		display: grid;
		align-items: center;
		grid-template-columns: 1fr 1.15fr auto;
		padding-block: clamp(1.8rem, 3vw, 3rem);
		gap: 2rem;
		border-bottom: 1px solid #640c2940;
		position: relative;
	}
	.info::after {
		content: '';
		position: absolute;
		bottom: -1px;
		left: 0;
		width: 100%;
		height: 1px;
		background: #640c295e;
		transform-origin: left;
		animation: rule 0.95s var(--settle) 0.75s backwards;
	}
	.fact {
		display: flex;
		gap: 1.15rem;
		align-items: baseline;
		color: var(--color-glaze);
	}
	.fact :global(svg) {
		align-self: flex-start;
		animation: stamp 0.5s var(--settle) 1s backwards;
	}
	@keyframes stamp {
		from {
			transform: scale(0.75) rotate(-8deg);
			opacity: 0.55;
		}
	}
	.fact + .fact {
		padding-left: clamp(1.25rem, 4vw, 4.5rem);
		border-left: 1px solid #640c2940;
	}
	.headline {
		display: block;
		font-size: clamp(1.3rem, 2vw, 1.9rem);
		font-weight: 680;
		letter-spacing: -0.035em;
		line-height: 1.16;
		text-decoration: none;
	}
	a.headline:hover {
		text-decoration: underline;
	}
	.fact p {
		font-size: 1rem;
		margin-top: 0.38rem;
		color: var(--color-ink);
	}
	@media (max-width: 940px) {
		.info {
			gap: 1rem;
		}
		.fact {
			gap: 0.65rem;
		}
		.fact + .fact {
			padding-left: 1rem;
		}
	}
	@media (max-width: 760px) {
		.hero {
			background: radial-gradient(ellipse 68% 65% at 73% 72%, #b63149, #8c1032 55%, #680a27);
		}
		.stage {
			min-height: calc(3rem + clamp(6.7rem, 29.4vw, 11.2rem) + var(--scene-height));
			--scene-height: min(74vw, 20rem);
			align-items: start;
		}
		h1 {
			font-size: clamp(3.35rem, 14.7vw, 5.6rem);
		}
		.copy {
			width: 100%;
			padding-block: 2.5rem min(26vw, 8rem);
		}
		.copy p span {
			display: inline-block;
		}
		.copy p {
			font-size: clamp(1rem, 3.8vw, 1.2rem);
			margin-block: 1.5rem;
			width: 55%;
		}
		.action {
			font-size: 1rem;
			gap: 0.4rem;
			padding: 0.85rem;
			width: min(53%, 17.5rem);
			text-wrap: balance;
		}
		.info {
			grid-template-columns: 1fr;
			gap: 1.3rem;
			padding-block: 1.65rem;
		}
		.fact,
		.fact + .fact {
			border: 0;
			padding: 0;
			gap: 1rem;
		}
		.fact p {
			margin-top: 0.2rem;
		}
		.info .link {
			margin: -1.3rem 0 -0.5rem 50px;
			justify-self: start;
		}
	}
	@media (max-width: 375px) {
		.action {
			font-size: 0.92rem;
			padding: 0.85rem 0.55rem;
		}
		.action :global(svg) {
			display: none;
		}
	}
</style>
