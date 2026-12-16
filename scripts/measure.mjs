#!/usr/bin/env node
/**
 * Latency measurement for a CalcBasis endpoint (Python Workers spike, docs/spike/python-workers.md).
 *
 *   node scripts/measure.mjs https://mcp.calcbasis.com [requests]
 *
 * Measures the first request (a cold start, if the Workers were idle), then sequential requests, then
 * bursts of simultaneous requests. It runs about 60 calculations, which fits the daily allowance of
 * one address on production (100) once, not twice.
 *
 * Prints a Markdown table. Wall-clock times are measured from the client, so they include the
 * network. CPU time per invocation has to be read from Cloudflare (Workers Logs / observability).
 */
const base = (process.argv[2] ?? "http://127.0.0.1:8787").replace(/\/$/, "");
// Set by the deployment workflow, so that its own checks do not use up a daily allowance (limits.ts).
const selfTest = process.env.CALCBASIS_SELFTEST_KEY ? { "x-calcbasis-selftest": process.env.CALCBASIS_SELFTEST_KEY } : {};
const count = Number(process.argv[3] ?? 20);
// Concurrent part: ROUNDS bursts of PARALLEL simultaneous requests.
const PARALLEL = 10;
const ROUNDS = 4;

const body = JSON.stringify({
	jsonrpc: "2.0",
	id: 1,
	method: "tools/call",
	params: {
		name: "run_calculation",
		arguments: {
			calculation_id: "mechanical/B-02-long",
			inputs: {
				nominal_diameter: { value: 12, unit: "mm" },
				thread_friction: 0.12,
				bearing_friction: 0.12,
				bearing_outer_diameter: { value: 18, unit: "mm" },
				hole_diameter: { value: 13.5, unit: "mm" },
				torque: { value: 80, unit: "N*m" },
			},
		},
	},
});

async function timed(fn) {
	const started = performance.now();
	const response = await fn();
	await response.text();
	return { ms: performance.now() - started, status: response.status };
}

const quantile = (sorted, q) => sorted[Math.min(sorted.length - 1, Math.floor(q * sorted.length))];

const call = () =>
	timed(() =>
		fetch(`${base}/mcp`, {
			method: "POST",
			headers: {
				"content-type": "application/json",
				accept: "application/json, text/event-stream",
				"mcp-protocol-version": "2025-06-18",
				...selfTest,
			},
			body,
		}),
	);

const first = await timed(() => fetch(`${base}/healthz`));
const runs = [];
let failures = 0;
for (let i = 0; i < count; i++) {
	const result = await call();
	if (result.status !== 200) failures++;
	runs.push(result.ms);
}
runs.sort((a, b) => a - b);

const parallel = [];
for (let round = 0; round < ROUNDS; round++) {
	for (const result of await Promise.all(Array.from({ length: PARALLEL }, call))) {
		if (result.status !== 200) failures++;
		parallel.push(result.ms);
	}
}
parallel.sort((a, b) => a - b);

console.log(`### Latency against ${base}\n`);
console.log("| Measurement | Value |");
console.log("| --- | --- |");
console.log(`| First request (/healthz, includes any cold start) | ${first.ms.toFixed(0)} ms (HTTP ${first.status}) |`);
console.log(`| run_calculation over MCP, ${count} sequential requests, p50 | ${quantile(runs, 0.5).toFixed(1)} ms |`);
console.log(`| run_calculation over MCP, p95 | ${quantile(runs, 0.95).toFixed(1)} ms |`);
console.log(`| run_calculation over MCP, max | ${runs.at(-1).toFixed(1)} ms |`);
console.log(`| ${PARALLEL} simultaneous requests, ${ROUNDS} bursts, p50 | ${quantile(parallel, 0.5).toFixed(1)} ms |`);
console.log(`| ${PARALLEL} simultaneous requests, p95 | ${quantile(parallel, 0.95).toFixed(1)} ms |`);
console.log(`| ${PARALLEL} simultaneous requests, max | ${parallel.at(-1).toFixed(1)} ms |`);
console.log(`| Failed requests | ${failures} |`);
if (failures) process.exitCode = 1;
