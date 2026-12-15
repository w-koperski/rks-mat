<script lang="ts">
	import { provider, type Tournament } from './schedule';
	import Icon from './Icon.svelte';
	let { event }: { event: Tournament } = $props();
</script>

<ul class="mt-3 flex flex-wrap gap-x-6 gap-y-2">
	{#each event.links as link, i (`${link.url}-${i}`)}
		<li>
			<a class="link" rel="external" href={link.url}>
				<span>
					<span class="sr-only">{event.title}: </span>{link.label}
					{#if !link.label.startsWith(provider(link.url) ?? '')}<small>
							{provider(link.url)}
						</small>{/if}
				</span><Icon name="external" size={17} />
			</a>
		</li>
	{/each}
</ul>

<style>
	small {
		display: block;
		font-weight: 510;
	}
</style>
