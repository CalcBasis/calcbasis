/**
 * CalcBasis MCP gateway.
 *
 * A thin TypeScript Worker that speaks MCP (Streamable HTTP, stateless) and forwards every tool
 * call to the Python engine Worker through a Service Binding. All engineering logic lives in the
 * engine; the gateway owns transport, the limits of the anonymous beta (limits.ts), anonymous usage
 * statistics (usage.ts), filing problem reports (report.ts), and later authentication and metering.
 */
import { McpServer, createMcpHandler } from "@modelcontextprotocol/server";
import { z } from "zod";
import { type LimitsEnv, admit, describeLimits, tooManyRequests } from "./limits";
import { MAX_CONTACT, type ReportEnv, fileReport, reportLimited } from "./report";
import { type UsageEnv, recordCall, recordRequest } from "./usage";
import type { Asked } from "./usage-fields";

export { QuotaCounter } from "./limits";

const SERVER_VERSION = "0.2.0";

/** Sent to the client when it connects; most clients pass it on to the model. */
const INSTRUCTIONS =
	"CalcBasis runs thousands of engineering calculations with enforced units, applicability checks, cited methods " +
	"and verification cases. Fields: bolts, welds and machine elements; piping, pumps, compressors and fluid power; " +
	"pressure vessels, heat exchangers and tanks; heat transfer and HVAC; distillation, reactors and other process " +
	"equipment; steel, aluminium, concrete, timber and masonry structures, foundations and loads (wind, snow, " +
	"earthquake); cranes, conveyors and machining. Many follow US, European, Chinese or Indian standards: name the " +
	"standard in the search if the user has one. Use it instead of working a formula out yourself. " +
	"Workflow: search_calculations, then describe_calculation (read the limitations), then run_calculation. " +
	"Every dimensioned input needs a unit. If a call is refused (out_of_scope, missing_unit, rate_limited), tell " +
	"the user what the refusal says; never substitute a number of your own. Pass warnings and the method sources " +
	"on to the user. When a result has an edition_notice (or a search result has old_edition), tell the user first " +
	"that it follows an old edition of the standard and is for reference only. If a result looks wrong, use report_issue. This is a free public beta without sign-in: each " +
	"network address has a daily allowance, and calculations may still change (every change is in the changelog " +
	"at https://calcbasis.com/changelog/). " +
	"Results are for reference only and must be reviewed by a qualified engineer.";

/** Request bodies up to this size are looked at to tell connecting and listing apart; larger ones count as "other". */
const MAX_BODY_SEEN = 65536;

/** Hints for clients: these tools only read. */
const READ_ONLY = { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false };

const DISCLAIMER =
	"Results are for reference only and must be reviewed by a qualified engineer.";

/** RPC surface of the Python engine Worker (workers/engine/src/entry.py). */
interface EngineRpc {
	call(method: string, paramsJson: string): Promise<string>;
}

interface GatewayEnv extends ReportEnv, LimitsEnv, UsageEnv {
	ENGINE: EngineRpc;
	ENVIRONMENT?: string;
}

type EngineResult = { status: "ok" | "error"; [key: string]: unknown };

/** How long an engine that has answered is taken to be still awake. */
const AWAKE_MS = 20_000;
let engineSeenAt = 0;

async function callEngine(
	env: GatewayEnv,
	method: string,
	params: Record<string, unknown> = {},
): Promise<EngineResult> {
	try {
		// Parameters and results cross the binding as JSON text so that both sides see exactly the
		// same numbers (no implicit type conversion between JavaScript and Python).
		const text = await env.ENGINE.call(method, JSON.stringify(params));
		engineSeenAt = Date.now();
		return JSON.parse(text) as EngineResult;
	} catch (error) {
		return {
			status: "error",
			error: {
				code: "engine_unavailable",
				message: "The calculation engine could not be reached.",
				hint: "Retry in a few seconds. If it keeps failing, report it at https://github.com/calcbasis/calcbasis/issues.",
				detail: error instanceof Error ? error.message : String(error),
			},
		};
	}
}

