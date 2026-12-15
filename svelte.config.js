import adapter from '@sveltejs/adapter-static';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';

/** @type {import('@sveltejs/kit').Config} */
export default {
	preprocess: vitePreprocess(),
	kit: {
		adapter: adapter({ precompress: !process.env.VITE_PAGES }),
		inlineStyleThreshold: 20000,
		paths: { relative: false, base: process.env.BASE_PATH || '' }
	}
};
