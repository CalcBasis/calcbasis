/**
 * Limits of the anonymous public beta.
 *
 * There are no accounts yet, so callers are told apart by network address. Three layers, cheapest first:
 *
 *   1. a burst limit per address (Workers Rate Limiting binding, approximate, per Cloudflare location);
 *   2. a daily allowance per address: calculations run, and tool calls of any kind;
 *   3. a daily ceiling over all callers together, so that a flood cannot run up the hosting bill.
 *
 * The daily counters live in Durable Objects: one per address and one for the total. An object holds
 * nothing but numbers for the current UTC day and erases itself afterwards. The address is only the
 * object's name; it is not written to storage, logs or statistics.
 *
 * One more object ("visitor-salt") holds a random value for the current UTC day. The statistics use it
 * to turn an address into a visitor id that means nothing the next day (usage.ts).
 *
 * The deployment's own checks carry a secret that changes with every deployment; they skip layer 2.
 * So does the owner's test agent, with a secret of its own that stops working on a set date.
 *
 * If a counter cannot be reached the call is let through: a limit that is briefly not enforced is better
 * than a service that is down.
 *
 * Cost in latency: one round trip to the caller's own counter, which lives near the caller. The total
 * is counted after the answer has been sent (it may live far from the caller), so the ceiling takes
 * effect a few calls late; that is accurate enough for a ceiling on cost.
 */
import { DurableObject } from "cloudflare:workers";

/** Workers Rate Limiting binding. */
interface RateLimiter {
	limit(options: { key: string }): Promise<{ success: boolean }>;
}

export interface LimitsEnv {
	/** Requests of any kind per address per minute. Optional. */
	REQUEST_LIMITER?: RateLimiter;
	/** Tool calls per address per minute. Optional: without the binding there is no burst limit. */
	CALL_LIMITER?: RateLimiter;
	/** Daily counters. Optional: without the binding there are no daily limits (local development). */
	QUOTA?: DurableObjectNamespace<QuotaCounter>;
	DAILY_RUNS_PER_ADDRESS?: string;
	DAILY_CALLS_PER_ADDRESS?: string;
	DAILY_CALLS_TOTAL?: string;
	/** Secret of the deployment's own checks (see `selfTest`). Optional. */
	SELFTEST_KEY?: string;
	/** Secret of the owner's test agent (see `tester`). Optional. */
	TESTER_KEY?: string;
	/** Last UTC day (YYYY-MM-DD) on which TESTER_KEY is honoured. Without a valid date the key is ignored. */
	TESTER_KEY_EXPIRES?: string;
	/** Marks the project's own traffic in the statistics (see `team`). Optional. Grants nothing. */
	TEAM_KEY?: string;
}

/** Limits that apply when a deployment does not set its own. */
const DEFAULTS = { runsPerAddress: 100, callsPerAddress: 1000, callsTotal: 50000 };
/** Must match "simple.limit" of CALL_LIMITER in wrangler.jsonc; only used to describe the limit. */
const CALLS_PER_MINUTE = 120;

const DAY_MS = 24 * 60 * 60 * 1000;

export interface Limits {
	runsPerAddress: number;
	callsPerAddress: number;
	callsTotal: number;
}

function positive(text: string | undefined, fallback: number): number {
	const value = Number(text);
	return Number.isFinite(value) && value > 0 ? Math.floor(value) : fallback;
}

export function limitsOf(env: LimitsEnv): Limits {
	return {
		runsPerAddress: positive(env.DAILY_RUNS_PER_ADDRESS, DEFAULTS.runsPerAddress),
		callsPerAddress: positive(env.DAILY_CALLS_PER_ADDRESS, DEFAULTS.callsPerAddress),
		callsTotal: positive(env.DAILY_CALLS_TOTAL, DEFAULTS.callsTotal),
	};
}

