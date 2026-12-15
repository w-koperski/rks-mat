<script lang="ts">
	import { calendar } from '$lib/calendar';
	import { club } from '$lib/club';
	import { archive } from '$lib/archive';
	import { dateRange, type Tournament } from '$lib/schedule';
	import Groups from '$lib/Groups.svelte';
	import Download from '$lib/Download.svelte';
	import Piece from '$lib/Piece.svelte';
	const results = $derived(
		[
			...$calendar.past,
			...archive.filter(
				(event) => !$calendar.past.some((t) => t.start === event.start && t.title === event.title)
			)
		].sort((a, b) => b.end.localeCompare(a.end))
	);
</script>

{#snippet events(list: Tournament[])}
	{#each list as event, i (`${event.start}-${i}`)}
		<article>
			<p>{dateRange(event)}</p>
			<h3>{event.title}</h3>
			{#if event.links.length}<Groups {event} />{:else}<a
					class="link"
					href={'mailto:' + club.email}
				>
					Zapytaj o szczegóły
				</a>{/if}
		</article>
	{/each}
{/snippet}

<div class="intro board-cover">
	<div class="wrap">
		<Piece name="wieza" />
		<div class="chapter-copy">
			<h1>Turnieje</h1>
			<p>Wybierz grupę, żeby zobaczyć zgłoszenia, kojarzenia par i wyniki rund.</p>
		</div>
	</div>
</div>
<div class="wrap band">
	{#if $calendar.upcoming.length}
		<section class="split mb-16">
			<div>
				<h2>W kalendarzu</h2>
				<Download events={$calendar.upcoming} name="turnieje" />
			</div>
			<div>{@render events($calendar.upcoming)}</div>
		</section>
	{:else}
		<p class="mb-12">
			Terminy kolejnych zawodów i relacje z turniejów znajdziesz <a
				rel="external"
				href={club.facebook}
			>
				na klubowym Facebooku
			</a>.
		</p>
	{/if}
	<section class="split">
		<h2>Wyniki turniejów</h2>
		<div>{@render events(results)}</div>
	</section>
</div>

<style>
	article {
		border-top: 1px solid #640c2940;
		padding-block: 1.75rem;
	}
	article p {
		margin-bottom: 0.6rem;
		font-weight: 620;
	}
</style>
