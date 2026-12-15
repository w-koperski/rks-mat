import { sveltekit } from '@sveltejs/kit/vite';
import tailwindcss from '@tailwindcss/vite';
import { defineConfig } from 'vitest/config';

import { reticle } from '@reticlehq/vite-plugin';
export default defineConfig({
	plugins: [reticle({ inject: false }), tailwindcss(), sveltekit()],
	test: { include: ['src/**/*.test.ts'] }
});
