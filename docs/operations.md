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
| `index1`, `blob1` | tool name |
| `blob2` | calculation id, only if the engine knows it; otherwise empty |
| `blob3` | `ok`, `error` or `limited` |
| `blob4` | error code from the engine (`out_of_scope`, `missing_unit`, ...) |
| `blob5` | product name of the caller's User-Agent, without version (`claude-code`, `node`, ...); `selftest` for a deployment's own checks |
| `blob6` | country code |
| `blob7` | environment |
| `double1` | duration in ms |
| `double2` | number of results, for `search_calculations`; otherwise -1 |

Not recorded: inputs, results, search text, report text, network addresses. Cloudflare's own request
logs for the Workers (observability is on) hold request metadata for a few days; they do not contain
request bodies.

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
WHERE timestamp > NOW() - INTERVAL '7' DAY AND blob3 != 'ok'
GROUP BY tool, code ORDER BY calls DESC

-- Calls per day and how many were refused by a limit
SELECT toStartOfInterval(timestamp, INTERVAL '1' DAY) AS day,
       SUM(_sample_interval) AS calls,
       SUM(IF(blob3 = 'limited', _sample_interval, 0)) AS limited
FROM calcbasis_usage GROUP BY day ORDER BY day

-- Searches that found nothing (a sign of a missing calculation or keyword), by client
SELECT blob5 AS client, SUM(_sample_interval) AS empty_searches
FROM calcbasis_usage
WHERE blob1 = 'search_calculations' AND double2 = 0 AND timestamp > NOW() - INTERVAL '7' DAY
GROUP BY client ORDER BY empty_searches DESC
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
