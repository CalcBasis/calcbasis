/**
 * Limits of the public beta, read from the gateway's configuration at build time so that the site
 * cannot state numbers that differ from the ones enforced (workers/gateway/wrangler.jsonc; the first
 * occurrence of each name is the production value).
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const config = readFileSync(join(process.cwd(), '../workers/gateway/wrangler.jsonc'), 'utf8');

function setting(pattern: RegExp, what: string): number {
  const value = Number(config.match(pattern)?.[1]);
  if (!Number.isFinite(value) || value <= 0) throw new Error(`workers/gateway/wrangler.jsonc: cannot read ${what}`);
  return value;
}

export const betaLimits = {
  runsPerAddress: setting(/"DAILY_RUNS_PER_ADDRESS":\s*"(\d+)"/, 'DAILY_RUNS_PER_ADDRESS'),
  callsPerAddress: setting(/"DAILY_CALLS_PER_ADDRESS":\s*"(\d+)"/, 'DAILY_CALLS_PER_ADDRESS'),
  callsPerMinute: setting(/"CALL_LIMITER"[^}]*"limit":\s*(\d+)/, 'the CALL_LIMITER limit'),
};
