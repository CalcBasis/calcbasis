/**
 * report_issue: file a problem report from an agent as a public GitHub issue.
 *
 * The engine validates the report and writes the issue text (calcbasis.issue_report); this file
 * only decides whether the issue may be filed (rate limit, daily cap, duplicates) and files it.
 * Without a GitHub token the tool still works: it returns a link that opens the pre-filled issue
 * form, for the user to submit.
 */

/** Workers Rate Limiting binding (approximate, per Cloudflare location). */
interface RateLimiter {
	limit(options: { key: string }): Promise<{ success: boolean }>;
}

export interface ReportEnv {
	/** Token that may create issues in the public repository. Optional. */
	GITHUB_ISSUES_TOKEN?: string;
	/** Override of the GitHub API address, for tests. */
	GITHUB_API_URL?: string;
	/** Reports per caller address per minute. Optional. */
	REPORT_LIMITER?: RateLimiter;
	ENVIRONMENT?: string;
}

/** What the engine returns for a valid report. */
interface PreparedReport {
	status: "ok";
	repository: string;
	title: string;
	body: string;
	labels: string[];
	fingerprint: string;
	inputs_attached: boolean;
	submit_url: string;
	submit_url_includes_body: boolean;
}

type Result = { status: "ok" | "error"; [key: string]: unknown };

/** At most this many issues are filed through the tool in any 24 hours, over all callers. */
const DAILY_CAP = 40;
const DAY_MS = 24 * 60 * 60 * 1000;

function manual(report: PreparedReport, reason: string): Record<string, unknown> {
	return {
		submitted: false,
		reason,
		submit_url: report.submit_url,
		next_step: report.submit_url_includes_body
			? "Give submit_url to the user: opening it shows the pre-filled issue, and they press Submit."
			: "Give submit_url to the user and ask them to paste issue_body into the form before pressing Submit.",
		issue_title: report.title,
		issue_body: report.body,
		inputs_attached: report.inputs_attached,
	};
}

async function github(env: ReportEnv, path: string, init: RequestInit = {}): Promise<Response> {
	const base = (env.GITHUB_API_URL ?? "https://api.github.com").replace(/\/$/, "");
	return fetch(`${base}${path}`, {
		...init,
		headers: {
			accept: "application/vnd.github+json",
			authorization: `Bearer ${env.GITHUB_ISSUES_TOKEN}`,
			"content-type": "application/json",
			"user-agent": "calcbasis-gateway",
			"x-github-api-version": "2022-11-28",
		},
	});
}

export async function reportLimited(env: ReportEnv, request: Request): Promise<Result | null> {
	if (!env.REPORT_LIMITER) return null;
	const caller = request.headers.get("cf-connecting-ip") ?? "unknown";
	const { success } = await env.REPORT_LIMITER.limit({ key: `report:${caller}` });
	if (success) return null;
	return {
		status: "error",
		error: {
			code: "rate_limited",
			message: "Too many reports from this address in the last minute.",
			hint: "Wait a minute and send the report once. Put several findings about one calculation in one report.",
		},
	};
}

export async function fileReport(env: ReportEnv, prepared: Result): Promise<Result> {
	if (prepared.status !== "ok" || typeof prepared.title !== "string" || typeof prepared.body !== "string") {
		return prepared; // refused by the engine, with a hint that says what to fix
	}
	const report = prepared as unknown as PreparedReport;

	if (!env.GITHUB_ISSUES_TOKEN) {
		return { status: "ok", ...manual(report, "This server is not set up to file issues itself.") };
	}

	try {
		// One listing answers two questions: is this report already open, and how many were filed today?
		const since = new Date(Date.now() - 30 * DAY_MS).toISOString();
		const label = encodeURIComponent(report.labels[0] ?? "agent-report");
		const listing = await github(
			env,
			`/repos/${report.repository}/issues?labels=${label}&state=all&since=${since}&per_page=100&sort=created&direction=desc`,
		);
		if (listing.ok) {
			const issues = (await listing.json()) as Array<{
				number: number;
				html_url: string;
				state: string;
				created_at: string;
				body?: string | null;
			}>;
			const marker = `fingerprint:${report.fingerprint} `;
			const same = issues.find((issue) => issue.state === "open" && (issue.body ?? "").includes(marker));
			if (same) {
				return {
					status: "ok",
					submitted: false,
					duplicate: true,
					issue_url: same.html_url,
					issue_number: same.number,
					next_step:
						"The same problem is already reported. Give the user this link; new evidence can be added there as a comment.",
				};
			}
			const today = issues.filter((issue) => Date.now() - Date.parse(issue.created_at) < DAY_MS).length;
			if (today >= DAILY_CAP) {
				return { status: "ok", ...manual(report, "The daily limit for reports filed by this server is reached.") };
			}
		}

		const created = await github(env, `/repos/${report.repository}/issues`, {
			method: "POST",
			body: JSON.stringify({ title: report.title, body: report.body, labels: report.labels }),
		});
		if (!created.ok) {
			console.error(`report_issue: GitHub answered ${created.status}`);
			return { status: "ok", ...manual(report, "The issue tracker did not accept the report from this server.") };
		}
		const issue = (await created.json()) as { number: number; html_url: string };
		return {
			status: "ok",
			submitted: true,
			issue_url: issue.html_url,
			issue_number: issue.number,
			inputs_attached: report.inputs_attached,
			next_step: "Give the user the issue link. Maintainers answer in the issue; the report is public.",
		};
	} catch (error) {
		console.error(`report_issue: ${error instanceof Error ? error.message : String(error)}`);
		return { status: "ok", ...manual(report, "The issue tracker could not be reached from this server.") };
	}
}
