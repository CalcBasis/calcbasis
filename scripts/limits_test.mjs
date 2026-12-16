#!/usr/bin/env node
/**
 * Test of the public-beta limits (workers/gateway/src/limits.ts) against a local gateway with a mock engine.
 *
 * Start the gateway with small limits, then run this:
 *
 *   npx wrangler dev -c wrangler.jsonc -c test/mock-engine/wrangler.jsonc --port 8789 \
 *     --var DAILY_RUNS_PER_ADDRESS:3 --var DAILY_CALLS_PER_ADDRESS:6 --var DAILY_CALLS_TOTAL:12 \
 *     --var SELFTEST_KEY:0123456789abcdef0123456789abcdef --var TESTER_KEY:abcdef0123456789abcdef0123456789 --persist-to "$(mktemp -d)"
 *   node scripts/limits_test.mjs http://127.0.0.1:8789
 *
 * Each run needs fresh local state (--persist-to): the counters are for the whole day.
 */
const base = (process.argv[2] ?? "http://127.0.0.1:8789").replace(/\/$/, "");
let nextId = 1;

async function tool(name, args, address, extraHeaders = {}) {
	const response = await fetch(`${base}/mcp`, {
		method: "POST",
		headers: {
			"content-type": "application/json",
			accept: "application/json, text/event-stream",
			"mcp-protocol-version": "2025-06-18",
			"cf-connecting-ip": address,
			...extraHeaders,
		},
		body: JSON.stringify({ jsonrpc: "2.0", id: nextId++, method: "tools/call", params: { name, arguments: args } }),
	});
	const text = await response.text();
	const payload = (response.headers.get("content-type") ?? "").includes("text/event-stream")
		? text
				.split("\n")
				.filter((line) => line.startsWith("data:"))
				.map((line) => line.slice(5).trim())
				.filter(Boolean)
				.at(-1)
		: text;
	const result = JSON.parse(payload).result;
	return { isError: Boolean(result.isError), data: JSON.parse(result.content[0].text) };
}

function check(condition, label, detail) {
	if (!condition) {
		console.error(`FAIL  ${label}`, detail === undefined ? "" : JSON.stringify(detail).slice(0, 600));
		process.exitCode = 1;
	} else {
		console.log(`ok    ${label}`);
	}
}

const run = (address) => tool("run_calculation", { calculation_id: "mechanical/B-01", inputs: {} }, address);
const search = (address) => tool("search_calculations", { query: "x" }, address);
const limited = (r) => r.isError && r.data.error?.code === "rate_limited";

const A = "198.51.100.7";
const B = "2001:db8:1:2:aaaa::1";
const B2 = "2001:db8:1:2:bbbb::2"; // same /64 as B
const C = "203.0.113.9";

const info = await (await fetch(`${base}/`)).json();
check(info.limits?.calculations_per_address_per_day === 3, "GET / states the limits", info);

for (let i = 1; i <= 3; i++) check(!(await run(A)).isError, `address A, calculation ${i} of 3 is allowed`);
const fourth = await run(A);
check(limited(fourth) && /3 calculations a day/.test(fourth.data.error.message), "address A, the 4th calculation is refused", fourth.data);
check(
	typeof fourth.data.error.resets_at === "string" && fourth.data.error.retry_after_seconds > 0 && Boolean(fourth.data.error.hint),
	"the refusal says when the allowance resets and what to tell the user",
	fourth.data,
);
check(!("mock" in fourth.data), "a refused call does not reach the engine", fourth.data);

// A has made 3 counted calls (the refused one is not counted); the allowance for all tools is 6.
for (let i = 4; i <= 6; i++) check(!(await search(A)).isError, `address A, tool call ${i} of 6 (a search) is allowed`);
const seventh = await search(A);
check(limited(seventh) && /6 tool calls a day/.test(seventh.data.error.message), "address A, the 7th tool call is refused", seventh.data);

// The deployment's own checks send a secret and skip the allowance per address (not the total).
const KEY = "0123456789abcdef0123456789abcdef";
check(limited(await tool("run_calculation", { calculation_id: "mechanical/B-01", inputs: {} }, A, { "x-calcbasis-selftest": "f".repeat(32) })), "a wrong self-test key changes nothing");
check(!(await tool("run_calculation", { calculation_id: "mechanical/B-01", inputs: {} }, A, { "x-calcbasis-selftest": KEY })).isError, "with the self-test key, address A is let through although its allowance is used");
// The owner's test key does the same, by its own header or as a bearer token, until its expiry date.
const TESTER = "abcdef0123456789abcdef0123456789";
check(!(await tool("run_calculation", { calculation_id: "mechanical/B-01", inputs: {} }, A, { "x-calcbasis-tester": TESTER })).isError, "with the tester key, address A is let through although its allowance is used");
check(!(await tool("run_calculation", { calculation_id: "mechanical/B-01", inputs: {} }, A, { authorization: `Bearer ${TESTER}` })).isError, "the tester key also works as a bearer token");
check(limited(await tool("run_calculation", { calculation_id: "mechanical/B-01", inputs: {} }, A, { "x-calcbasis-tester": "0".repeat(32) })), "a wrong tester key changes nothing");


check(!(await run(B)).isError, "another address (IPv6) has its own allowance");
check(!(await run(B2)).isError, "a second address in the same /64 is allowed (2 of 3)...");
check(!(await run(B2)).isError, "...and shares the allowance (3 of 3)");
check(limited(await run(B)), "the /64 is refused once its 3 calculations are used");

// 6 (A) + 1 (self-test) + 2 (tester) + 3 (B) = 12 counted calls: the ceiling over all callers is reached. The total is counted
// after each answer is sent, so give the last count a moment to arrive.
await new Promise((resolve) => setTimeout(resolve, 500));
const total = await search(C);
check(limited(total) && /capacity for today/.test(total.data.error.message), "a new address is refused once the total for the day is reached", total.data);

// Every request to /mcp counts against 300 a minute per address, before anything is parsed.
// The local limiter counts in fixed windows that start on each full minute of the clock. A flood that
// straddles a full minute is split over two windows and may never pass 300 in either, so start it in
// the first half of a minute.
const intoMinute = Date.now() % 60_000;
if (intoMinute > 30_000) await new Promise((resolve) => setTimeout(resolve, 60_000 - intoMinute + 500));
const flood = await Promise.all(
	Array.from({ length: 330 }, () =>
		fetch(`${base}/mcp`, { method: "POST", headers: { "content-type": "application/json", "cf-connecting-ip": "192.0.2.77" }, body: "{}" }).then(
			async (response) => {
				await response.text();
				return response;
			},
		),
	),
);
const refusedFlood = flood.filter((response) => response.status === 429);
check(refusedFlood.length >= 20 && refusedFlood.length <= 40, "past 300 requests a minute an address gets HTTP 429", refusedFlood.length);
check(refusedFlood[0]?.headers.get("retry-after") === "60", "the 429 says when to retry");
const other = await fetch(`${base}/mcp`, {
	method: "POST",
	headers: { "content-type": "application/json", "cf-connecting-ip": "192.0.2.78" },
	body: "{}",
});
check(other.status !== 429, "other addresses are not affected", other.status);

console.log(process.exitCode ? "FAILED" : "passed");
