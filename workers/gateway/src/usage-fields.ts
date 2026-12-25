/**
 * What one tool call leaves in the usage statistics (usage.ts writes it). This file has no imports, so
 * that scripts/usage_test.mjs can run it in plain Node.
 *
 * Two kinds of text end up in a data point:
 *   - text this service produced (tool name, error code, ids of calculations it knows, names of its own
 *     inputs, checks and warnings): written as it is, after a pattern check;
 *   - text the caller typed (search text and filters, an id the engine does not know, unit names): cut
 *     to a short length, and email addresses, links and long digit runs are replaced first, because a
 *     search is meant to name an engineering problem, not a person.
 * Never part of a data point: input values, results, report text, network addresses.
 *
 * Requests to the MCP endpoint that are not tool calls (connecting, listing the tools) leave a data
 * point too, with "mcp:" and the method in place of the tool name, so that tool names and these never
 * mix: `blob1 NOT LIKE 'mcp:%'` selects tool calls.
 *
 * Columns (docs/operations.md has the queries). Text columns are "" and number columns -1 when they do
 * not apply to the tool.
 *   index1  tool
 *   blob1   tool, or "mcp:<method>" for a request that is not a tool call
 *   blob2   calculation id the engine knows
 *   blob3   ok | error | limited blob4   error code
 *   blob5   client product name  blob6   country code          blob7  environment
 *   blob8   search text          blob9   search filter: group  blob10 search filter: standard
 *   blob11  ids of the first results of a search, best first
 *   blob12  standards named in a search that no calculation covers
 *   blob13  calculation id that was asked for and does not exist
 *   blob14  what was wrong with the inputs of a refused run (names only, never values)
 *   blob15  warning codes of a successful run
 *   blob16  depends on the tool: unit conversion as "from>to"; category of a problem report; for
 *           "mcp:initialize" the name and version the client gives for itself
 *   blob17  MCP protocol revision of the request
 *   blob18  client version
 *   blob19  visitor id: the caller's address hashed with a random value that is replaced every UTC day,
 *           so it tells callers apart within one day and means nothing afterwards
 *   blob20  source: "team" for the project's own traffic (TEAM_KEY), "tester" for the owner's test agent
 *           (TESTER_KEY), "ref:<name>" when the endpoint URL carried ?ref=<name>, else ""
 *   double1 duration in ms       double2 number of search results returned
 *   double3 strong matches of a search        double4 all matches of a search
 *   double5 offset of a search (0 = first page)
 *   double6 defaults used by a successful run
 */

export type CallResult = { status: "ok" | "error"; [key: string]: unknown };

/** What the caller asked for, as far as the statistics may see it. Never input values. */
export interface Asked {
	query?: string;
	group?: string;
	standard?: string;
	offset?: number;
	fromUnit?: string;
	toUnit?: string;
	category?: string;
	/** What the client calls itself when it connects ("name/version"). */
	clientInfo?: string;
}

export interface CallFacts {
	tool: string;
	requestedId: unknown;
	result: CallResult;
	limited: boolean;
	durationMs: number;
	/** Product name of the caller, already reduced by usage.ts ("claude-code", "selftest", "unknown"). */
	client: string;
	/** "team", "tester", "ref:<name>" or "" (usage.ts decides; checked again here). */
	source?: string;
	userAgent: string;
	/** Visitor id of the day (usage.ts), or "" when it could not be made. */
	visitor?: string;
	protocol: string;
	country: unknown;
	environment: string;
	asked?: Asked;
}

export interface DataPoint {
	indexes: string[];
	blobs: string[];
	doubles: number[];
}

export const MAX_SEARCH_TEXT = 200;
const MAX_FILTER = 60;
const MAX_LIST = 300;

const CALCULATION_ID = /^[a-z][a-z0-9-]{0,30}\/[A-Za-z0-9][A-Za-z0-9.-]{0,30}$/;
const ERROR_CODE = /^[a-z][a-z0-9_]{0,40}$/;
const NAME = /^[A-Za-z][A-Za-z0-9_.-]{0,60}$/;
const UNIT = /^[\p{L}\p{N} .*\/^%°·()+-]{1,40}$/u;
const VISITOR = /^[0-9a-f]{16}$/;
const SOURCE = /^(team|tester|ref:[a-z0-9][a-z0-9._-]{0,39})$/;
const PROTOCOL = /^\d{4}-\d{2}-\d{2}$/;
const CLIENT_VERSION = /^[A-Za-z][A-Za-z0-9_.-]{0,30}\/([0-9][0-9A-Za-z.+-]{0,19})/;