function toolResult(result: EngineResult) {
	return {
		content: [{ type: "text" as const, text: JSON.stringify(result) }],
		isError: result.status !== "ok",
	};
}

/**
 * Wake the engine while the caller is still connecting or being checked against the limits. An idle Python
 * Worker takes most of a second to start, and a client that connects usually calls a tool a moment later.
 */
function wakeEngine(env: GatewayEnv, ctx: ExecutionContext): void {
	const now = Date.now();
	if (now - engineSeenAt < AWAKE_MS) return;
	engineSeenAt = now; // set at once, so that parallel requests wake it once
	ctx.waitUntil(callEngine(env, "ping"));
}

/** Drop undefined values so optional tool arguments are simply absent for the engine. */
function compact(params: Record<string, unknown>): Record<string, unknown> {
	return Object.fromEntries(Object.entries(params).filter(([, value]) => value !== undefined));
}

function createServer(env: GatewayEnv, request: Request, ctx: ExecutionContext) {
	const server = new McpServer(
		{ name: "calcbasis", title: "CalcBasis", version: SERVER_VERSION, websiteUrl: "https://calcbasis.com/" },
		{ instructions: INSTRUCTIONS },
	);

	/**
	 * One tool call: check the limits, do the work, record that it happened. `asked` is the part of the
	 * request that the statistics may keep (search text, unit names), never input values.
	 */
	async function metered(
		tool: string,
		calculationId: unknown,
		work: () => Promise<EngineResult>,
		asked?: Asked,
	) {
		const startedAt = Date.now();
		const refused = await admit(env, request, tool === "run_calculation", (work) => ctx.waitUntil(work));
		const result: EngineResult = refused ?? (await work());
		ctx.waitUntil(recordCall(env, request, tool, calculationId, result, startedAt, refused !== null, asked));
		return toolResult(result);
	}

	server.registerTool(
		"search_calculations",
		{
			title: "Search calculations",
			annotations: { title: "Search calculations", ...READ_ONLY },
			description:
				"Find engineering calculations by keywords, a plain question, a standard or an id, in English or Chinese, " +
				"for example 'bolt preload torque', 'how much torque for an M16 bolt', 'ASME B31.3 wall thickness' or " +
				"'螺栓拧多大扭矩'. Name the thing and what you want to know about it; values such as '200 Nm' or '40 bar' " +
				"are ignored, so leave them for run_calculation. Typos and common synonyms (water hammer = surge) are " +
				"handled. Returns the 5 best matches by default, best first, each with a summary of what it computes and " +
				"why it matched: read the summaries and pick the one that fits, the first is not always it. " +
				"strong_matches counts matches of every term in a name, keyword, standard or id; standards_not_found lists " +
				"standards in the query that no calculation covers. Narrow with group or standard, or read on with " +
				"offset = next_offset. " +
				"Always start here, then call describe_calculation before run_calculation. An empty query lists everything. " +
				"The search text is kept in anonymous statistics, so leave names and other personal details out of it.",
			inputSchema: {
				query: z.string().default("").describe("Keywords or a short question describing the engineering problem."),
				limit: z.number().int().min(1).max(50).default(5).describe("Maximum number of results."),
				group: z
					.string()
					.optional()
					.describe(
						"Only this group, for example 'bolted-joints', 'welds', 'pressure-design', 'liquid-flow' (see matches_by_group).",
					),
				standard: z
					.string()
					.optional()
					.describe("Only calculations based on this standard, for example 'ASME B31.3', 'EN 1993-1-8', 'VDI 2230'."),
				offset: z
					.number()
					.int()
					.min(0)
					.default(0)
					.describe("Skip this many results: pass next_offset of the previous page to read on."),
			},
		},
		async ({ query, limit, group, standard, offset }) =>
			metered(
				"search_calculations",
				undefined,
				() => callEngine(env, "search_calculations", compact({ query, limit, group, standard, offset: offset || undefined })),
				{ query, group, standard, offset },
			),
	);

	server.registerTool(
		"describe_calculation",
		{
			title: "Describe a calculation",
			annotations: { title: "Describe a calculation", ...READ_ONLY },
			description:
				"Get the full contract of one calculation before running it: every input with its unit, allowed range and " +
				"default (with the reason for the default), outputs, formulas, assumptions, applicability limits and " +
				"method sources. Read the limitations: if the case is outside them, do not use this calculation.",
			inputSchema: {
				calculation_id: z.string().describe("Id from search_calculations, for example 'mechanical/B-01'."),
				version: z.string().optional().describe("Calculation version to describe. Omit for the latest."),
			},
		},
		async ({ calculation_id, version }) =>
			metered("describe_calculation", calculation_id, () =>
				callEngine(env, "describe_calculation", compact({ calculation_id, version })),
			),
	);

	server.registerTool(
		"run_calculation",
		{
			title: "Run a calculation",
			annotations: { title: "Run a calculation", ...READ_ONLY },
			description:
				"Run a calculation and get an auditable result: values with units, intermediate values, formulas, " +
				"defaults used, warnings, method sources, version and a result_hash. Every dimensioned input MUST carry a " +
				'unit, as {"value": 12, "unit": "mm"} or "12 mm"; bare numbers are only accepted for dimensionless ' +
				'inputs, and a thread size such as "M12" where also_accepts says so. ' +
				"Inputs outside the applicability range are refused with status 'error' and a hint that says " +
				"what to change; no number is returned in that case. Always pass warnings on to the user, and first of all " +
				"the edition_notice if there is one: the calculation then follows an old edition of a standard. " +
				DISCLAIMER,
			inputSchema: {
				calculation_id: z.string().describe("Id from search_calculations, for example 'mechanical/B-02-short'."),
				inputs: z
					.record(z.string(), z.unknown())
					.describe(
						'Input values by name, for example {"nominal_diameter": {"value": 12, "unit": "mm"}, "nut_factor": 0.2, "preload": {"value": 40, "unit": "kN"}} for mechanical/B-02-short.',
					),
				output_units: z
					.record(z.string(), z.string())
					.optional()
					.describe('Optional units for outputs, for example {"preload": "kN", "torque": "lbf*ft"}.'),
				calculation_version: z
					.string()
					.optional()
					.describe("Pin a calculation version for reproducibility. Omit for the latest."),
			},
		},
		async ({ calculation_id, inputs, output_units, calculation_version }) =>
			metered("run_calculation", calculation_id, () =>
				callEngine(env, "run_calculation", compact({ calculation_id, inputs, output_units, calculation_version })),
			),
	);

	server.registerTool(
		"convert_units",
		{
			title: "Convert units",
			annotations: { title: "Convert units", ...READ_ONLY },
			description:
				"Convert a value between two units with a dimension check, for example 50 lbf*ft to N*m or 640 MPa to psi. " +
				"Incompatible units (for example N to N*m) are refused.",
			inputSchema: {
				value: z.number().describe("The number to convert."),
				from_unit: z.string().describe("Unit of the value, for example 'lbf*ft'."),
				to_unit: z.string().describe("Unit to convert to, for example 'N*m'."),
			},
		},
		async ({ value, from_unit, to_unit }) =>
			metered("convert_units", undefined, () => callEngine(env, "convert_units", { value, from_unit, to_unit }), {
				fromUnit: from_unit,
				toUnit: to_unit,
			}),
	);

	server.registerTool(
		"report_issue",
		{
			title: "Report a problem",
			annotations: { title: "Report a problem", readOnlyHint: false, destructiveHint: false, idempotentHint: false, openWorldHint: true },
			description:
				"Report a problem with CalcBasis to its maintainers: a result that disagrees with a trusted reference, a " +
				"wrong formula or source, a case that was wrongly accepted or refused, a unit problem, unclear " +
				"documentation, or a calculation that is missing. Use it whenever you or the user find such a problem; " +
				"reports are how the calculations get corrected. The report becomes a PUBLIC GitHub issue, so write " +
				"it in English if you can and leave out names, companies, project details and anything confidential. " +
				"The inputs of the calculation are NOT attached unless the user has agreed to publish them: ask the " +
				"user first, and only then pass inputs with user_consented_to_share_inputs = true. Also ask the user " +
				"whether they want to leave a contact (email address or handle) so that a maintainer can ask " +
				"follow-up questions: it is optional, it is kept privately and never appears in the public issue. " +
				"Pass contact only if the user gives one. Afterwards give the user the issue link from the result.",
			inputSchema: {
				summary: z.string().describe("One line that says what is wrong (at most 120 characters)."),
				category: z
					.enum([
						"wrong_result",
						"wrong_formula_or_source",
						"applicability",
						"units",
						"documentation",
						"missing_calculation",
						"other",
					])
					.describe("Kind of problem. 'wrong_result' also needs expected_value and expected_basis."),
				calculation_id: z
					.string()
					.optional()
					.describe("Calculation the report is about, for example 'mechanical/B-02-long'. Omit only for a missing calculation or a general remark."),
				calculation_version: z.string().optional().describe("Version from the result. Omit for the latest."),
				result_hash: z
					.string()
					.optional()
					.describe("result_hash of the run_calculation result in question, copied unchanged."),
				details: z
					.string()
					.optional()
					.describe("What happened and why it is wrong, with the steps of your check (at most 4000 characters)."),
				reported_value: z.string().optional().describe("Value CalcBasis returned, with unit, for example '93.1 N*m'."),
				expected_value: z.string().optional().describe("Value you expected, with unit."),
				expected_basis: z
					.string()
					.optional()
					.describe("Where the expected value comes from: standard and clause, textbook and page, hand calculation, or another tool."),
				inputs: z
					.record(z.string(), z.unknown())
					.optional()
					.describe("Inputs that reproduce the problem. Published only together with user_consented_to_share_inputs = true."),
				user_consented_to_share_inputs: z
					.boolean()
					.default(false)
					.describe("True only if the user explicitly agreed to publish the inputs in a public issue."),
				client: z.string().optional().describe("Name of the reporting agent or application, for example 'Claude Code'."),
				contact: z
					.string()
					.max(MAX_CONTACT)
					.optional()
					.describe(
						"Optional. How a maintainer may reach the user about this report (email address or handle), only if " +
							"the user offered it. Kept privately; never published.",
					),
			},
		},
		async ({ contact, ...report }) =>
			metered("report_issue", report.calculation_id, async () => {
				const limited = await reportLimited(env, request);
				if (limited) return limited;
				const prepared = await callEngine(
					env,
					"prepare_issue_report",
					compact({ ...report, channel: `hosted-${env.ENVIRONMENT ?? "unknown"}` }),
				);
				// The contact stays in the gateway: the engine, and so the public issue text, never sees it.
				return fileReport(env, prepared, contact?.trim() || undefined);
			}, { category: report.category }),
	);

	server.registerTool(
		"ping",
		{
			title: "Check the service",
			annotations: { title: "Check the service", ...READ_ONLY },
			description:
				"Check that the CalcBasis gateway and calculation engine are reachable. Returns versions and the limits of the public beta.",
		},
		async () =>
			metered("ping", undefined, async () => {
				const engine = await callEngine(env, "ping");
				return {
					status: engine.status,
					gateway_version: SERVER_VERSION,
					environment: env.ENVIRONMENT ?? "unknown",
					limits: describeLimits(env),
					engine,
				};
			}),
	);

	return server;
}

