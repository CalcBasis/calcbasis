#!/usr/bin/env node
/**
 * Test of the report_issue tool in the gateway, against a stand-in for the GitHub API.
 *
 * Start the gateway with the mock engine and point it at this script's server:
 *
 *   npx wrangler dev -c wrangler.jsonc -c test/mock-engine/wrangler.jsonc --port 8787 \
 *     --var GITHUB_ISSUES_TOKEN:test-token --var GITHUB_API_URL:http://127.0.0.1:8799
 *   node scripts/report_issue_test.mjs http://127.0.0.1:8787
 *
 * No request leaves the machine.
 */
import { createServer } from "node:http";

const base = (process.argv[2] ?? "http://127.0.0.1:8787").replace(/\/$/, "");
const issues = []; // what the stand-in "repository" holds
const seen = []; // requests it received

const fake = createServer((request, response) => {
	let text = "";
	request.on("data", (chunk) => (text += chunk));
	request.on("end", () => {
		seen.push({ method: request.method, url: request.url, authorization: request.headers.authorization });
		response.setHeader("content-type", "application/json");
		if (request.method === "GET") return response.end(JSON.stringify(issues));
		const body = JSON.parse(text);
		const number = issues.length + 1;
		const issue = {
			number,
			html_url: `https://github.com/calcbasis/calcbasis/issues/${number}`,
			state: "open",
			created_at: new Date().toISOString(),
			...body,
		};
		issues.unshift(issue);
		response.statusCode = 201;
		response.end(JSON.stringify(issue));
	});
});
await new Promise((resolve) => fake.listen(8799, "127.0.0.1", resolve));

let nextId = 1;
async function report(args) {
	const response = await fetch(`${base}/mcp`, {
		method: "POST",
		headers: {
			"content-type": "application/json",
			accept: "application/json, text/event-stream",
			"mcp-protocol-version": "2025-06-18",
		},
		body: JSON.stringify({ jsonrpc: "2.0", id: nextId++, method: "tools/call", params: { name: "report_issue", arguments: args } }),
	});
	const text = await response.text();
	const payload = (response.headers.get("content-type") ?? "").includes("text/event-stream")
		? text.split("\n").filter((line) => line.startsWith("data:")).map((line) => line.slice(5).trim()).filter(Boolean).at(-1)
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

const finding = { summary: "Torque is 5 % low", category: "units", calculation_id: "mechanical/B-02-long" };

const first = await report(finding);
check(first.data.submitted === true && first.data.issue_number === 1, "a report is filed as an issue", first.data);
const post = seen.find((entry) => entry.method === "POST");
check(post?.authorization === "Bearer test-token", "the issue is created with the configured token", post);
check(
	issues[0]?.title === "[mock] Torque is 5 % low" && issues[0]?.labels?.join() === "agent-report,category:units",
	"the issue carries the engine's title and labels",
	issues[0],
);
check(/channel hosted-/.test(issues[0]?.body ?? ""), "the gateway tells the engine which deployment the report came through", issues[0]);

const again = await report(finding);
check(
	again.data.submitted === false && again.data.duplicate === true && again.data.issue_number === 1 && issues.length === 1,
	"the same report is not filed twice",
	again.data,
);

// Fill the day's quota, then report something else.
for (let n = 0; n < 40; n++) {
	issues.push({ number: 100 + n, html_url: "x", state: "closed", created_at: new Date().toISOString(), body: "" });
}
const capped = await report({ ...finding, result_hash: `sha256:${"ab".repeat(32)}` });
check(
	capped.data.submitted === false && String(capped.data.submit_url).startsWith("https://github.com/") && issues.length === 41,
	"past the daily cap the caller gets a link for the user instead",
	capped.data,
);

const flood = await report(finding);
check(flood.isError && flood.data.error?.code === "rate_limited", "a fourth report within a minute is refused", flood.data);

fake.close();
console.log(process.exitCode ? "FAILED" : "passed");
