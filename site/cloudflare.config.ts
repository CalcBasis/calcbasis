import { defineConfig } from 'cf/config';

// Static site: no Worker code, only the files Astro writes to dist/.
// Served at calcbasis.com. www.calcbasis.com redirects here through a
// Cloudflare redirect rule on the zone, not through this Worker.
export default defineConfig({
	worker: {
		name: 'calcbasis-site',
		compatibilityDate: '2026-12-08',
		assets: {
			htmlHandling: 'force-trailing-slash',
			notFoundHandling: '404-page',
		},
		domains: ['calcbasis.com'],
		workersDev: false,
	},
});
