# Spike: can the engine run on Cloudflare Python Workers?

Status: **in progress** (2026-12-14). The engine runs in Pyodide and in workerd (the Workers
runtime) in CI. The measurements that need a real Cloudflare deployment are pending the first
staging deploy.

## Question

The development plan puts the calculation engine in a Cloudflare Python Worker (Pyodide) behind a
TypeScript gateway. Before building on that, the criteria below must hold. If any fails, the engine moves
to Cloudflare Containers and the gateway stays as it is.

| # | Criterion | Target | Result |
| --- | --- | --- | --- |
| 1 | `pint` imports and works in the Workers Python runtime | must work | **Pass.** Runs in workerd in CI, called from the TypeScript gateway through a Service Binding |
| 2 | Cold start | acceptable for an MCP tool call (about 1–2 s) | pending deployment |
| 3 | Hot CPU time per calculation | < 50 ms | **0.7 ms in Pyodide**; 6.4 ms p50 for a whole MCP request in workerd (wall time); Cloudflare CPU time pending deployment |
| 4 | Memory | < 128 MB | **about 31 MB** WebAssembly heap in Pyodide; pending deployment |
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

## Still to measure after the first staging deploy

The deploy workflow prints these to the run summary:

1. Time of the first successful request after a deploy (cold start with the snapshot).
2. p50 and p95 of `run_calculation` over MCP from GitHub's network.
3. CPU time per invocation and memory, from Workers observability.

## Decision

Provisional: **stay on Python Workers.** Criterion 1 passes in the Workers runtime, and criteria 3
and 4 pass with wide margins outside Cloudflare. The decision becomes final when the cold-start measurement from staging is in. The
fallback (Cloudflare Containers) needs no engine change because the engine has no Cloudflare
imports; only `workers/engine/src/entry.py` would be replaced.