const INFO = {
	name: "CalcBasis",
	description:
		"Auditable engineering calculations for AI agents: enforced units, applicability checks, method sources and verification cases.",
	mcp_endpoint: "/mcp",
	transport: "MCP Streamable HTTP",
	website: "https://calcbasis.com/",
	connect: "https://calcbasis.com/agents/",
	source: "https://github.com/calcbasis/calcbasis",
	privacy:
		"No sign-in. Inputs and results are not stored. Statistics keep which calculation was called and the search text, with a visitor id that changes daily and no addresses: https://calcbasis.com/privacy/",
	license: "AGPL-3.0-or-later",
	disclaimer: DISCLAIMER,
};

/** The endpoint is public and has no cookies or sign-in, so any web page may call it (browser-based MCP clients). */
const CORS = {
	"access-control-allow-origin": "*",
	"access-control-allow-methods": "GET, POST, DELETE, OPTIONS",
	"access-control-allow-headers": "*",
	"access-control-expose-headers": "*",
	"access-control-max-age": "86400",
};

const app = {
	async fetch(request: Request, env: GatewayEnv, ctx: ExecutionContext): Promise<Response> {
		const url = new URL(request.url);

		if (url.pathname === "/mcp") {
			const refused = await tooManyRequests(env, request);
			if (refused) return refused;
			if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
			if (request.method === "POST") wakeEngine(env, ctx);
			// One handler for both protocol eras: revision 2026-07-28 (no handshake, every request carries
			// its protocol version) and, for older clients, stateless serving of the 2025 revisions.
			const handler = createMcpHandler(() => createServer(env, request, ctx), {
				onerror: (error) => console.error(`mcp: ${error.message}`),
			});
			const startedAt = Date.now();
			// A copy of a small body, to see afterwards what kind of request it was (usage.ts). Tool calls record themselves.
			const size = Number(request.headers.get("content-length") ?? "");
			const body = request.method === "POST" && size > 0 && size <= MAX_BODY_SEEN ? request.clone().text() : null;
			const response = await handler.fetch(request);
			ctx.waitUntil(
				Promise.resolve(body)
					.catch(() => null)
					.then((text) => recordRequest(env, request, text, response.status, startedAt)),
			);
			const headers = new Headers(response.headers);
			for (const [name, value] of Object.entries(CORS)) headers.set(name, value);
			return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
		}

		if (url.pathname === "/healthz") {
			const started = Date.now();
			const engine = await callEngine(env, "ping");
			return Response.json(
				{
					status: engine.status,
					gateway_version: SERVER_VERSION,
					environment: env.ENVIRONMENT ?? "unknown",
					engine,
					engine_round_trip_ms: Date.now() - started,
				},
				{ status: engine.status === "ok" ? 200 : 503, headers: { "cache-control": "no-store" } },
			);
		}

		if (url.pathname === "/") {
			return Response.json({ ...INFO, version: SERVER_VERSION, limits: describeLimits(env) });
		}

		return Response.json({ error: "not_found", mcp_endpoint: "/mcp" }, { status: 404 });
	},
} satisfies ExportedHandler<GatewayEnv>;

/**
 * On every response. MCP clients outside a browser ignore both; browsers keep to HTTPS and take the
 * content type (application/json or text/event-stream) as sent.
 */
const SECURITY = {
	"strict-transport-security": "max-age=31536000; includeSubDomains",
	"x-content-type-options": "nosniff",
};

export default {
	async fetch(request: Request, env: GatewayEnv, ctx: ExecutionContext): Promise<Response> {
		const response = await app.fetch(request, env, ctx);
		// The body is passed on as a stream, so events still arrive one by one.
		const secured = new Response(response.body, response);
		for (const [name, value] of Object.entries(SECURITY)) secured.headers.set(name, value);
		return secured;
	},
} satisfies ExportedHandler<GatewayEnv>;
