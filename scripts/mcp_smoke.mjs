#!/usr/bin/env node
/**
 * End-to-end smoke test of a CalcBasis MCP endpoint.
 *
 *   node scripts/mcp_smoke.mjs http://127.0.0.1:8787            # full check against the real engine
 *   node scripts/mcp_smoke.mjs http://127.0.0.1:8787 --mock     # gateway only (mock engine)
 *
 * Talks plain JSON-RPC over Streamable HTTP, so it has no dependencies.
 */
const base = (process.argv[2] ?? "http://127.0.0.1:8787").replace(/\/$/, "");
// Set by the deployment workflow, so that its own checks do not use up a daily allowance (limits.ts).
const selfTest = process.env.CALCBASIS_SELFTEST_KEY ? { "x-calcbasis-selftest": process.env.CALCBASIS_SELFTEST_KEY } : {};
const mock = process.argv.includes("--mock");
let nextId = 1;

async function rpc(method, params) {
	const response = await fetch(`${base}/mcp`, {
		method: "POST",
		headers: {
			"content-type": "application/json",
			accept: "application/json, text/event-stream",
			"mcp-protocol-version": "2025-06-18",
			...selfTest,
		},
		body: JSON.stringify({ jsonrpc: "2.0", id: nextId++, method, params }),
	});
	const text = await response.text();
	if (!response.ok) throw new Error(`${method}: HTTP ${response.status} ${text.slice(0, 300)}`);
	const payload = (response.headers.get("content-type") ?? "").includes("text/event-stream")
		? text
				.split("\n")
				.filter((line) => line.startsWith("data:"))
				.map((line) => line.slice(5).trim())
				.filter(Boolean)
				.at(-1)
		: text;
	const message = JSON.parse(payload);
	if (message.error) throw new Error(`${method}: ${JSON.stringify(message.error)}`);
	return message.result;
}

