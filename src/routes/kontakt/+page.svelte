<script lang="ts">
	import { club } from '$lib/club';
	import Icon from '$lib/Icon.svelte';
	import Piece from '$lib/Piece.svelte';
	import { resolve } from '$app/paths';
</script>

<div class="intro board-cover">
	<div class="wrap">
		<Piece name="goniec" />
		<div class="chapter-copy">
			<h1>Kontakt</h1>
			<p>
				Pierwszy trening? Powiedz nam, kto chce grać i czy zna już zasady. Dobierzemy grupę i
				potwierdzimy godzinę spotkania.
			</p>
		</div>
	</div>
</div>
<div class="wrap split band">
	<section>
		<h2 class="whitespace-nowrap">Porozmawiajmy</h2>
		<div class="mt-6 flex flex-col items-start gap-2">
			<a class="link" data-testid="club-phone" rel="external" href={club.tel}>
				<Icon name="phone" />{club.phone}
			</a>
			<a
				class="link"
				data-testid="club-email"
				href={'mailto:' + club.email + '?subject=Pierwszy%20trening'}
			>
				<Icon name="mail" />{club.email}
			</a>
		</div>
	</section>
	<section>
		<h2>Sala treningowa</h2>
		<p class="mt-6"><strong>{club.venue} w Bykowinie</strong><br />{club.address}</p>
		<div class="flex flex-wrap gap-x-8 mt-3">
			<a class="link" rel="external" href={club.map}>Jak dojechać <Icon name="external" /></a><a
				class="link"
				href={resolve('/treningi')}
			>
				Plan treningów
			</a>
		</div>
	</section>
</div>

<style>
	section {
		container-type: inline-size;
	}
	h2 {
		font-size: min(14cqi, clamp(2.4rem, 4.7vw, 5rem));
	}
	@media (min-width: 761px) {
		.split {
			grid-template-columns: repeat(2, minmax(0, 1fr));
		}
	}
</style>