/**
 * Text the caller typed, made safe to keep: one line, no email addresses, links or long digit runs
 * (telephone, account and identity numbers), at most `max` characters.
 */
export function cleanText(text: unknown, max: number): string {
	if (typeof text !== "string") return "";
	const oneLine = text
		// Look at a bounded piece only: the rest would be cut anyway.
		.slice(0, max * 8)
		.replace(/[\u0000-\u001f\u007f-\u009f\u2028\u2029]+/g, " ")
		.replace(/[A-Za-z][A-Za-z0-9+.-]*:\/\/\S+/g, "[link]")
		.replace(/\bwww\.\S+/gi, "[link]")
		.replace(/[^\s@]+@[^\s@]+\.[^\s@]+/g, "[email]")
		.replace(/\d{7,}/g, "[number]")
		.replace(/\s+/g, " ")
		.trim();
	const characters = Array.from(oneLine);
	return characters.length > max ? `${characters.slice(0, max - 1).join("")}…` : oneLine;
}

function strings(value: unknown): string[] {
	return Array.isArray(value) ? value.filter((item): item is string => typeof item === "string") : [];
}

/** Join until the column is full; a list that does not fit ends with "…". */
function joined(items: string[], separator = ","): string {
	let text = "";
	for (const item of items) {
		const next = text ? text + separator + item : item;
		if (next.length > MAX_LIST) return `${text}${separator}…`;
		text = next;
	}
	return text;
}

type ErrorBody = { code?: unknown; details?: Record<string, unknown> };

/**
 * Which inputs a refused run stumbled over: "missing:a,b unknown:c invalid:d outside:e". Names of inputs
 * and checks only. A name the caller made up ("unknown") is kept only if it looks like a name.
 */
function inputTrouble(error: ErrorBody | undefined): string {
	if (!error || typeof error.details !== "object" || error.details === null) return "";
	const found: Record<string, Set<string>> = { missing: new Set(), unknown: new Set(), invalid: new Set(), outside: new Set() };
	const keep = (kind: string, name: unknown) => {
		if (typeof name === "string" && NAME.test(name)) found[kind].add(name);
	};
	const read = (details: Record<string, unknown>) => {
		for (const name of strings(details.missing)) keep("missing", name);
		for (const name of strings(details.unknown)) keep("unknown", name);
		if (!("missing" in details) && !("unknown" in details)) keep("invalid", details.param);
		if (Array.isArray(details.violations)) {
			for (const violation of details.violations as Array<Record<string, unknown>>) {
				keep("outside", violation?.param ?? violation?.check);
			}
		}
	};
	read(error.details);
	if (Array.isArray(error.details.problems)) {
		for (const problem of error.details.problems as ErrorBody[]) {
			if (problem && typeof problem.details === "object" && problem.details !== null) read(problem.details);
		}
	}
	return joined(
		Object.entries(found)
			.filter(([, names]) => names.size > 0)
			.map(([kind, names]) => `${kind}:${joined([...names].slice(0, 12))}`),
		" ",
	);
}

function count(value: unknown): number {
	return typeof value === "number" && Number.isFinite(value) && value >= 0 ? value : -1;
}

