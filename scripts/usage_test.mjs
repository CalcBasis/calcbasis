/**
 * What the usage statistics keep of a tool call (workers/gateway/src/usage-fields.ts).
 * Run with Node 22.18 or later: node scripts/usage_test.mjs
 */
import { MAX_SEARCH_TEXT, cleanText, dataPoint, requestsSeen } from "../workers/gateway/src/usage-fields.ts";

let failed = 0;
function check(ok, what, detail) {
	console.log(`${ok ? "ok  " : "FAIL"} ${what}`);
	if (!ok) {
		failed += 1;
		if (detail !== undefined) console.log("     ", JSON.stringify(detail));
	}
}

const base = {
	requestedId: undefined,
	limited: false,
	durationMs: 12,
	client: "claude-code",
	userAgent: "claude-code/2.1.4 (cli)",
	protocol: "2026-07-28",
	country: "DE",
	environment: "production",
};
const B = { tool: 0, id: 1, outcome: 2, code: 3, client: 4, country: 5, env: 6, query: 7, group: 8, standard: 9, top: 10, notFound: 11, unknownId: 12, trouble: 13, warnings: 14, units: 15, protocol: 16, version: 17, visitor: 18 };
B.tester = 19;
const D = { ms: 0, results: 1, strong: 2, total: 3, offset: 4, defaults: 5 };

// Search: the text, the filters and what came back.
{
	const point = dataPoint({
		...base,
		tool: "search_calculations",
		asked: { query: "  螺栓拧多大扭矩\n M16 8.8 ", group: "bolted-joints", standard: "VDI 2230", offset: 0 },
		result: {
			status: "ok",
			calculations: [{ id: "mechanical/B-01" }, { id: "mechanical/B-02-long" }, { id: "not an id" }],
			strong_matches: 2,
			total_matches: 9,
			standards_not_found: ["ISO 99999"],
		},
	});
	check(point.indexes[0] === "search_calculations" && point.blobs.length === 20 && point.doubles.length === 6, "a data point has 20 text and 6 number columns", point);
	check(point.blobs[B.query] === "螺栓拧多大扭矩 M16 8.8", "search text is kept on one line", point.blobs[B.query]);
	check(point.blobs[B.group] === "bolted-joints" && point.blobs[B.standard] === "VDI 2230", "search filters are kept");
	check(point.blobs[B.top] === "mechanical/B-01,mechanical/B-02-long", "ids of the first results are kept", point.blobs[B.top]);
	check(point.blobs[B.notFound] === "ISO 99999", "standards without a calculation are kept");
	check(point.doubles[D.results] === 3 && point.doubles[D.strong] === 2 && point.doubles[D.total] === 9 && point.doubles[D.offset] === 0, "search counts", point.doubles);
	check(point.blobs[B.protocol] === "2026-07-28" && point.blobs[B.version] === "2.1.4" && point.blobs[B.client] === "claude-code", "protocol revision and client version");
}

// Personal data that does not belong in a search is replaced, and long text is cut.
{
	const text = cleanText("flange for jane.doe@example.com tel 13800138000 see https://example.com/a?b=c GB/T 150.3-2011", 200);
	check(text === "flange for [email] tel [number] see [link] GB/T 150.3-2011", "email, digit run and link are replaced; a standard number is not", text);
	const long = cleanText("x".repeat(5000), MAX_SEARCH_TEXT);
	check(Array.from(long).length === MAX_SEARCH_TEXT && long.endsWith("…"), "long search text is cut");
	check(cleanText(undefined, 10) === "" && cleanText(42, 10) === "", "text that is not a string is dropped");
	const point = dataPoint({ ...base, tool: "search_calculations", asked: { query: "a@b.co" }, result: { status: "error", error: { code: "rate_limited" } }, limited: true });
	check(point.blobs[B.query] === "[email]" && point.blobs[B.outcome] === "limited" && point.doubles[D.results] === -1, "a refused search still records its cleaned text");
}

