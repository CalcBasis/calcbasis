import { defineConfig } from 'cf/config';

// Static site: no Worker code, only the files Astro writes to dist/.
export default defineConfig({
	worker: {
		name: 'calcbasis-site',
		compatibilityDate: '2026-12-08',
		assets: {
			htmlHandling: 'force-trailing-slash',
			notFoundHandling: '404-page',
		},
		domains: ['calcbasis.com'],
	},
});