export function dataPoint(facts: CallFacts): DataPoint {
	const { tool, result, asked = {} } = facts;
	const ok = result.status === "ok";
	const error = ok ? undefined : (result.error as ErrorBody | undefined);
	const code = typeof error?.code === "string" && ERROR_CODE.test(error.code) ? error.code : "";
	const wellFormedId = typeof facts.requestedId === "string" && CALCULATION_ID.test(facts.requestedId);
	const unknownId = code === "unknown_calculation";
	const search = tool === "search_calculations";
	const run = tool === "run_calculation";

	const results = search && ok && Array.isArray(result.calculations) ? (result.calculations as Array<{ id?: unknown }>) : null;
	const topIds = results
		? results
				.map((entry) => entry?.id)
				.filter((id): id is string => typeof id === "string" && CALCULATION_ID.test(id))
				.slice(0, 5)
		: [];
	const warnings = run && ok && Array.isArray(result.warnings) ? (result.warnings as Array<{ code?: unknown }>) : [];
	const warningCodes = [...new Set(warnings.map((w) => w?.code).filter((c): c is string => typeof c === "string" && NAME.test(c)))];
	const fromUnit = typeof asked.fromUnit === "string" && UNIT.test(asked.fromUnit) ? asked.fromUnit.trim() : "";
	const toUnit = typeof asked.toUnit === "string" && UNIT.test(asked.toUnit) ? asked.toUnit.trim() : "";

	return {
		indexes: [tool],
		blobs: [
			tool,
			wellFormedId && !unknownId ? (facts.requestedId as string) : "",
			facts.limited ? "limited" : ok ? "ok" : "error",
			code,
			facts.client,
			typeof facts.country === "string" && /^[A-Z0-9]{2}$/.test(facts.country) ? facts.country : "",
			facts.environment,
			search ? cleanText(asked.query, MAX_SEARCH_TEXT) : "",
			search ? cleanText(asked.group, MAX_FILTER) : "",
			search ? cleanText(asked.standard, MAX_FILTER) : "",
			joined(topIds),
			search && ok ? joined(strings(result.standards_not_found).map((s) => cleanText(s, MAX_FILTER))) : "",
			wellFormedId && unknownId ? (facts.requestedId as string) : "",
			run && !ok ? inputTrouble(error) : "",
			joined(warningCodes),
			tool === "convert_units"
				? fromUnit && toUnit
					? `${fromUnit}>${toUnit}`
					: ""
				: tool === "report_issue"
					? typeof asked.category === "string" && ERROR_CODE.test(asked.category)
						? asked.category
						: ""
					: tool === "mcp:initialize"
						? cleanText(asked.clientInfo, MAX_FILTER)
						: "",
			PROTOCOL.test(facts.protocol) ? facts.protocol : "",
			facts.client === "selftest" ? "" : (facts.userAgent.match(CLIENT_VERSION)?.[1] ?? ""),
			typeof facts.visitor === "string" && VISITOR.test(facts.visitor) ? facts.visitor : "",
			typeof facts.source === "string" && SOURCE.test(facts.source) ? facts.source : "",
		],
		doubles: [
			facts.durationMs,
			results ? results.length : -1,
			search && ok ? count(result.strong_matches) : -1,
			search && ok ? count(result.total_matches) : -1,
			search ? count(asked.offset ?? 0) : -1,
			run && ok && Array.isArray(result.defaults_used) ? result.defaults_used.length : -1,
		],
	};
}

/** Methods of the protocol that are recorded by name; anything else is "other". Tool calls are not listed: they have their own data point. */
const METHODS = new Set([
	"initialize",
	"server/discover",
	"ping",
	"tools/list",
	"prompts/list",
	"prompts/get",
	"resources/list",
	"resources/read",
	"resources/templates/list",
	"completion/complete",
	"logging/setLevel",
]);

export interface RequestSeen {
	/** Goes into the tool column: "mcp:initialize", "mcp:tools/list", "mcp:get", ... */
	name: string;
	clientInfo?: string;
}

/**
 * What a request to the MCP endpoint was, as far as it is not a tool call: one entry per protocol
 * message that asks for something. Tool calls, notifications and replies leave nothing here.
 */
export function requestsSeen(httpMethod: string, body: string | null): RequestSeen[] {
	if (httpMethod !== "POST") return [{ name: httpMethod === "GET" ? "mcp:get" : httpMethod === "DELETE" ? "mcp:delete" : "mcp:other" }];
	if (body === null) return [{ name: "mcp:other" }];
	let parsed: unknown;
	try {
		parsed = JSON.parse(body);
	} catch {
		return [{ name: "mcp:invalid" }];
	}
	const messages = Array.isArray(parsed) ? parsed.slice(0, 8) : [parsed];
	const seen: RequestSeen[] = [];
	for (const message of messages) {
		if (typeof message !== "object" || message === null) {
			seen.push({ name: "mcp:invalid" });
			continue;
		}
		const { method, params } = message as { method?: unknown; params?: { clientInfo?: { name?: unknown; version?: unknown } } };
		if (typeof method !== "string") continue; // a reply to something the server asked
		if (method === "tools/call" || method.startsWith("notifications/")) continue;
		if (method !== "initialize") {
			seen.push({ name: METHODS.has(method) ? `mcp:${method}` : "mcp:other" });
			continue;
		}
		const info = params?.clientInfo;
		const name = typeof info?.name === "string" ? info.name : "";
		const version = typeof info?.version === "string" ? info.version : "";
		seen.push({ name: "mcp:initialize", clientInfo: name ? (version ? `${name}/${version}` : name) : undefined });
	}
	return seen;
}