// A run: the calculation, warnings and defaults; never the inputs.
{
	const point = dataPoint({
		...base,
		tool: "run_calculation",
		requestedId: "mechanical/B-01",
		result: {
			status: "ok",
			inputs: { nominal_diameter: { value: 16, unit: "mm" } },
			outputs: { torque: { value: 200.123456, unit: "N*m" } },
			warnings: [{ code: "high_utilisation", message: "secret 987" }, { code: "high_utilisation" }],
			defaults_used: [{ param: "nut_factor", value: 0.2 }],
		},
	});
	check(point.blobs[B.id] === "mechanical/B-01" && point.blobs[B.warnings] === "high_utilisation" && point.doubles[D.defaults] === 1, "run: id, warning codes, number of defaults", point);
	const everything = JSON.stringify(point);
	check(!/200\.123456|987|"16"|nominal_diameter/.test(everything), "run: no input or output value in the data point", everything);
	check(point.blobs[B.query] === "" && point.doubles[D.results] === -1, "run: search columns are empty");
}

// A refused run: which inputs, not which values.
{
	const point = dataPoint({
		...base,
		tool: "run_calculation",
		requestedId: "mechanical/B-01",
		result: {
			status: "error",
			error: {
				code: "unknown_input",
				details: {
					unknown: ["diametre", "my secret project 7"],
					valid_inputs: ["nominal_diameter"],
					problems: [
						{ code: "unknown_input", details: { unknown: ["diametre"], valid_inputs: ["nominal_diameter"] } },
						{ code: "missing_input", details: { missing: ["preload"] } },
						{ code: "missing_unit", details: { param: "pitch" } },
					],
				},
			},
		},
	});
	check(point.blobs[B.trouble] === "missing:preload unknown:diametre invalid:pitch", "refused run: names of the inputs at fault", point.blobs[B.trouble]);
	const scope = dataPoint({
		...base,
		tool: "run_calculation",
		requestedId: "mechanical/B-01",
		result: { status: "error", error: { code: "out_of_scope", details: { violations: [{ param: "nut_factor", value: 3, allowed: "≤ 1" }, { check: "slender_joint", description: "..." }] } } },
	});
	check(scope.blobs[B.trouble] === "outside:nut_factor,slender_joint" && scope.blobs[B.code] === "out_of_scope", "out of scope: which limit", scope.blobs[B.trouble]);
}

// An id that does not exist is kept apart from the known ones, and only if it looks like an id.
{
	const unknown = { status: "error", error: { code: "unknown_calculation" } };
	const point = dataPoint({ ...base, tool: "describe_calculation", requestedId: "mechanical/gear-tooth-bending", result: unknown });
	check(point.blobs[B.id] === "" && point.blobs[B.unknownId] === "mechanical/gear-tooth-bending", "unknown id goes to its own column", point);
	const junk = dataPoint({ ...base, tool: "describe_calculation", requestedId: "call me on 555 0100, John", result: unknown });
	check(junk.blobs[B.id] === "" && junk.blobs[B.unknownId] === "", "free text in place of an id is dropped");
}

// Units, report category, the deployment's own checks.
{
	const units = dataPoint({ ...base, tool: "convert_units", asked: { fromUnit: "lbf*ft", toUnit: "N*m" }, result: { status: "ok" } });
	check(units.blobs[B.units] === "lbf*ft>N*m", "unit conversion is kept as from>to", units.blobs[B.units]);
	const odd = dataPoint({ ...base, tool: "convert_units", asked: { fromUnit: "x".repeat(80), toUnit: "m" }, result: { status: "error", error: { code: "unknown_unit" } } });
	check(odd.blobs[B.units] === "", "an overlong unit is dropped");
	const report = dataPoint({ ...base, tool: "report_issue", requestedId: "mechanical/B-01", asked: { category: "wrong_result" }, result: { status: "ok" } });
	check(report.blobs[B.units] === "wrong_result", "report category is kept");
	const self = dataPoint({ ...base, client: "selftest", userAgent: "node/22", protocol: "junk", country: "xx", tool: "ping", result: { status: "ok" } });
	const own = dataPoint({ ...base, source: "tester", tool: "ping", result: { status: "ok" } });
	check(own.blobs[B.tester] === "tester" && self.blobs[B.tester] === "", "calls with the owner's test key are marked");
	const ours = dataPoint({ ...base, source: "team", tool: "ping", result: { status: "ok" } });
	const listed = dataPoint({ ...base, source: "ref:glama", tool: "ping", result: { status: "ok" } });
	const malformed = dataPoint({ ...base, source: "ref:Hello World!", tool: "ping", result: { status: "ok" } });
	check(ours.blobs[B.tester] === "team" && listed.blobs[B.tester] === "ref:glama" && malformed.blobs[B.tester] === "", "source column: team, ref, and malformed values dropped");
	check(self.blobs[B.version] === "" && self.blobs[B.protocol] === "" && self.blobs[B.country] === "", "malformed protocol and country are dropped");
}

