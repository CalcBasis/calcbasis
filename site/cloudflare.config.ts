import { defineConfig } from 'cf/config';

// Static site: no Worker code, only the files Astro writes to dist/.
//
// Not launched yet: this deploys to the workers.dev preview address only.
// To launch on calcbasis.com, add `domains: ['calcbasis.com']` below and set
// LAUNCHED to true in src/site.config.ts.
export default defineConfig({
	worker: {
		name: 'calcbasis-site',
		compatibilityDate: '2026-12-08',
		assets: {
			htmlHandling: 'force-trailing-slash',
			notFoundHandling: '404-page',
		},
		workersDev: true,
	},
});
