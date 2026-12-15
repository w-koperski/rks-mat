declare const __RETICLE_TOKEN__: string;
declare const __RETICLE_ROOT__: string;
declare const __RETICLE_SDK_VERSION__: string;

if (import.meta.env.DEV) {
	void import('@reticlehq/browser').then(({ reticle }) => {
		reticle.connect({
			projectId: 'rks-mat-a255f922',
			token: __RETICLE_TOKEN__,
			root: __RETICLE_ROOT__,
			sdkVersion: __RETICLE_SDK_VERSION__
		});
		void import('./reticle-dev');
	});
}