// Visitor id of the day: kept only in its exact shape.
{
	const point = dataPoint({ ...base, visitor: "0123456789abcdef", tool: "ping", result: { status: "ok" } });
	check(point.blobs[B.visitor] === "0123456789abcdef", "visitor id is kept");
	const bad = dataPoint({ ...base, visitor: "203.0.113.7", tool: "ping", result: { status: "ok" } });
	check(bad.blobs[B.visitor] === "", "anything that is not a visitor id (an address, say) is dropped");
}

// Requests that are not tool calls.
{
	const names = (method, body) => requestsSeen(method, body).map((seen) => seen.name);
	const rpc = (method, params) => JSON.stringify({ jsonrpc: "2.0", id: 1, method, params });
	check(String(names("POST", rpc("tools/list"))) === "mcp:tools/list", "tools/list is recorded by name");
	check(String(names("POST", rpc("server/discover"))) === "mcp:server/discover", "server/discover is recorded by name");
	check(names("POST", rpc("tools/call", { name: "ping" })).length === 0, "a tool call leaves no second data point");
	check(names("POST", JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" })).length === 0, "notifications are not recorded");
	check(names("POST", JSON.stringify({ jsonrpc: "2.0", id: 1, result: {} })).length === 0, "replies are not recorded");
	check(String(names("POST", rpc("my/secret-method"))) === "mcp:other", "an unlisted method is recorded as other, without its name");
	check(String(names("POST", "{not json")) === "mcp:invalid" && String(names("POST", null)) === "mcp:other", "unreadable bodies");
	check(String(names("GET", null)) === "mcp:get" && String(names("DELETE", null)) === "mcp:delete", "GET and DELETE");
	check(String(names("POST", JSON.stringify([JSON.parse(rpc("initialize")), JSON.parse(rpc("tools/list"))]))) === "mcp:initialize,mcp:tools/list", "a batch gives one entry per message");
	const [hello] = requestsSeen("POST", rpc("initialize", { clientInfo: { name: "Claude Desktop", version: "1.4.2" }, capabilities: {} }));
	const point = dataPoint({ ...base, tool: hello.name, result: { status: "ok" }, asked: { clientInfo: hello.clientInfo } });
	check(point.blobs[B.tool] === "mcp:initialize" && point.blobs[B.units] === "Claude Desktop/1.4.2" && point.doubles[D.results] === -1, "connecting records what the client calls itself", point);
	const refused = dataPoint({ ...base, tool: "mcp:get", result: { status: "error", error: { code: "http_405" } } });
	check(refused.blobs[B.outcome] === "error" && refused.blobs[B.code] === "http_405", "a refused request records its HTTP status");
}

// Workers Analytics Engine: at most 20 text columns, 16 KB of text in a data point.
{
	const big = "界".repeat(5000);
	const point = dataPoint({
		...base,
		tool: "search_calculations",
		asked: { query: big, group: big, standard: big },
		result: { status: "ok", calculations: Array.from({ length: 50 }, (_, i) => ({ id: `mechanical/V-${1000 + i}-some-long-suffix-here` })), standards_not_found: Array.from({ length: 80 }, () => big) },
	});
	const bytes = point.blobs.reduce((sum, blob) => sum + new TextEncoder().encode(blob).length, 0);
	check(point.blobs.length <= 20 && point.doubles.length <= 20 && bytes < 4096, `worst case stays small (${bytes} bytes)`);
}

console.log(failed ? `\n${failed} check(s) failed` : "\nall usage checks passed");
process.exit(failed ? 1 : 0);
