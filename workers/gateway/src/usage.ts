/**
 * Anonymous usage statistics: which tools and calculations are called, how often they fail, and how long
 * they take. One data point per tool call, written to Workers Analytics Engine.
 *
 * What is NOT recorded: inputs, results, search text, report text, network addresses, or anything else
 * that the caller typed. Every text field below is either produced by this service (tool name, error
 * code) or checked against a strict pattern before it is written (calculation id, client name).
 *
 * Columns of the dataset (docs/operations.md has the queries):
 *   index1  tool
 *   blob1   tool            blob2  calculation id, or ""      blob3  outcome: ok | error | limited
 *   blob4   error code      blob5  client (product name of the User-Agent, no version; "selftest" for our own checks)
 *   blob6   country code    blob7  environment
 *   double1 duration in ms  double2 number of search results (search_calculations only, else -1)
 */
import { type LimitsEnv, selfTest } from "./limits";

interface AnalyticsDataset {
	writeDataPoint(point: { indexes?: string[]; blobs?: string[]; doubles?: number[] }): void;
}

export interface UsageEnv extends LimitsEnv {
	/** Optional: without the binding nothing is recorded. */
	USAGE?: AnalyticsDataset;
	ENVIRONMENT?: string;
}

type Result = { status: "ok" | "error"; [key: string]: unknown };

const CALCULATION_ID = /^[a-z][a-z0-9-]{0,30}\/[A-Za-z0-9][A-Za-z0-9.-]{0,30}$/;
const ERROR_CODE = /^[a-z][a-z0-9_]{0,40}$/;
const CLIENT = /^[A-Za-z][A-Za-z0-9_.-]{0,30}/;

/**
 * Product name of the calling program, for example "claude-code" or "node". Never the full header.
 * The deployment's own checks are recorded as "selftest", so that statistics can leave them out.
 */
function clientOf(env: UsageEnv, request: Request): string {
	if (selfTest(env, request)) return "selftest";
	const product = (request.headers.get("user-agent") ?? "").match(CLIENT)?.[0];
	return product ? product.toLowerCase() : "unknown";
}

export function recordCall(
	env: UsageEnv,
	request: Request,
	tool: string,
	requestedId: unknown,
	result: Result,
	startedAt: number,
	limited: boolean,
): void {
	if (!env.USAGE) return;
	try {
		const error = result.status === "ok" ? undefined : (result.error as { code?: unknown } | undefined);
		const code = typeof error?.code === "string" && ERROR_CODE.test(error.code) ? error.code : "";
		// An id that the engine does not know is the caller's text, not ours: leave it out.
		const known = typeof requestedId === "string" && CALCULATION_ID.test(requestedId) && code !== "unknown_calculation";
		const found = tool === "search_calculations" && Array.isArray(result.calculations) ? result.calculations.length : -1;
		const country = (request as Request & { cf?: { country?: unknown } }).cf?.country;
		env.USAGE.writeDataPoint({
			indexes: [tool],
			blobs: [
				tool,
				known ? (requestedId as string) : "",
				limited ? "limited" : result.status === "ok" ? "ok" : "error",
				code,
				clientOf(env, request),
				typeof country === "string" && /^[A-Z0-9]{2}$/.test(country) ? country : "",
				env.ENVIRONMENT ?? "unknown",
			],
			doubles: [Date.now() - startedAt, found],
		});
	} catch (error) {
		console.error(`usage: not recorded: ${error instanceof Error ? error.message : String(error)}`);
	}
}
