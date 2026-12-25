# Operating the hosted service

How the public MCP endpoint is limited, what it records, and what to do when something goes wrong.
Deployment itself is in [deploy.md](deploy.md).

## Limits of the public beta

The beta has no sign-in, so callers are told apart by network address (`workers/gateway/src/limits.ts`).

| Limit | Value | Where it is set |
| --- | --- | --- |
| Calculations (`run_calculation`) per address per day | 100 | `DAILY_RUNS_PER_ADDRESS` in `workers/gateway/wrangler.jsonc` |
| Tool calls of any kind per address per day | 1000 | `DAILY_CALLS_PER_ADDRESS` |
| Tool calls per day, all callers together | 50 000 | `DAILY_CALLS_TOTAL` |
| Tool calls per address per minute (approximate) | 120 | `CALL_LIMITER` binding (and `CALLS_PER_MINUTE` in `limits.ts`) |
| Requests of any kind to `/mcp` per address per minute (approximate) | 300 | `REQUEST_LIMITER` binding; answered with HTTP 429 |
| Problem reports | 3 a minute per address, 40 a day in total | `REPORT_LIMITER`, `workers/gateway/src/report.ts` |

- A day is a UTC day. IPv6 callers are counted by /64.
- A refused call returns a tool error with code `rate_limited`, the reset time and a hint that tells the
  agent to inform the user and not to guess the number instead. It does not reach the engine.
- The daily counters are Durable Objects (`QuotaCounter`): one per address and one named `total`. Each
  holds only numbers for the current day and deletes its storage after the day. The address is the
  object's name and is stored nowhere else.
