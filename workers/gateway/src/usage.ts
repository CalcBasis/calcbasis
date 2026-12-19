/**
 * Anonymous usage statistics: which tools and calculations are called, what people search for, how
 * often calls fail and why, and how long they take. One data point per tool call, written to Workers
 * Analytics Engine. usage-fields.ts decides what goes into a data point and lists the columns.
 *
 * What is NOT recorded: input values, results, report text, network addresses.
 */
import { type LimitsEnv, selfTest, tester } from "./limits";
import { type Asked, type CallResult, dataPoint } from "./usage-fields";

interface AnalyticsDataset {
	writeDataPoint(point: { indexes?: string[]; blobs?: string[]; doubles?: number[] }): void;
}

export interface UsageEnv extends LimitsEnv {
	/** Optional: without the binding nothing is recorded. */
	USAGE?: AnalyticsDataset;
	ENVIRONMENT?: string;
}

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
	result: CallResult,
	startedAt: number,
	limited: boolean,
	asked?: Asked,
): void {
	if (!env.USAGE) return;
	try {
		env.USAGE.writeDataPoint(
			dataPoint({
				tool,
				requestedId,
				result,
				limited,
				durationMs: Date.now() - startedAt,
				client: clientOf(env, request),
				ownTester: !selfTest(env, request) && tester(env, request),
				userAgent: request.headers.get("user-agent") ?? "",
				protocol: request.headers.get("mcp-protocol-version") ?? "",
				country: (request as Request & { cf?: { country?: unknown } }).cf?.country,
				environment: env.ENVIRONMENT ?? "unknown",
				asked,
			}),
		);
	} catch (error) {
		console.error(`usage: not recorded: ${error instanceof Error ? error.message : String(error)}`);
	}
}
