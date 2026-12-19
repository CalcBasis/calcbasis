#!/usr/bin/env node
/**
 * Test of the report_issue tool in the gateway, against a stand-in for the GitHub API.
 *
 *   node scripts/report_issue_test.mjs --prepare      # writes workers/gateway/.dev.vars with a throwaway App key
 *   (cd workers/gateway && npx wrangler dev -c wrangler.jsonc -c test/mock-engine/wrangler.jsonc --port 8788)
 *   node scripts/report_issue_test.mjs http://127.0.0.1:8788
 *
 * The gateway authenticates as a GitHub App: this script checks the signed JWT, hands out
 * installation tokens and plays the public repository and the private contact repository.
 * No request leaves the machine.
 */
import { createPublicKey, createVerify, generateKeyPairSync } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const APP_ID = "424242";
const publicKeyFile = join(tmpdir(), "calcbasis-report-test-public.pem");

if (process.argv.includes("--prepare")) {
	// Same key form as GitHub's download: PKCS#1 PEM.
	const { privateKey, publicKey } = generateKeyPairSync("rsa", {
		modulusLength: 2048,
		privateKeyEncoding: { type: "pkcs1", format: "pem" },
		publicKeyEncoding: { type: "spki", format: "pem" },
	});
	const devVars = join(dirname(fileURLToPath(import.meta.url)), "../workers/gateway/.dev.vars");
	writeFileSync(
		devVars,
		`GITHUB_APP_ID="${APP_ID}"\nGITHUB_APP_PRIVATE_KEY="${privateKey.trim().replace(/\n/g, "\\n")}"\n` +
			`GITHUB_API_URL="http://127.0.0.1:8799"\n`,
	);
	writeFileSync(publicKeyFile, publicKey);
	console.log(`wrote ${devVars}`);
	process.exit(0);
}

const base = (process.argv[2] ?? "http://127.0.0.1:8788").replace(/\/$/, "");
const publicKey = createPublicKey(readFileSync(publicKeyFile, "utf8"));
const issues = []; // the public repository
const contacts = []; // the private contact repository
const seen = []; // requests received
const tokenRequests = [];

/** True when the bearer token is a JWT signed by the App's key, issued by the App and not expired. */
function validJwt(authorization) {
	const [header, payload, signature] = String(authorization ?? "").replace(/^Bearer /, "").split(".");
	if (!signature) return false;
	const verified = createVerify("RSA-SHA256").update(`${header}.${payload}`).verify(publicKey, signature, "base64url");
	const claims = JSON.parse(Buffer.from(payload, "base64url").toString());
	const now = Date.now() / 1000;
	return verified && claims.iss === APP_ID && claims.exp > now && claims.exp - claims.iat <= 600;
}

const fake = createServer((request, response) => {
	let text = "";
	request.on("data", (chunk) => (text += chunk));
	request.on("end", () => {
		const { method, url } = request;
		const authorization = request.headers.authorization;
		seen.push({ method, url, authorization });
		response.setHeader("content-type", "application/json");
		const send = (status, value) => {
			response.statusCode = status;
			response.end(JSON.stringify(value));
		};
		const path = url.split("?")[0];
		if (path.endsWith("/installation")) return validJwt(authorization) ? send(200, { id: 7 }) : send(401, {});
		if (path === "/app/installations/7/access_tokens") {
			if (!validJwt(authorization)) return send(401, {});
			const body = JSON.parse(text);
			tokenRequests.push(body);
			return send(201, { token: `inst-${body.repositories[0]}`, expires_at: new Date(Date.now() + 3600e3).toISOString() });
		}
		if (path === "/repos/calcbasis/calcbasis/issues") {
			if (authorization !== "Bearer inst-calcbasis") return send(401, {});
			if (method === "GET") return send(200, issues);
			const number = issues.length + 1;
			const issue = {
				number,
				html_url: `https://github.com/calcbasis/calcbasis/issues/${number}`,
				state: "open",
				created_at: new Date().toISOString(),
				...JSON.parse(text),
			};
			issues.unshift(issue);
			return send(201, issue);
		}
		if (path === "/repos/CalcBasis/report-contacts/issues" && method === "POST") {
			if (authorization !== "Bearer inst-report-contacts") return send(401, {});
			contacts.push(JSON.parse(text));
			return send(201, { number: contacts.length });
		}
		send(404, {});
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

// The local rate limiter counts in windows aligned to the wall clock (miniflare buckets by
// Math.floor(now / period)). The four reports below must land in one window for the
// "fourth report" check to mean anything, so start well clear of a minute boundary.
const intoMinute = Date.now() % 60_000;
if (intoMinute > 40_000) {
	const wait = 60_000 - intoMinute + 1_000;
	console.log(`waiting ${Math.ceil(wait / 1000)} s for a fresh rate-limit window`);
	await new Promise((resolve) => setTimeout(resolve, wait));
}

const first = await report({ ...finding, contact: "pat@example.invalid" });
check(first.data.submitted === true && first.data.issue_number === 1, "a report is filed as an issue", first.data);
check(
	tokenRequests.length === 2 && tokenRequests.every((body) => body.permissions?.issues === "write"),
	"the gateway signs in as the GitHub App with a token for issues only, one per repository",
	tokenRequests,
);
check(
	first.data.contact_saved === true &&
		contacts.length === 1 &&
		contacts[0].body.includes("pat@example.invalid") &&
		contacts[0].body.includes("/issues/1"),
	"the contact is kept in the private repository with a link to the report",
	{ result: first.data, contacts },
);
check(
	!JSON.stringify(issues).includes("pat@example.invalid") && !JSON.stringify(first.data).includes("pat@example.invalid"),
	"the contact is not in the public issue or in the answer",
	issues,
);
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
check(
	!("contact_saved" in again.data) && contacts.length === 1 && tokenRequests.length === 2,
	"a report without a contact stores none, and the App tokens are reused",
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