/** The limits as callers are told about them (GET / and the ping tool). */
export function describeLimits(env: LimitsEnv): Record<string, unknown> {
	const limits = limitsOf(env);
	return {
		access: "Public beta: free, no sign-in. Limits apply per network address and may change.",
		calculations_per_address_per_day: limits.runsPerAddress,
		tool_calls_per_address_per_day: limits.callsPerAddress,
		tool_calls_per_address_per_minute: CALLS_PER_MINUTE,
		day_resets_at: "00:00 UTC",
		without_limits: "Run the engine yourself: https://github.com/calcbasis/calcbasis#run-it-locally-stdio",
	};
}

interface Take {
	allowed: boolean;
	/** The counter that is used up, when not allowed. */
	exhausted?: string;
	/** True when a counter has reached its limit, whether or not this call was still allowed. */
	full: boolean;
}

/**
 * Counters for one UTC day. `take` adds one to every named counter, unless one of them has reached
 * its limit; then nothing is added and the call is refused.
 */
export class QuotaCounter extends DurableObject {
	private day = "";
	private counts: Record<string, number> = {};
	private loaded = false;

	async take(day: string, limits: Record<string, number>): Promise<Take> {
		if (!this.loaded) {
			const stored = await this.ctx.storage.get<{ day: string; counts: Record<string, number> }>("state");
			if (stored) {
				this.day = stored.day;
				this.counts = stored.counts;
			}
			this.loaded = true;
		}
		if (day !== this.day) {
			this.day = day;
			this.counts = {};
			// Nothing is kept once the day is over.
			await this.ctx.storage.setAlarm(Date.parse(`${day}T00:00:00Z`) + DAY_MS + 60 * 60 * 1000);
		}
		for (const [name, limit] of Object.entries(limits)) {
			if ((this.counts[name] ?? 0) >= limit) return { allowed: false, exhausted: name, full: true };
		}
		for (const name of Object.keys(limits)) this.counts[name] = (this.counts[name] ?? 0) + 1;
		// The answer does not wait for the write to reach disk: losing the last few counts in a crash is harmless.
		void this.ctx.storage.put("state", { day: this.day, counts: this.counts }, { allowUnconfirmed: true });
		return { allowed: true, full: Object.entries(limits).some(([name, limit]) => this.counts[name] >= limit) };
	}

	/**
	 * The random value of one UTC day, made on first use. The value of the day before is overwritten, so
	 * the visitor ids of an earlier day can never be recomputed from an address.
	 */
	async salt(day: string): Promise<string> {
		const stored = await this.ctx.storage.get<{ day: string; salt: string }>("salt");
		if (stored?.day === day) return stored.salt;
		const salt = Array.from(crypto.getRandomValues(new Uint8Array(32)), (byte) => byte.toString(16).padStart(2, "0")).join("");
		await this.ctx.storage.put("salt", { day, salt });
		if (day > this.day) this.day = day;
		await this.ctx.storage.setAlarm(Date.parse(`${day}T00:00:00Z`) + DAY_MS + 60 * 60 * 1000);
		return salt;
	}

	async alarm(): Promise<void> {
		const today = new Date().toISOString().slice(0, 10);
		if (!this.day) {
			// The object was restarted since it was last used: its day is in storage only.
			const [state, salt] = await Promise.all([
				this.ctx.storage.get<{ day: string }>("state"),
				this.ctx.storage.get<{ day: string }>("salt"),
			]);
			this.day = [state?.day ?? "", salt?.day ?? ""].sort().pop() ?? "";
		}
		if (this.day && this.day >= today) {
			// Still in use (the alarm of an earlier day fired late): look again after this day.
			await this.ctx.storage.setAlarm(Date.parse(`${this.day}T00:00:00Z`) + DAY_MS + 60 * 60 * 1000);
			return;
		}
		this.day = "";
		this.counts = {};
		this.loaded = false;
		await this.ctx.storage.deleteAll();
	}
}

/**
 * Key that stands for the caller. IPv6 callers are grouped by /64, because one subscriber usually
 * holds a whole /64 and could otherwise use a fresh address for every call.
 */
export function callerKey(request: Request): string {
	const address = request.headers.get("cf-connecting-ip") ?? "unknown";
	if (!address.includes(":")) return address;
	const [head, tail = ""] = address.split("::");
	const left = head ? head.split(":") : [];
	const right = tail ? tail.split(":") : [];
	const groups = address.includes("::")
		? [...left, ...Array(Math.max(0, 8 - left.length - right.length)).fill("0"), ...right]
		: left;
	return `${groups.slice(0, 4).join(":")}::/64`;
}

