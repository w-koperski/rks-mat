<script lang="ts">
	// Each chapter uses a different drawing from the same set of line engravings.
	let { chapter }: { chapter: 'club' | 'contact' } = $props();
</script>

<svg
	class="engraving"
	viewBox="0 0 360 250"
	fill="none"
	stroke="currentColor"
	stroke-linecap="round"
	stroke-linejoin="round"
	stroke-width="2.4"
	aria-hidden="true"
>
	<g class="floor" stroke-width="1.3">
		<path d="M4 216H355M72 225H289M145 235H213" />
	</g>
	{#if chapter === 'club'}
		<g class="trace">
			{#each [82, 180, 278] as x (x)}
				<g transform={`translate(${x} 208)`}>
					<path d="M-42 0V-13H42V0ZM-36 -13V-23H36V-13M-32 -23Q-10 -40 -12 -83H12Q10 -40 32 -23Z" />
					<rect x="-25" y="-94" width="50" height="11" rx="5.5" /><path
						d="M-13 -94A29 29 0 1 1 13 -94M-17 -122Q-15 -134 -5 -137"
					/>
				</g>
			{/each}
		</g>
	{:else}
		<g class="trace" transform="translate(0 -8)">
			<path
				d="M68 92L102 69.2321M127.7333 52L180 17L232.2667 52M258 69.2321L292 92V216H68V92M68 92L154 152M292 92L206 152M68 216L167 143Q180 134 193 143L292 216"
			/>
			<path d="M102 115V52H258V115M129 81H231M129 98H231M129 115H192" />
			<path d="M34 128H54M18 146H54M37 164H54M306 128H326M306 146H342M306 164H323" />
		</g>
	{/if}
</svg>

<style>
	.engraving {
		position: absolute;
		width: 31%;
		height: 100%;
		right: 3%;
		top: 0;
		pointer-events: none;
		color: #ffebc8;
	}
	.floor {
		opacity: 0.63;
		transform-origin: 50% 86%;
		animation: rule 0.95s var(--settle) backwards;
	}
	.trace {
		stroke-dasharray: 1100;
		animation: draw 1.65s var(--settle) backwards;
	}
	@keyframes draw {
		from {
			stroke-dashoffset: 1100;
			opacity: 0.1;
		}
		40% {
			opacity: 1;
		}
		to {
			stroke-dashoffset: 0;
		}
	}
	@media (max-width: 760px) {
		.engraving {
			width: 24%;
			height: auto;
			right: 0;
			top: 0.2rem;
		}
	}
	@media (max-width: 360px) {
		.engraving {
			width: 21%;
		}
	}
</style>