async function tool(name, args = {}) {
	const result = await rpc("tools/call", { name, arguments: args });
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

// Security headers on every kind of response: JSON, event stream, preflight, unknown path.
for (const [label, path, options] of [
	["GET /", "/", {}],
	["GET /healthz", "/healthz", {}],
	["unknown path", "/nope", {}],
	["OPTIONS /mcp", "/mcp", { method: "OPTIONS" }],
	["GET /mcp", "/mcp", { headers: { accept: "text/event-stream" } }],
	["POST /mcp", "/mcp", {
		method: "POST",
		headers: { "content-type": "application/json", accept: "application/json, text/event-stream", ...selfTest },
		body: JSON.stringify({ jsonrpc: "2.0", id: 0, method: "tools/list", params: {} }),
	}],
]) {
	const { headers, body } = await fetch(base + path, options);
	await body?.cancel();
	const sent = { hsts: headers.get("strict-transport-security"), nosniff: headers.get("x-content-type-options") };
	check(/^max-age=31536000\b/.test(sent.hsts ?? "") && sent.nosniff === "nosniff", `security headers on ${label}`, sent);
}

const started = Date.now();
const init = await rpc("initialize", {
	protocolVersion: "2025-06-18",
	capabilities: {},
	clientInfo: { name: "calcbasis-smoke", version: "0" },
});
check(init.serverInfo?.name === "calcbasis", "initialize", init);
check(init.protocolVersion === "2025-06-18", "a 2025-06-18 client is still served (older revisions keep working)", init);

// Revision 2026-07-28: no handshake; every request names its protocol version in a header and in _meta.
const META = {
	"io.modelcontextprotocol/protocolVersion": "2026-07-28",
	"io.modelcontextprotocol/clientCapabilities": {},
	"io.modelcontextprotocol/clientInfo": { name: "calcbasis-smoke", version: "0" },
};
async function modern(method, params = {}, name) {
	const response = await fetch(`${base}/mcp`, {
		method: "POST",
		headers: {
			"content-type": "application/json",
			accept: "application/json, text/event-stream",
			"mcp-protocol-version": "2026-07-28",
			"mcp-method": method,
			...(name ? { "mcp-name": name } : {}),
			...selfTest,
		},
		body: JSON.stringify({ jsonrpc: "2.0", id: nextId++, method, params: { ...params, _meta: META } }),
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
	return JSON.parse(payload);
}
const discover = await modern("server/discover");
check(
	discover.result?.supportedVersions?.includes("2026-07-28") &&
		discover.result?._meta?.["io.modelcontextprotocol/serverInfo"]?.name === "calcbasis",
	"server/discover offers protocol revision 2026-07-28",
	discover,
);
const modernTools = await modern("tools/list");
check(
	modernTools.result?.tools?.length === 6 && modernTools.result?.resultType === "complete",
	"2026-07-28: tools/list without a handshake",
	modernTools,
);
const modernPing = await modern("tools/call", { name: "ping", arguments: {} }, "ping");
check(
	modernPing.result?.isError === false && JSON.parse(modernPing.result.content[0].text).status === "ok",
	"2026-07-28: a tool call without a handshake",
	modernPing,
);
check(/describe_calculation/.test(init.instructions ?? ""), "initialize gives the model instructions", init);

const tools = (await rpc("tools/list", {})).tools.map((t) => t.name).sort();
check(
	["convert_units", "describe_calculation", "ping", "report_issue", "run_calculation", "search_calculations"].every((n) =>
		tools.includes(n),
	),
	"tools/list has the expected tools",
	tools,
);

const ping = await tool("ping");
check(ping.data.status === "ok", "ping reaches the engine through the service binding", ping.data);
check(ping.data.limits?.calculations_per_address_per_day > 0, "ping states the limits of the public beta", ping.data);

const listed = (await rpc("tools/list", {})).tools;
check(
	listed.every((t) => typeof t.annotations?.readOnlyHint === "boolean" && Boolean(t.title) && t.annotations.title === t.title),
	"every tool has a title (also in its annotations) and says whether it only reads",
	listed.map((t) => [t.name, t.annotations]),
);

if (!mock) {
	const search = await tool("search_calculations", { query: "thread stress area" });
	check(search.data.calculations?.[0]?.id === "mechanical/B-01", "search finds mechanical/B-01", search.data);

	const filtered = await tool("search_calculations", { query: "wall thicknes", standard: "b31-3", limit: 3 });
	check(
		filtered.data.calculations?.[0]?.id === "mechanical/P-201" && filtered.data.spelling_corrections?.length === 1,
		"search corrects a typo and filters by a standard (B31.3 wall thickness)",
		filtered.data,
	);

	const describe = await tool("describe_calculation", { calculation_id: "mechanical/B-02-long" });
	check(describe.data.sources?.length > 0 && describe.data.inputs?.length > 0, "describe returns inputs and sources");

	const run = await tool("run_calculation", {
		calculation_id: "mechanical/B-01",
		inputs: { nominal_diameter: { value: 12, unit: "mm" } },
	});
	const area = run.data.results?.stress_area?.value;
	check(Math.abs(area - 84.2665) < 0.001, "M12 stress area = 84.27 mm²", run.data);
	check(String(run.data.result_hash).startsWith("sha256:"), "result carries a result_hash");

	const noUnit = await tool("run_calculation", {
		calculation_id: "mechanical/B-01",
		inputs: { nominal_diameter: 12 },
	});
	check(noUnit.isError && noUnit.data.error?.code === "missing_unit", "input without a unit is refused", noUnit.data);

	const outOfScope = await tool("run_calculation", {
		calculation_id: "mechanical/B-05",
		inputs: {
			preload: "30 kN",
			external_axial_load: "-10 kN",
			bolt_load_fraction: 0.2,
			stress_area: "58 mm**2",
			yield_strength: "940 MPa",
		},
	});
	check(
		outOfScope.isError && outOfScope.data.error?.code === "out_of_scope" && !("results" in outOfScope.data),
		"out-of-scope input is refused without numbers",
		outOfScope.data,
	);

	const weld = await tool("run_calculation", {
		calculation_id: "mechanical/W-03",
		inputs: {
			segments: [
				{ x1: "0 mm", y1: "0 mm", x2: "0 mm", y2: "200 mm" },
				{ x1: "100 mm", y1: "0 mm", x2: "100 mm", y2: "200 mm" },
			],
			throat_thickness: "5 mm",
			force_y: "-20 kN",
			load_point_x: "300 mm",
			load_point_y: "100 mm",
		},
	});
	check(
		Math.abs(weld.data.results?.max_stress?.value - 53.146) < 0.001,
		"weld group with a table input: max stress = 53.15 MPa",
		weld.data,
	);

	const preheat = await tool("run_calculation", {
		calculation_id: "mechanical/W-07",
		inputs: {
			carbon: "0.18 %",
			manganese: "1.40 %",
			silicon: "0.30 %",
			plate_thickness: "40 mm",
			hydrogen_content: "5 ml/100g",
			heat_input: "1 kJ/mm",
		},
	});
	check(
		Math.abs(preheat.data.results?.preheat_temperature?.value - 119.361) < 0.001,
		"preheat with percent and ml/100g units = 119.4 °C",
		preheat.data,
	);

	const planned = await tool("run_calculation", { calculation_id: "mechanical/B-09", inputs: {} });
	if (process.env.WITH_CLOSED_PACK) {
		// The closed-tier pack is deployed: the calculation exists and complains about the missing inputs.
		check(
			planned.isError && !["unknown_calculation", "hosted_only"].includes(planned.data.error?.code),
			"with the closed-tier pack deployed, mechanical/B-09 exists",
			planned.data,
		);
	} else {
		check(
			planned.isError && planned.data.error?.code === "hosted_only",
			"a closed-source calculation is answered with where it runs",
			planned.data,
		);
	}

	// An incomplete report is refused by the engine before anything is filed, so this is safe to run
	// against a deployment that files real issues.
	const report = await tool("report_issue", {
		summary: "smoke test",
		category: "wrong_result",
		calculation_id: "mechanical/B-01",
	});
	check(
		report.isError && report.data.error?.code === "missing_input" && Boolean(report.data.error?.hint),
		"report_issue refuses a wrong_result report without an expected value",
		report.data,
	);

	const convert = await tool("convert_units", { value: 50, from_unit: "lbf*ft", to_unit: "N*m" });
	check(Math.abs(convert.data.result?.value - 67.7909) < 0.001, "convert 50 lbf·ft = 67.79 N·m", convert.data);
}

console.log(`${process.exitCode ? "FAILED" : "passed"} in ${Date.now() - started} ms against ${base}`);
