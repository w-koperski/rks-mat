<script lang="ts">
	import { resolve } from '$app/paths';
	import { club } from '$lib/club';
	import { calendar } from '$lib/calendar';
	import { kinds, when } from '$lib/schedule';
	import Icon from '$lib/Icon.svelte';
	import Download from '$lib/Download.svelte';
	import Piece from '$lib/Piece.svelte';
	const grandPrix = $derived($calendar.trainings.find((event) => event.kind === 'grand-prix'));
</script>

<div class="intro board-cover">
	<div class="wrap">
		<Piece name="pion" />
		<div class="chapter-copy">
			<h1>Treningi</h1>
			<p>
				{club.venue} w Bykowinie<br />ul. Sztygarska 9,
				<span class="whitespace-nowrap">41-705 Ruda Śląska</span>
			</p>
			<a href={club.map} rel="external" class="inline-flex gap-2 items-center min-h-11 mt-2">
				Jak dojechać <Icon name="external" size={17} />
			</a>
		</div>
	</div>
</div>
<div class="wrap band split">
	<div>
		<h2>{$calendar.days}</h2>
		<p class="mt-6">
			Chcesz przyjść po raz pierwszy? Zadzwoń lub napisz, żeby ustalić grupę i godzinę zajęć.
		</p>
		<a class="link mt-3" href={resolve('/kontakt')}>
			Zapytaj o pierwszy trening <Icon name="arrow" />
		</a>
	</div>
	<div>
		{#if !$calendar.available}
			<h3>Godziny zajęć</h3>
			<dl class="mt-4">
				<div>
					<dt>Grupa początkująca</dt>
					<dd>wtorek 16:15–17:15<br />czwartek 16:00–17:15</dd>
				</div>
				<div>
					<dt>Grupa zaawansowana</dt>
					<dd>wtorek i czwartek<br />17:15–19:00</dd>
				</div>
			</dl>
			<p class="mt-4">
				Według <a href={club.timetable} rel="external">planu ODK RSM Country</a>. Przed wizytą
				potwierdź termin z klubem.
			</p>
		{:else if $calendar.fresh}
			<h3>Terminy i zmiany</h3>
			<Download events={$calendar.trainings} name="treningi" />
			{#if $calendar.trainings.length}
				<dl class="mt-4">
					{#each $calendar.trainings.slice(0, 12) as t, i (`${t.start}-${i}`)}
						<div>
							<dt>
								<strong class:text-crimson={t.kind !== 'training'}>
									{kinds[t.kind]}
								</strong>{#if t.title !== kinds[t.kind]}<br />{t.title}{/if}
							</dt>
							<dd>{when(t)}</dd>
						</div>
					{/each}
				</dl>
				{#if $calendar.trainings.length > 12}
					<details class="mt-4">
						<summary class="font-semibold text-crimson py-3">Dalsze terminy</summary>
						<dl>
							{#each $calendar.trainings.slice(12) as t, i (`${t.start}-${i}`)}
								<div>
									<dt>{kinds[t.kind]}{t.title !== kinds[t.kind] ? `: ${t.title}` : ''}</dt>
									<dd>{when(t)}</dd>
								</div>
							{/each}
						</dl>
					</details>
				{/if}
			{:else}<p class="mt-4">
					W kalendarzu nie ma zaplanowanych zajęć. Zapytaj klub o powrót do treningów.
				</p>{/if}
		{:else}
			<h3>Potwierdź termin</h3>
			<p class="mt-4">
				Plan może być nieaktualny. Zadzwoń do klubu: <a rel="external" href={club.tel}>
					{club.phone}
				</a>.
			</p>
		{/if}
		<section class="mt-10">
			<h3>Klubowe Grand Prix</h3>
			<p class="mt-3">
				{#if grandPrix}Najbliższy turniej: {when(grandPrix)}.
				{:else}Zwykle zaczynamy o 17:00. Dokładny termin potwierdź <a href={resolve('/kontakt')}>
						w klubie
					</a>.{/if}
				W dniu turnieju plan zajęć może się zmienić.
			</p>
		</section>
	</div>
</div>

<style>
	dl div {
		border-bottom: 1px solid #640c2940;
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 1rem;
		padding-block: 1.2rem;
	}
	dt {
		font-weight: 620;
	}
	dd {
		font-variant-numeric: tabular-nums;
	}
	@media (max-width: 1020px) {
		dl div {
			grid-template-columns: 1fr;
			gap: 0.45rem;
		}
	}
</style>