/** Header by which the deployment's own checks identify themselves. */
export const SELFTEST_HEADER = "x-calcbasis-selftest";

/**
 * True for a call from the deployment's own checks (.github/workflows/deploy.yml). Each deployment
 * sets a fresh random SELFTEST_KEY and sends it with its smoke test and latency run, so that these do
 * not use up the daily allowance of the address they happen to come from (several deployments a day
 * can come from one address). Such calls still count towards the burst limits and the total.
 */
export function selfTest(env: LimitsEnv, request: Request): boolean {
	return sameSecret(env.SELFTEST_KEY, request.headers.get(SELFTEST_HEADER));
}

/** True when a secret of at least 32 characters is configured and `given` equals it (constant time). */
function sameSecret(key: string | undefined, given: string | null): boolean {
	if (!key || key.length < 32 || !given || given.length !== key.length) return false;
	let difference = 0;
	for (let i = 0; i < key.length; i++) difference |= key.charCodeAt(i) ^ given.charCodeAt(i);
	return difference === 0;
}

/** Header by which the owner's test agent identifies itself; `Authorization: Bearer <key>` works too. */
export const TESTER_HEADER = "x-calcbasis-tester";

/**
 * True for a call from the owner's test agent: it sends TESTER_KEY, and today (UTC) is not after
 * TESTER_KEY_EXPIRES. Such calls skip the daily allowance per address, because a long test run uses
 * more than one caller's share; they still count towards the burst limits and the total. The key is a
 * Worker secret set at deployment from the repository secret of the same name. Without the secret, or
 * without a valid expiry date, nothing is exempt.
 */
export function tester(env: LimitsEnv, request: Request, now = new Date()): boolean {
	const expires = env.TESTER_KEY_EXPIRES ?? "";
	if (!/^\d{4}-\d{2}-\d{2}$/.test(expires) || now.toISOString().slice(0, 10) > expires) return false;
	const bearer = (request.headers.get("authorization") ?? "").match(/^Bearer\s+(\S+)$/i)?.[1] ?? null;
	return sameSecret(env.TESTER_KEY, request.headers.get(TESTER_HEADER)) || sameSecret(env.TESTER_KEY, bearer);
}

/** The UTC day on which this isolate learned that the total for the day is used up. */
let totalFullOn = "";

/**
 * First gate, for every request to the MCP endpoint, before anything is parsed: connecting, listing
 * tools and malformed requests never reach the counters above, so they are capped here. Returns the
 * response to send when the address is over the limit, otherwise null.
 */
export async function tooManyRequests(env: LimitsEnv, request: Request): Promise<Response | null> {
	if (!env.REQUEST_LIMITER) return null;
	try {
		const { success } = await env.REQUEST_LIMITER.limit({ key: `request:${callerKey(request)}` });
		if (success) return null;
	} catch (error) {
		console.error(`limits: request limit not enforced: ${error instanceof Error ? error.message : String(error)}`);
		return null;
	}
	return Response.json(
		{
			jsonrpc: "2.0",
			id: null,
			error: { code: -32000, message: "Too many requests from this network address. Wait a minute, then continue." },
		},
		{ status: 429, headers: { "retry-after": "60", "cache-control": "no-store" } },
	);
}

type Refusal = { status: "error"; error: Record<string, unknown> };

function refusal(message: string, hint: string, extra: Record<string, unknown> = {}): Refusal {
	return { status: "error", error: { code: "rate_limited", message, hint, ...extra } };
}

const SELF_HOST = "To work without limits, run the engine yourself: https://github.com/calcbasis/calcbasis#run-it-locally-stdio";

/**
 * Decide whether a tool call may go ahead. Returns null to go ahead, or the error to give the caller.
 * `isRun` marks calls that run a calculation; they also count against the daily calculation allowance.
 */
