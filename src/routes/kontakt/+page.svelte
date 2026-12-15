<script lang="ts">
	import { club } from '$lib/club';
	import Icon from '$lib/Icon.svelte';
	import Frontispiece from '$lib/Frontispiece.svelte';
	import { resolve } from '$app/paths';
</script>

<div class="intro">
	<div class="wrap">
		<h1>Kontakt</h1>
		<Frontispiece chapter="contact" />
		<p>
			Pierwszy trening? Powiedz nam, kto chce grać i czy zna już zasady. Dobierzemy grupę i
			potwierdzimy godzinę spotkania.
		</p>
	</div>
</div>
<div class="wrap split band">
	<section>
		<h2>Porozmawiajmy</h2>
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
