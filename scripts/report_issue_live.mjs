#!/usr/bin/env node
/**
 * Files ONE real, clearly marked test report through a deployed gateway, to check that the
 * gateway can create issues with its GitHub credentials. Run by the Deploy workflow when
 * "file_test_report" is ticked. Close the resulting issue afterwards.
 *
 *   node scripts/report_issue_live.mjs https://mcp.calcbasis.com
 */
const base = (process.argv[2] ?? "").replace(/\/$/, "");
// Set by the deployment workflow, so that its own checks do not use up a daily allowance (limits.ts).
const selfTest = process.env.CALCBASIS_SELFTEST_KEY ? { "x-calcbasis-selftest": process.env.CALCBASIS_SELFTEST_KEY } : {};
if (!base) throw new Error("usage: report_issue_live.mjs <gateway url>");

const response = await fetch(`${base}/mcp`, {
	method: "POST",
	headers: {
		"content-type": "application/json",
		accept: "application/json, text/event-stream",
		"mcp-protocol-version": "2025-06-18",
		...selfTest,
	},
	body: JSON.stringify({
		jsonrpc: "2.0",
		id: 1,
		method: "tools/call",
		params: {
			name: "report_issue",
			arguments: {
				summary: `Deployment check ${new Date().toISOString().slice(0, 16)}Z: test report, please close`,
				category: "other",
				details: "Filed by the Deploy workflow to check that report_issue can create issues. Not a real problem.",
				client: "calcbasis deploy workflow",
				contact: "deploy-check@example.invalid",
			},
		},
	}),
});
const text = await response.text();
const payload = (response.headers.get("content-type") ?? "").includes("text/event-stream")
	? text.split("\n").filter((line) => line.startsWith("data:")).map((line) => line.slice(5).trim()).filter(Boolean).at(-1)
	: text;
const data = JSON.parse(JSON.parse(payload).result.content[0].text);
console.log(JSON.stringify({ ...data, issue_body: undefined }, null, 2));
if (data.submitted !== true) {
	console.error("FAIL  the gateway did not file the issue itself");
	process.exit(1);
}
if (data.contact_saved !== true) {
	console.error("FAIL  the issue was filed, but the contact was not kept in the private repository");
	process.exit(1);
}
console.log(`ok    filed ${data.issue_url} and kept the contact privately`);
