<script lang="ts">
	import '../app.css';
	import { page } from '$app/state';
	import { base, resolve } from '$app/paths';
	import { club, pages, origin } from '$lib/club';
	import Icon from '$lib/Icon.svelte';
	let { children } = $props();
	const path = $derived(page.url.pathname.slice(base.length).replace(/\/$/, '') || '/');
	const current = $derived(pages.find((p) => p.path === path));
	const title = $derived(`${current?.name ?? 'Nie znaleziono strony'} | RKS „Mat” Ruda Śląska`);
</script>

<svelte:head>
	<title>{title}</title>
	{#if current}
		<meta name="description" content={current.description} />
		<link rel="canonical" href={origin + current.path} />
		<meta property="og:url" content={origin + current.path} />
		<meta property="og:description" content={current.description} />
		<meta property="og:title" content={title} />
		<meta property="og:image" content="https://rksmat.pl/logo.jpg" />
		<meta property="og:type" content="website" />
		<meta property="og:locale" content="pl_PL" />
	{:else}<meta name="robots" content="noindex" />{/if}
</svelte:head>

<a href="#tresc" class="skip">Przejdź do treści</a>
<header id="poczatek" tabindex="-1">
	<div class="wrap mast">
		<a href={resolve('/')} class="brand">
			<img src="{base}/logo-medium.webp" alt="" width="64" height="64" /><span>
				RKS „Mat”<small>Ruda Śląska</small>
			</span>
		</a>
		<nav aria-label="Główna">
			{#each pages.slice(1) as p (p.path)}
				<a href={resolve(p.path)} aria-current={current === p ? 'page' : undefined}>{p.name}</a>
			{/each}
		</nav>
		<a rel="external" href={club.facebook} class="social">
			Facebook <Icon name="external" size={17} />
		</a>
	</div>
</header>
<main id="tresc" tabindex="-1">{@render children()}</main>
<footer>
	<div class="wrap">
		<div class="footlinks">
			<div><strong>RKS „Mat” Ruda Śląska</strong><br />{club.venue}<br />{club.address}</div>
			<div>
				<a rel="external" href={club.tel}>{club.phone}</a><br /><a href={'mailto:' + club.email}>
					{club.email}
				</a>
			</div>
			<a rel="external" href={club.facebook} class="inline-flex items-center gap-2">
				Relacje na Facebooku <Icon name="external" size={17} />
			</a>
		</div>
		<div class="credit">
			<span>Made by <a href="https://koperski.is-a.dev/">Wojciech Koperski</a></span><a
				class="up"
				href="#poczatek"
			>
				Na górę <Icon name="arrow" size={18} />
			</a>
		</div>
	</div>
</footer>

<style>
	.skip {
		position: absolute;
		left: 1rem;
		top: -8rem;
		z-index: 5;
		padding: 1rem;
		background: white;
	}
	.skip:focus {
		top: 1rem;
	}
	header {
		background: #fffef9;
	}
	header a {
		text-decoration: none;
	}
	.mast,
	.brand,
	nav,
	.social,
	.footlinks {
		display: flex;
		align-items: center;
	}
	.mast {
		justify-content: space-between;
		gap: 2rem;
		min-height: 5.4rem;
		padding-block: 0.65rem;
	}
	.brand {
		gap: 0.8rem;
		font-size: 1.55rem;
		font-weight: 830;
		letter-spacing: -0.055em;
		line-height: 1.05;
	}
	.brand img {
		mix-blend-mode: multiply;
		transition: transform 0.5s var(--settle);
	}
	.brand:is(:hover, :focus-visible) img {
		transform: rotate(-6deg) scale(1.05);
	}
	.brand small {
		display: block;
		font-size: 0.95rem;
		letter-spacing: 0.01em;
		margin-top: 0.25rem;
		font-weight: 560;
	}
	nav {
		gap: clamp(1.9rem, 3.8vw, 4.25rem);
		font-weight: 620;
	}
	nav a,
	.social {
		display: flex;
		align-items: center;
		min-height: 44px;
	}
	nav a {
		position: relative;
		transition: color 0.25s;
	}
	nav a::after {
		content: '';
		position: absolute;
		inset: auto 0 0.3em;
		height: 2px;
		background: var(--color-crimson);
		transform: scaleX(0);
		transform-origin: right;
		transition: transform 0.34s var(--settle);
	}
	nav a:is(:hover, :focus-visible, [aria-current])::after {
		transform-origin: left;
		transform: scaleX(1);
	}
	nav a:is(:hover, [aria-current]),
	.social:hover {
		color: var(--color-crimson);
	}
	.social {
		gap: 0.5rem;
		font-weight: 650;
		font-size: 1rem;
		color: var(--color-glaze);
	}
	footer {
		background: var(--color-glaze);
		color: var(--color-ivory);
		padding: 3.75rem 0 1.5rem;
	}
	.footlinks {
		align-items: baseline;
		justify-content: space-between;
		flex-wrap: wrap;
		gap: 1.5rem;
		line-height: 1.85;
	}
	.credit {
		display: flex;
		justify-content: space-between;
		align-items: center;
		gap: 1rem;
		flex-wrap: wrap;
		position: relative;
		padding-top: 1.25rem;
		margin-top: 2.5rem;
		font-size: 0.95rem;
	}
	.up {
		display: inline-flex;
		align-items: center;
		gap: 0.45rem;
		min-height: 44px;
	}
	.up :global(svg) {
		rotate: -90deg;
		transition: translate 0.3s var(--settle);
	}
	.up:is(:hover, :focus-visible) :global(svg) {
		translate: 0 -0.2rem;
	}
	.credit::before {
		content: '';
		position: absolute;
		inset: 0 0 auto;
		height: 1px;
		background: #fff9ed55;
		transform-origin: left;
	}
	@supports (animation-timeline: view()) {
		.credit::before {
			animation: rule linear both;
			animation-timeline: view();
			animation-range: entry 0% cover 7%;
		}
	}
	@media (max-width: 760px) {
		.mast {
			flex-wrap: wrap;
			gap: 0.2rem;
			padding-block: 0.6rem 0.25rem;
		}
		.brand {
			font-size: 1.22rem;
			gap: 0.45rem;
		}
		.brand img {
			width: 46px;
		}
		.brand small,
		.social {
			font-size: 0.84rem;
		}
		nav {
			order: 1;
			width: 100%;
			justify-content: space-between;
			gap: 0.25rem;
			font-size: clamp(0.88rem, 3.9vw, 1rem);
		}
		.footlinks {
			flex-direction: column;
		}
	}
</style>
