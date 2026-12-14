/**
 * CalcBasis MCP gateway.
 *
 * A thin TypeScript Worker that speaks MCP (Streamable HTTP, stateless) and forwards every tool
 * call to the Python engine Worker through a Service Binding. All engineering logic lives in the
 * engine; the gateway owns transport, and later authentication, rate limiting and metering.
 */
import { McpServer } from "@modelcontextprotocol/server";
import { createMcpHandler } from "agents/mcp/server";
import { z } from "zod";

const SERVER_VERSION = "0.1.0";

const DISCLAIMER =
	"Results are for reference only and must be reviewed by a qualified engineer.";

/** RPC surface of the Python engine Worker (workers/engine/src/entry.py). */
interface EngineRpc {
	call(method: string, paramsJson: string): Promise<string>;
}

interface GatewayEnv {
	ENGINE: EngineRpc;
	ENVIRONMENT?: string;
}

type EngineResult = { status: "ok" | "error"; [key: string]: unknown };

async function callEngine(
	env: GatewayEnv,
	method: string,
	params: Record<string, unknown> = {},
): Promise<EngineResult> {
	try {
		// Parameters and results cross the binding as JSON text so that both sides see exactly the
		// same numbers (no implicit type conversion between JavaScript and Python).
		const text = await env.ENGINE.call(method, JSON.stringify(params));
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

/** Drop undefined values so optional tool arguments are simply absent for the engine. */
function compact(params: Record<string, unknown>): Record<string, unknown> {
	return Object.fromEntries(Object.entries(params).filter(([, value]) => value !== undefined));
}

function createServer(env: GatewayEnv) {
	const server = new McpServer({ name: "calcbasis", version: SERVER_VERSION });

	server.registerTool(
		"search_calculations",
		{
			description:
				"Find engineering calculations by keyword (English or Chinese), for example 'bolt preload torque' or " +
				"'螺纹 应力截面积'. Returns ids, names and a summary of what each calculation covers and does not cover. " +
				"Always start here, then call describe_calculation before run_calculation. An empty query lists everything. " +
				"Each result has a tier (open, cloud, enterprise) and an availability: 'available' can be run now, " +
				"'planned' is listed for information only and cannot be run yet.",
			inputSchema: {
				query: z.string().default("").describe("Keywords describing the engineering problem."),
				limit: z.number().int().min(1).max(50).default(10).describe("Maximum number of results."),
			},
		},
		async ({ query, limit }) => toolResult(await callEngine(env, "search_calculations", { query, limit })),
	);

	server.registerTool(
		"describe_calculation",
		{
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
			toolResult(await callEngine(env, "describe_calculation", compact({ calculation_id, version }))),
	);

	server.registerTool(
		"run_calculation",
		{
			description:
				"Run a calculation and get an auditable result: values with units, intermediate values, formulas, " +
				"defaults used, warnings, method sources, version and a result_hash. Every dimensioned input MUST carry a " +
				'unit, as {"value": 12, "unit": "mm"} or "12 mm"; bare numbers are only accepted for dimensionless ' +
				"inputs. Inputs outside the applicability range are refused with status 'error' and a hint that says " +
				"what to change; no number is returned in that case. Always pass warnings on to the user. " +
				DISCLAIMER,
			inputSchema: {
				calculation_id: z.string().describe("Id from search_calculations, for example 'mechanical/B-02-long'."),
				inputs: z
					.record(z.string(), z.unknown())
					.describe(
						'Input values by name, for example {"nominal_diameter": {"value": 12, "unit": "mm"}, "nut_factor": 0.2}.',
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
			toolResult(
				await callEngine(
					env,
					"run_calculation",
					compact({ calculation_id, inputs, output_units, calculation_version }),
				),
			),
	);

	server.registerTool(
		"convert_units",
		{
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
			toolResult(await callEngine(env, "convert_units", { value, from_unit, to_unit })),
	);

	server.registerTool(
		"ping",
		{
			description: "Check that the CalcBasis gateway and calculation engine are reachable. Returns versions.",
		},
		async () => {
			const engine = await callEngine(env, "ping");
			return toolResult({
				status: engine.status,
				gateway_version: SERVER_VERSION,
				environment: env.ENVIRONMENT ?? "unknown",
				engine,
			});
		},
	);

	return server;
}

const INFO = {
	name: "CalcBasis",
	description:
		"Auditable engineering calculations for AI agents: enforced units, applicability checks, method sources and verification cases.",
	mcp_endpoint: "/mcp",
	transport: "MCP Streamable HTTP",
	source: "https://github.com/calcbasis/calcbasis",
	license: "AGPL-3.0-or-later",
	disclaimer: DISCLAIMER,
};

export default {
	async fetch(request: Request, env: GatewayEnv, ctx: ExecutionContext): Promise<Response> {
		const url = new URL(request.url);

		if (url.pathname === "/mcp") {
			const handler = createMcpHandler(() => createServer(env), { route: "/mcp" });
			return handler(request, env, ctx);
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
			return Response.json({ ...INFO, version: SERVER_VERSION });
		}

		return Response.json({ error: "not_found", mcp_endpoint: "/mcp" }, { status: 404 });
	},
} satisfies ExportedHandler<GatewayEnv>;
