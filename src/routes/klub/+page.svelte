<script lang="ts">
	import { base } from '$app/paths';
	import { club } from '$lib/club';
	import { anniversary } from '$lib/archive';
	import Coaches from '$lib/Coaches.svelte';
	import Groups from '$lib/Groups.svelte';
	import Icon from '$lib/Icon.svelte';
	import Piece from '$lib/Piece.svelte';
</script>

<div class="intro board-cover">
	<div class="wrap">
		<Piece name="krol" />
		<div class="chapter-copy">
			<h1>RKS „Mat”</h1>
			<p>
				Trenujemy w domu kultury na Bykowinie i w rudzkich szkołach podstawowych. W ligach gramy
				dwiema drużynami: juniorską i seniorską.
			</p>
		</div>
	</div>
</div>
<section class="wrap band split">
	<h2>Od 2005 roku</h2>
	<div class="space-y-5">
		<p>
			7 grudnia 2005 roku Marian Twardoń założył Rudzki Klub Sportowy „Mat” i został jego pierwszym
			prezesem. W latach 2010–2021 klubem kierował śp. Adam Wrocławczyk. W 2011 roku uzyskaliśmy
			licencję Polskiego Związku Szachowego.
		</p>
		<p>
			W 2021 roku funkcję prezesa objął Dariusz Smagacz. Wśród wychowanków klubu są medaliści
			mistrzostw Śląska i finaliści mistrzostw Polski.
		</p>
		<a class="link" rel="external" href={club.facebook}>
			Zdjęcia i relacje na Facebooku <Icon name="external" />
		</a>
	</div>
</section>
<section id="jubileusz" class="bg-[#e2eee5] band">
	<div class="wrap split">
		<h2>Turniej na 20-lecie</h2>
		<div>
			<p>
				13 grudnia 2025 roku świętowaliśmy jubileusz turniejem szachów szybkich w Szkole Podstawowej
				nr 23 im. Jana Brzechwy w Rudzie Śląskiej. Zagraliśmy w czterech grupach. Sprawdź wyniki
				każdej z nich:
			</p>
			<Groups event={anniversary} />
		</div>
	</div>
</section>
<Coaches />
<section class="porcelain band">
	<div class="wrap split">
		<div
			class="set"
			role="img"
			aria-label="Porcelanowe figury z bordowym paskiem: wieża, skoczek i pion"
		>
			<img
				class="rook"
				src="{base}/wieza-small.webp"
				width="260"
				height="449"
				alt=""
				loading="lazy"
			/>
			<img
				class="knight"
				src="{base}/skoczek-small.webp"
				width="360"
				height="581"
				alt=""
				loading="lazy"
			/>
			<img
				class="pawn"
				src="{base}/pion-small.webp"
				width="260"
				height="457"
				alt=""
				loading="lazy"
			/>
		</div>
		<div>
			<h2>Skoczek z Bykowiny</h2>
			<p class="mt-6">
				Biały skoczek z naszego herbu dał początek zestawowi bierek na tej stronie. Dołączyły do
				niego wieża, pion, król, goniec i hetman. Dlaczego porcelana? Na Bykowinie działała fabryka
				porcelany „Huta Franciszka”, którą mieszkańcy nazywali „Porcelanką”.
			</p>
			<a
				class="inline-flex items-center gap-2 min-h-11 mt-4"
				href="https://muzeum.rsl.pl/wystawy/zbiory/eksponat-miesiaca-aktualna-wystawa"
			>
				Porcelana w zbiorach miejskiego muzeum <Icon name="external" size={17} />
			</a>
		</div>
	</div>
</section>

<style>
	@media (max-width: 760px) {
		h1 {
			width: max-content;
			max-width: 150%;
		}
	}
	.porcelain {
		background: radial-gradient(
			ellipse at 29% 42%,
			#b33247,
			var(--color-crimson) 41%,
			var(--color-glaze)
		);
		color: var(--color-ivory);
	}
	.set {
		position: relative;
		align-self: center;
		justify-self: center;
		isolation: isolate;
		width: min(100%, 30rem);
		aspect-ratio: 1.55;
	}
	.set::before {
		content: '';
		position: absolute;
		inset: 73% -4% -4%;
		background: radial-gradient(ellipse, #370216a3, transparent 70%);
	}
	.set img {
		position: absolute;
		filter: drop-shadow(0.15rem 0.3rem 0.18rem #43061b85);
	}
	.rook {
		width: 26%;
		left: 5%;
		bottom: 12%;
		--start: -15%;
	}
	.knight {
		width: 37%;
		left: 30%;
		bottom: 5%;
		--start: 0%;
	}
	.pawn {
		width: 22%;
		right: 9%;
		bottom: 8%;
		--start: 15%;
	}
	@supports (animation-timeline: view()) {
		@media (prefers-reduced-motion: no-preference) {
			.set {
				view-timeline-name: --set;
			}
			.set img {
				animation: assemble linear both;
				animation-timeline: --set;
				animation-range: entry 0% entry 90%;
			}
		}
	}
	@keyframes assemble {
		from {
			translate: var(--start) 12%;
			opacity: 0.65;
		}
		to {
			translate: none;
			opacity: 1;
		}
	}
</style>
