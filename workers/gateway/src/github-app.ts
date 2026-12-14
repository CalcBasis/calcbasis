/**
 * Credentials for the GitHub API.
 *
 * Preferred: a GitHub App (GITHUB_APP_ID + GITHUB_APP_PRIVATE_KEY). Issues then appear under the
 * App's bot identity, and the gateway only ever holds a token that lasts an hour.
 * Fallback: a personal access token (GITHUB_ISSUES_TOKEN); issues appear under that account.
 */

export interface GitHubEnv {
	GITHUB_APP_ID?: string;
	/** PEM text as downloaded from GitHub (PKCS#1) or PKCS#8. Line breaks may be written as "\n". */
	GITHUB_APP_PRIVATE_KEY?: string;
	GITHUB_ISSUES_TOKEN?: string;
	/** Override of the GitHub API address, for tests. */
	GITHUB_API_URL?: string;
}

export function githubConfigured(env: GitHubEnv): boolean {
	return Boolean((env.GITHUB_APP_ID && env.GITHUB_APP_PRIVATE_KEY) || env.GITHUB_ISSUES_TOKEN);
}

function apiBase(env: GitHubEnv): string {
	return (env.GITHUB_API_URL ?? "https://api.github.com").replace(/\/$/, "");
}

function headers(token: string): Record<string, string> {
	return {
		accept: "application/vnd.github+json",
		authorization: `Bearer ${token}`,
		"content-type": "application/json",
		"user-agent": "calcbasis-gateway",
		"x-github-api-version": "2022-11-28",
	};
}

function base64url(data: ArrayBuffer | Uint8Array | string): string {
	const bytes = typeof data === "string" ? new TextEncoder().encode(data) : new Uint8Array(data);
	let binary = "";
	for (const byte of bytes) binary += String.fromCharCode(byte);
	return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

/** DER length octets. */
function derLength(length: number): number[] {
	if (length < 0x80) return [length];
	const octets: number[] = [];
	for (let rest = length; rest > 0; rest >>= 8) octets.unshift(rest & 0xff);
	return [0x80 | octets.length, ...octets];
}

/** Wrap an RSA private key in PKCS#1 form (what GitHub hands out) into PKCS#8 (what WebCrypto reads). */
function pkcs1ToPkcs8(pkcs1: Uint8Array): Uint8Array {
	const version = [0x02, 0x01, 0x00];
	// AlgorithmIdentifier: rsaEncryption (1.2.840.113549.1.1.1) with NULL parameters.
	const algorithm = [0x30, 0x0d, 0x06, 0x09, 0x2a, 0x86, 0x48, 0x86, 0xf7, 0x0d, 0x01, 0x01, 0x01, 0x05, 0x00];
	const key = [0x04, ...derLength(pkcs1.length), ...pkcs1];
	const content = [...version, ...algorithm, ...key];
	return new Uint8Array([0x30, ...derLength(content.length), ...content]);
}

async function importKey(pem: string): Promise<CryptoKey> {
	const text = pem.replace(/\\n/g, "\n");
	const pkcs1 = text.includes("BEGIN RSA PRIVATE KEY");
	const body = text.replace(/-----[A-Z ]+-----/g, "").replace(/\s+/g, "");
	const der = Uint8Array.from(atob(body), (char) => char.charCodeAt(0));
	return crypto.subtle.importKey(
		"pkcs8",
		pkcs1 ? pkcs1ToPkcs8(der) : der,
		{ name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" },
		false,
		["sign"],
	);
}

async function appJwt(env: GitHubEnv): Promise<string> {
	const now = Math.floor(Date.now() / 1000);
	const unsigned = `${base64url(JSON.stringify({ alg: "RS256", typ: "JWT" }))}.${base64url(
		// Issued a minute ago to allow for clock drift; valid for ten minutes at most.
		JSON.stringify({ iat: now - 60, exp: now + 9 * 60, iss: env.GITHUB_APP_ID }),
	)}`;
	const key = await importKey(env.GITHUB_APP_PRIVATE_KEY ?? "");
	const signature = await crypto.subtle.sign("RSASSA-PKCS1-v1_5", key, new TextEncoder().encode(unsigned));
	return `${unsigned}.${base64url(signature)}`;
}

// Installation tokens last an hour; keep one per repository while this instance lives.
const cached = new Map<string, { token: string; expires: number }>();

async function installationToken(env: GitHubEnv, repository: string): Promise<string> {
	const hit = cached.get(repository);
	if (hit && hit.expires - Date.now() > 5 * 60 * 1000) return hit.token;

	const jwt = await appJwt(env);
	const found = await fetch(`${apiBase(env)}/repos/${repository}/installation`, { headers: headers(jwt) });
	if (!found.ok) throw new Error(`GitHub App is not installed on ${repository} (HTTP ${found.status})`);
	const installation = (await found.json()) as { id: number };

	const issued = await fetch(`${apiBase(env)}/app/installations/${installation.id}/access_tokens`, {
		method: "POST",
		headers: headers(jwt),
		// Narrow the token to the one repository and the one permission this call needs.
		body: JSON.stringify({ repositories: [repository.split("/")[1]], permissions: { issues: "write" } }),
	});
	if (!issued.ok) throw new Error(`GitHub App token request failed (HTTP ${issued.status})`);
	const { token, expires_at } = (await issued.json()) as { token: string; expires_at: string };
	cached.set(repository, { token, expires: Date.parse(expires_at) });
	return token;
}

/** Call the GitHub REST API for one repository with whichever credential is configured. */
export async function github(env: GitHubEnv, repository: string, path: string, init: RequestInit = {}): Promise<Response> {
	const token =
		env.GITHUB_APP_ID && env.GITHUB_APP_PRIVATE_KEY
			? await installationToken(env, repository)
			: (env.GITHUB_ISSUES_TOKEN ?? "");
	return fetch(`${apiBase(env)}/repos/${repository}${path}`, { ...init, headers: headers(token) });
}