export async function admit(
	env: LimitsEnv,
	request: Request,
	isRun: boolean,
	background: (work: Promise<unknown>) => void,
): Promise<Refusal | null> {
	const caller = callerKey(request);
	try {
		if (env.CALL_LIMITER) {
			const { success } = await env.CALL_LIMITER.limit({ key: `call:${caller}` });
			if (!success) {
				return refusal(
					`More than ${CALLS_PER_MINUTE} tool calls from this network address in a minute.`,
					"Wait a minute, then continue. Do not retry in a loop.",
					{ retry_after_seconds: 60 },
				);
			}
		}
		if (!env.QUOTA) return null;

		const limits = limitsOf(env);
		const now = new Date();
		const day = now.toISOString().slice(0, 10);
		const resetsAt = new Date(Date.parse(`${day}T00:00:00Z`) + DAY_MS).toISOString();
		const retryAfter = Math.ceil((Date.parse(resetsAt) - now.getTime()) / 1000);

		const own =
			selfTest(env, request) || tester(env, request, now)
				? { allowed: true, full: false }
			: await env.QUOTA.get(env.QUOTA.idFromName(`address:${caller}`)).take(day, {
					...(isRun ? { runs: limits.runsPerAddress } : {}),
					calls: limits.callsPerAddress,
				});
		if (!own.allowed) {
			const runs = own.exhausted === "runs";
			return refusal(
				runs
					? `The public beta allows ${limits.runsPerAddress} calculations a day from one network address, and this address has used them.`
					: `The public beta allows ${limits.callsPerAddress} tool calls a day from one network address, and this address has used them.`,
				`Tell the user that the daily allowance of the free beta is used up and when it resets. Do not retry before then, ` +
					`and do not replace the calculation with a guess. ${SELF_HOST}`,
				{ resets_at: resetsAt, retry_after_seconds: retryAfter },
			);
		}

		if (totalFullOn === day) {
			return refusal(
				"The public beta has reached its capacity for today, over all users.",
				`Tell the user that the free beta is at capacity until the reset time. Do not replace the calculation with a guess. ${SELF_HOST}`,
				{ resets_at: resetsAt, retry_after_seconds: retryAfter },
			);
		}
		const total = env.QUOTA.get(env.QUOTA.idFromName("total"));
		background(
			total
				.take(day, { calls: limits.callsTotal })
				.then((all) => {
					if (all.full) totalFullOn = day;
				})
				.catch((error) => console.error(`limits: total not counted: ${error instanceof Error ? error.message : String(error)}`)),
		);
		return null;
	} catch (error) {
		console.error(`limits: not enforced for this call: ${error instanceof Error ? error.message : String(error)}`);
		return null;
	}
}

/** Header that marks a request as the project's own; the query parameter `team` on the MCP URL works too. */
export const TEAM_HEADER = "x-calcbasis-team";

/**
 * True for a request from the project's own people and agents: it carries TEAM_KEY, as the `team`
 * query parameter of the endpoint URL (for clients such as the claude.ai connector, which cannot add
 * headers) or as the x-calcbasis-team header. It only labels the request in the usage statistics, so
 * that the project's own checks can be told from outside use; it skips no limit.
 */
export function team(env: LimitsEnv, request: Request): boolean {
	let fromUrl: string | null = null;
	try {
		fromUrl = new URL(request.url).searchParams.get("team");
	} catch {
		fromUrl = null;
	}
	return sameSecret(env.TEAM_KEY, request.headers.get(TEAM_HEADER)) || sameSecret(env.TEAM_KEY, fromUrl);
}

/**
 * Where a caller found the service, from the `ref` query parameter of the endpoint URL
 * (https://mcp.calcbasis.com/mcp?ref=glama). Directory listings carry their own value. Lower-case
 * letters, digits, ".", "_" and "-" only, at most 40 characters; anything else is "".
 */
export function referral(request: Request): string {
	try {
		const ref = (new URL(request.url).searchParams.get("ref") ?? "").trim().toLowerCase();
		return /^[a-z0-9][a-z0-9._-]{0,39}$/.test(ref) ? ref : "";
	} catch {
		return "";
	}
}
