/**
 * Anonymous usage statistics: which tools and calculations are called, what people search for, how
 * often calls fail and why, and how long they take. One data point per tool call, written to Workers
 * Analytics Engine. usage-fields.ts decides what goes into a data point and lists the columns.
 *
 * What is NOT recorded: input values, results, report text, network addresses. A caller is told apart
 * from others by a visitor id that only holds for one day (see `visitorOf`).
 */
import { type LimitsEnv, callerKey, referral, selfTest, team, tester } from "./limits";
import { type Asked, type CallResult, dataPoint, requestsSeen } from "./usage-fields";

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

/** The random value of the day, kept for the life of this isolate so that most calls need no round trip. */
let saltOfDay: { day: string; salt: Promise<string> } | null = null;

/**
 * Visitor id: the caller's address (IPv6 by /64) hashed together with a random value that is replaced
 * every UTC day. The same caller has the same id for one day, which is what counting visitors and
 * following search -> describe -> run needs; the next day the id is different and the old random value
 * is gone, so an id cannot be turned back into an address or followed across days. "" if it cannot be made.
 */
async function visitorOf(env: UsageEnv, request: Request): Promise<string> {
	try {
		if (!env.QUOTA) return "";
		const caller = callerKey(request);
		if (caller === "unknown") return "";
		const day = new Date().toISOString().slice(0, 10);
		if (saltOfDay?.day !== day) {
			const salt = env.QUOTA.get(env.QUOTA.idFromName("visitor-salt")).salt(day);
			saltOfDay = { day, salt };
			salt.catch(() => {
				if (saltOfDay?.salt === salt) saltOfDay = null;
			});
		}
		const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${await saltOfDay.salt}\n${caller}`));
		return Array.from(new Uint8Array(digest).slice(0, 8), (byte) => byte.toString(16).padStart(2, "0")).join("");
	} catch (error) {
		console.error(`usage: no visitor id: ${error instanceof Error ? error.message : String(error)}`);
		return "";
	}
}

/** Column "source": our own traffic first, then the directory or page the caller came from. */
function sourceOf(env: UsageEnv, request: Request): string {
	if (selfTest(env, request)) return "";
	if (team(env, request)) return "team";
	if (tester(env, request)) return "tester";
	const ref = referral(request);
	return ref ? `ref:${ref}` : "";
}

/** Record one tool call. Resolves when the data point is written; never rejects. Run it with waitUntil. */
export async function recordCall(
	env: UsageEnv,
	request: Request,
	tool: string,
	requestedId: unknown,
	result: CallResult,
	startedAt: number,
	limited: boolean,
	asked?: Asked,
): Promise<void> {
	if (!env.USAGE) return;
	const durationMs = Date.now() - startedAt;
	try {
		env.USAGE.writeDataPoint(
			dataPoint({
				tool,
				requestedId,
				result,
				limited,
				durationMs,
				client: clientOf(env, request),
				source: sourceOf(env, request),
				userAgent: request.headers.get("user-agent") ?? "",
				visitor: await visitorOf(env, request),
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

/**
 * Record what a request to the MCP endpoint was when it is not a tool call: connecting, listing the
 * tools, an old-style GET. `body` is the request body as text, or null if it was not read.
 */
export async function recordRequest(
	env: UsageEnv,
	request: Request,
	body: string | null,
	status: number,
	startedAt: number,
): Promise<void> {
	if (!env.USAGE) return;
	const failed = status >= 400;
	for (const seen of requestsSeen(request.method, body)) {
		await recordCall(
			env,
			request,
			seen.name,
			undefined,
			failed ? { status: "error", error: { code: `http_${status}` } } : { status: "ok" },
			startedAt,
			false,
			{ clientInfo: seen.clientInfo },
		);
	}
}
