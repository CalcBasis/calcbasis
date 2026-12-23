# Spike: can the engine run on Cloudflare Python Workers?

Status: **passed** (2026-12-14). The engine is deployed to Cloudflare staging as a Python Worker
and meets every criterion that can be tested now. Bundling closed-source modules is left for M5.

## Question

The development plan puts the calculation engine in a Cloudflare Python Worker (Pyodide) behind a
TypeScript gateway. Before building on that, the criteria below must hold. If any fails, the engine moves
to Cloudflare Containers and the gateway stays as it is.

| # | Criterion | Target | Result |
| --- | --- | --- | --- |
| 1 | `pint` imports and works in the Workers Python runtime | must work | **Pass.** Runs in workerd in CI, called from the TypeScript gateway through a Service Binding |
| 2 | Cold start | acceptable for an MCP tool call (about 1–2 s) | **Pass.** First request right after a deploy answered in 0.53 s, including TLS and the gateway hop |
| 3 | Hot CPU time per calculation | < 50 ms | **0.7 ms in Pyodide**; on Cloudflare **4.3 ms p50 and 21 ms p99 CPU time** per invocation (gateway and engine together) |
| 4 | Memory | < 128 MB | **Pass.** About 31 MB WebAssembly heap in Pyodide; no memory-limit errors on Cloudflare |
| 5 | Closed-source modules can be bundled alongside | must work | not tested yet (M5); the bundling step is a plain file copy, so no obstacle is expected |

## What was measured

Pyodide 314.0.8 (Python 3.14.2) under Node 22, with the exact files that are bundled into the
Worker (`workers/engine/src` after `scripts/bundle_engine.py`, plus `pint` and its pure-Python
dependencies). One shared CPU core, so absolute numbers are conservative.

| Measurement | Value |
| --- | --- |
| Import `pint` | about 1.0 s |
| Build the unit registry and first conversion | about 0.4 s |
| Whole Worker module import, including registering calculations and warm-up | about 1.4 s |
| First `run_calculation` after import | 3.4 ms |
| Hot `run_calculation` (`mechanical/B-02-long`, 6 inputs, unit conversion on input and output) | 0.70 ms |
| Hot `describe_calculation` | 0.11 ms |
| WebAssembly heap after import | about 31 MB |
| `result_hash` equal to CPython 3.13 for the same request | yes |

### In workerd (GitHub Actions, `workers-e2e` job, first run)

Both Workers started with `wrangler dev`; requests go client → TypeScript gateway (MCP) → Service
Binding → Python engine. Local workerd has no deploy-time memory snapshot, so the first request
pays the full import.

| Measurement | Value |
| --- | --- |
| MCP smoke test (search, describe, run, refusals, unit conversion) | all 10 checks pass |
| First request, no memory snapshot | 3.4 s |
| `run_calculation` over MCP, 40 sequential requests, p50 | 6.4 ms |
| `run_calculation` over MCP, p95 | 22.7 ms |
| Gateway → engine round trip for `ping` | 6 ms |

## Reading

- **pint works unchanged.** It is pure Python and so are its dependencies (`flexcache`,
  `flexparser`, `platformdirs`, `typing_extensions`), so nothing needs a WebAssembly build.
- **The 1.4 s import cost must not be paid per cold start.** Cloudflare snapshots the Worker's
  memory after the top level of the entry module has run and restores that snapshot on cold start.
  `workers/engine/src/entry.py` therefore does all imports, registration and unit-registry warm-up
  at module level. Whether the restored cold start is fast enough is the open measurement.
  Since December 2026 the modules of the calculations are the exception: with 2,800 of them the snapshot no
  longer fitted, so they are imported on first use (see [deploy.md](../deploy.md)).
- **Hot-path cost is tiny** because pint is only used at the boundary. Formulas run on plain floats
  in canonical units, so a calculation is a few unit conversions plus arithmetic.
- **numpy and scipy are not needed** for the current calculations and are not bundled. Iterative
  solvers will be written in plain Python, as the plan requires.
- **Determinism across runtimes:** `result_hash` covers the calculation id, version and canonical
  inputs, not the outputs, so last-bit differences between math libraries cannot change it.

## Constraint found: the Python runtime cannot be started in the cloud development sandbox

`wrangler dev` downloads the Pyodide runtime bundle from `pyodide-capnp-bin.edgeworker.net` and
`pywrangler` resolves packages from `index.pyodide.org`. Neither host is reachable from the
development sandbox, so the Python Worker itself is exercised in GitHub Actions instead
(`workers-e2e` job in `.github/workflows/ci.yml`): it starts the TypeScript gateway and the Python
engine together in workerd and runs the MCP smoke test through the Service Binding. Allowing those
two hosts in the sandbox's network settings would make local runs possible.

### On Cloudflare (staging, first deployment)

Deployed by `.github/workflows/deploy.yml` to `staging-mcp.calcbasis.com`. Client timings are
measured from a GitHub Actions runner, so they include the public network and TLS. CPU and wall
time come from Cloudflare Workers analytics for the first 100 invocations.

| Measurement | Value |
| --- | --- |
| Engine startup time reported at upload (before the memory snapshot is used) | 1447 ms |
| First successful request after the deploy | 0.53 s |
| MCP smoke test | all 10 checks pass |
| `run_calculation` over MCP from the runner, 40 sequential requests, p50 | 58.5 ms |
| `run_calculation` over MCP from the runner, p95 | 213.5 ms |
| CPU time per invocation, p50 / p99 | 4.3 ms / 21.3 ms |
| Wall time per invocation inside Cloudflare, p50 / p99 | 11 ms / 382 ms |
| Errors (including memory limit) | 0 of 100 |

Not measured yet: a cold start after a long idle period, and p95 under concurrent load. Both
belong to the M3 public-beta readiness check.

## Decision

**The engine stays on Cloudflare Python Workers.** Cold start, CPU time and memory are all well
inside the targets on real Cloudflare infrastructure. Cloudflare Containers remain the fallback and
need no engine change, because the engine has no Cloudflare imports; only
`workers/engine/src/entry.py` would be replaced.