- If a counter cannot be reached, the call is let through.
- The total is counted after the answer is sent, so the ceiling takes effect a few calls late.
- The checks that a deployment runs against the live service skip the allowance per address (they send
  the deployment's `SELFTEST_KEY`); they still count towards the total and the limits per minute.
- The owner's test agent can skip the allowance per address too. Add a repository secret `TESTER_KEY`
  (Settings, Secrets and variables, Actions): any random text of 32 characters or more, for example the
  output of `openssl rand -hex 32`. The next deployment copies it to the gateway. The agent then sends
  the header `x-calcbasis-tester: <key>` (or `Authorization: Bearer <key>`) with its requests. The key
  works up to and including the day in `TESTER_KEY_EXPIRES` in `workers/gateway/wrangler.jsonc`
  (2027-01-16); to extend it, change the date and merge. Calls with the key still count towards the
  total and the limits per minute. To stop it early, set `TESTER_KEY_EXPIRES` to a past date and merge.
- The project's own traffic is labelled `team` in the statistics. Add a repository secret `TEAM_KEY`
  (32 characters or more); the next deployment copies it to the gateway. Our own clients then use
  `https://mcp.calcbasis.com/mcp?team=<key>` as the endpoint (the claude.ai connector cannot send
  headers) or send `x-calcbasis-team: <key>`. The key only labels; it skips no limit.
- Directory listings use `https://mcp.calcbasis.com/mcp?ref=<directory>` (for example `?ref=glama`), so
  that the statistics show where callers came from (`blob20` = `ref:glama`).
- To change a limit, edit the value in `wrangler.jsonc` and merge; merging deploys. `GET /` and the `ping` tool state the limits in force.

What the ceiling means for cost: 50 000 calls a day is about 1.5 million a month, each one invocation of
the gateway, one of the engine and two Durable Object requests. That stays inside what the Workers Paid
plan includes (10 million requests and 30 million CPU-milliseconds a month, at about 5 ms a call).
Requests that are not tool calls (`initialize`, `tools/list`) never reach the engine; they are capped per
address by `REQUEST_LIMITER`. A refused request still counts as one invocation of the gateway (about
$0.30 per million beyond the included 10 million a month). Only a rate limiting rule on the zone would
stop requests before they are billed; Cloudflare's DDoS protection applies in any case.

## What is recorded

One data point per tool call goes to Workers Analytics Engine (`workers/gateway/src/usage.ts`), dataset
`calcbasis_usage`, kept for three months:

| Column | Meaning |
| --- | --- |
| `index1`, `blob1` | tool name; `mcp:<method>` for a request that is not a tool call (`mcp:initialize`, `mcp:server/discover`, `mcp:tools/list`, `mcp:get`, `mcp:other`, ...) |
| `blob2` | calculation id, only if the engine knows it; otherwise empty |
| `blob3` | `ok`, `error` or `limited` |
| `blob4` | error code from the engine (`out_of_scope`, `missing_unit`, ...) |
| `blob5` | product name of the caller's User-Agent (`claude-code`, `node`, ...); `selftest` for a deployment's own checks |
| `blob6` | country code |
| `blob7` | environment |
| `blob8` | search text: one line, at most 200 characters, with email addresses, links and runs of 7 or more digits replaced by `[email]`, `[link]`, `[number]` |
| `blob9`, `blob10` | `group` and `standard` filters of a search |
| `blob11` | ids of the first five results of a search, best first |
| `blob12` | standards named in a search that no calculation covers (`standards_not_found`) |
| `blob13` | a calculation id that was asked for and does not exist (only if it has the shape of an id) |
| `blob14` | for a refused run, the inputs at fault: `missing:a,b unknown:c invalid:d outside:e` (names of inputs and checks, never values) |
| `blob15` | warning codes of a successful run |
| `blob16` | depends on the tool: unit conversion as `from>to`; category of a problem report; for `mcp:initialize`, the name and version the client gives for itself |
| `blob17` | MCP protocol revision of the request |
| `blob18` | version of the caller's program, from the User-Agent |
| `blob19` | visitor id of the day (see below) |
| `blob20` | source: `team` (project's own traffic, `TEAM_KEY`), `tester` (owner's test agent, `TESTER_KEY`), `ref:<name>` (endpoint URL had `?ref=<name>`), otherwise empty |
| `double1` | duration in ms |
| `double2` | number of results returned, for `search_calculations`; otherwise -1 |
| `double3`, `double4` | `strong_matches` and `total_matches` of a search |
| `double5` | `offset` of a search (0 is the first page) |
| `double6` | number of defaults a successful run used |

`blob8` to `blob20` and `double3` to `double6` were added in December 2026; data points written before
that have them empty.
Text columns are empty and number columns -1 where they do not apply. The columns are defined in
`workers/gateway/src/usage-fields.ts` and checked by `scripts/usage_test.mjs`.

**Visitor id.** The caller's address (IPv6 by /64) is hashed together with a random value, and the
first 16 hex digits are stored. The random value lives in one Durable Object (`visitor-salt`) and is
replaced at the start of every UTC day, so an id tells callers apart within a day (how many there were,
whether a search was followed by a run) and cannot be linked to an address or to another day. Counts
of visitors over several days are therefore sums of daily visitors.

**Requests that are not tool calls** (connecting, listing the tools, an old-style GET) are recorded
with `mcp:` in the tool column; requests refused with HTTP 429 are not. Select tool calls with
`blob1 NOT LIKE 'mcp:%'`.

Not recorded: input values, results, report text, network addresses.
Cloudflare's own request logs for the Workers (observability is on) hold request metadata for a few
days; they do not contain request bodies.

Queries go to the Analytics Engine SQL API
(`POST https://api.cloudflare.com/client/v4/accounts/<account id>/analytics_engine/sql`, token with
"Account Analytics: Read"). `_sample_interval` accounts for sampling.

```sql
-- Calls and error rate per calculation, last 7 days
SELECT blob2 AS calculation,
       SUM(_sample_interval) AS calls,
       SUM(IF(blob3 = 'error', _sample_interval, 0)) AS errors
FROM calcbasis_usage
WHERE timestamp > NOW() - INTERVAL '7' DAY AND blob1 = 'run_calculation'
GROUP BY calculation ORDER BY calls DESC

-- What goes wrong
SELECT blob1 AS tool, blob4 AS code, SUM(_sample_interval) AS calls
FROM calcbasis_usage
WHERE timestamp > NOW() - INTERVAL '7' DAY AND blob3 != 'ok' AND blob1 NOT LIKE 'mcp:%'
GROUP BY tool, code ORDER BY calls DESC

-- Calls per day and how many were refused by a limit
SELECT toStartOfInterval(timestamp, INTERVAL '1' DAY) AS day,
       SUM(_sample_interval) AS calls,
       SUM(IF(blob3 = 'limited', _sample_interval, 0)) AS limited
FROM calcbasis_usage WHERE blob1 NOT LIKE 'mcp:%' GROUP BY day ORDER BY day

-- What people search for, and what they got (leave our own checks out)
SELECT blob8 AS search, blob10 AS standard, blob11 AS first_results,
       SUM(_sample_interval) AS times, MIN(double3) AS strong_matches
FROM calcbasis_usage
WHERE blob1 = 'search_calculations' AND blob8 != '' AND blob5 != 'selftest' AND blob20 NOT IN ('team', 'tester')
  AND timestamp > NOW() - INTERVAL '7' DAY
GROUP BY search, standard, first_results ORDER BY times DESC LIMIT 200

-- Searches without a strong match: a missing calculation, keyword or synonym
SELECT blob8 AS search, blob12 AS standards_not_found, SUM(_sample_interval) AS times
FROM calcbasis_usage
WHERE blob1 = 'search_calculations' AND blob5 != 'selftest' AND blob20 NOT IN ('team', 'tester') AND blob3 = 'ok'
  AND (double3 = 0 OR blob12 != '') AND timestamp > NOW() - INTERVAL '30' DAY
GROUP BY search, standards_not_found ORDER BY times DESC LIMIT 200

-- Calculation ids that were asked for and do not exist
SELECT blob13 AS asked_for, SUM(_sample_interval) AS times
FROM calcbasis_usage
WHERE blob13 != '' AND timestamp > NOW() - INTERVAL '30' DAY
GROUP BY asked_for ORDER BY times DESC

-- Described but not run: calculations that agents look at and then leave
SELECT blob2 AS calculation,
       SUM(IF(blob1 = 'describe_calculation', _sample_interval, 0)) AS described,
       SUM(IF(blob1 = 'run_calculation', _sample_interval, 0)) AS run
FROM calcbasis_usage
WHERE blob2 != '' AND blob5 != 'selftest' AND timestamp > NOW() - INTERVAL '30' DAY
GROUP BY calculation ORDER BY described DESC

-- Which inputs make runs fail
SELECT blob2 AS calculation, blob4 AS code, blob14 AS inputs_at_fault, SUM(_sample_interval) AS times
FROM calcbasis_usage
WHERE blob1 = 'run_calculation' AND blob3 = 'error' AND blob5 != 'selftest'
  AND timestamp > NOW() - INTERVAL '30' DAY
GROUP BY calculation, code, inputs_at_fault ORDER BY times DESC LIMIT 200

-- Visitors per day, and how many of them ran a calculation
SELECT toStartOfInterval(timestamp, INTERVAL '1' DAY) AS day,
       COUNT(DISTINCT blob19) AS visitors,
       COUNT(DISTINCT IF(blob1 = 'run_calculation', blob19, NULL)) AS visitors_who_ran
FROM calcbasis_usage
WHERE blob19 != '' AND blob5 != 'selftest' AND blob20 NOT IN ('team', 'tester') AND timestamp > NOW() - INTERVAL '30' DAY
GROUP BY day ORDER BY day

-- One row per visitor and day: connected, listed, searched, described, ran (connected without a call = looked and left)
SELECT toStartOfInterval(timestamp, INTERVAL '1' DAY) AS day, blob19 AS visitor, blob5 AS client, blob6 AS country,
       SUM(IF(blob1 LIKE 'mcp:%', _sample_interval, 0)) AS requests,
       SUM(IF(blob1 = 'search_calculations', _sample_interval, 0)) AS searches,
       SUM(IF(blob1 = 'describe_calculation', _sample_interval, 0)) AS describes,
       SUM(IF(blob1 = 'run_calculation', _sample_interval, 0)) AS runs
FROM calcbasis_usage
WHERE blob19 != '' AND blob5 != 'selftest' AND blob20 NOT IN ('team', 'tester') AND timestamp > NOW() - INTERVAL '7' DAY
GROUP BY day, visitor, client, country ORDER BY day DESC, runs DESC LIMIT 500

-- What clients call themselves when they connect
SELECT blob16 AS client_info, SUM(_sample_interval) AS connections
FROM calcbasis_usage
WHERE blob1 = 'mcp:initialize' AND timestamp > NOW() - INTERVAL '30' DAY
GROUP BY client_info ORDER BY connections DESC

-- Clients, their versions and protocol revisions
SELECT blob5 AS client, blob18 AS version, blob17 AS protocol, SUM(_sample_interval) AS calls
FROM calcbasis_usage
WHERE timestamp > NOW() - INTERVAL '30' DAY
GROUP BY client, version, protocol ORDER BY calls DESC
```

## Measuring a deployment

Actions, **Probe**, Run workflow: measures the first request (a cold start if the Workers were idle),
20 sequential and 4 x 10 simultaneous calculations, then runs the smoke test. It uses about 66
calculations of the address it runs from (100 a day), so run it at most once a day. Every deployment
runs the same measurement, without using an allowance.

## Listing in the MCP Registry

`server.json` in the repository root describes the hosted endpoint for the official MCP Registry
(registry.modelcontextprotocol.io), under the name `com.calcbasis/calcbasis`. Its `version` must equal
`SERVER_VERSION` in `workers/gateway/src/index.ts`. Publish only after production answers at the URL in
the file: the registry requires a remote server to be publicly reachable.

The name is in the `com.calcbasis` namespace, so publishing needs proof of control of calcbasis.com,
either a DNS TXT record or a file at `https://calcbasis.com/.well-known/mcp-registry-auth`
(https://modelcontextprotocol.io/registry/authentication). In short:

```bash
openssl genpkey -algorithm Ed25519 -out key.pem      # keep key.pem private; never commit it
echo "v=MCPv1; k=ed25519; p=$(openssl pkey -in key.pem -pubout -outform DER | tail -c 32 | base64)"
# Put that line in a TXT record on calcbasis.com, or in site/public/.well-known/mcp-registry-auth.
mcp-publisher login dns --domain calcbasis.com \
  --private-key "$(openssl pkey -in key.pem -noout -text | grep -A3 "priv:" | tail -n +2 | tr -d ' :\n')"
mcp-publisher publish
```

## When something goes wrong

- **A calculation returns a wrong result.** Fix it through a pull request with a correction record (see
  CONTRIBUTING.md); merging deploys it. If the fix takes time, the
  calculation can be withdrawn by the same route.
- **The engine is down or slow.** `GET /healthz` shows whether the gateway reaches the engine. Roll back
  in the Cloudflare dashboard: Workers & Pages, the Worker, Deployments, Rollback (gateway and engine are
  separate Workers).
- **Abuse or a traffic flood.** Lower `DAILY_CALLS_TOTAL` and deploy, or, to stop everything at once,
  remove the custom domain from the gateway Worker in the dashboard (Settings, Domains & Routes). Deploying
  again restores it.
- **The issue tracker is flooded through `report_issue`.** Remove the gateway secrets `GITHUB_APP_ID` and
  `GITHUB_APP_PRIVATE_KEY` (`wrangler secret delete`); the tool then only returns links.
