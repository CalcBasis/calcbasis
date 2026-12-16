"""Cloudflare Python Worker entrypoint for the CalcBasis engine.

Everything imported at module level is captured in the memory snapshot Cloudflare takes at deploy
time, so the expensive work (importing pint, building the unit registry, registering the
calculations) happens once per deployment instead of on every cold start.

This file is the only Cloudflare-specific Python code. The engine itself (``calcbasis``,
``calcbasis_mechanical``) is a plain Python package copied in by scripts/bundle_engine.py.
"""

import importlib
import json

import calcbasis_mechanical  # noqa: F401  (importing registers the calculations)
from calcbasis import api, units
from extra_packs import EXTRA_PACKS

from workers import Response, WorkerEntrypoint

# Packs bundled from outside this repository (see scripts/bundle_engine.py --extra-src).
for _pack in EXTRA_PACKS:
    importlib.import_module(_pack)

units.warm_up()

# Do once, here, what the first call of each kind would otherwise do after every cold start: the
# search index is built on the first search (the slowest of these by far), and the first run and
# description touch code paths that are otherwise still unloaded. Results are thrown away.
api.dispatch("ping", {})
for _query in ("bolt preload torque", "ASME B31.3 wall thicknes", "螺栓 预紧力"):
    api.dispatch("search_calculations", {"query": _query})
api.dispatch("search_calculations", {"query": "weld", "group": "welds", "limit": 50})
api.dispatch("describe_calculation", {"calculation_id": "mechanical/B-01"})
api.dispatch(
    "run_calculation",
    {
        "calculation_id": "mechanical/B-01",
        "inputs": {"nominal_diameter": {"value": 12, "unit": "mm"}, "pitch": {"value": 1.75, "unit": "mm"}},
    },
)


class Default(WorkerEntrypoint):
    async def call(self, method: str, params_json: str = "{}") -> str:
        """RPC entry used by the gateway. JSON text in, JSON text out."""
        try:
            params = json.loads(params_json) if params_json else {}
        except ValueError:
            return json.dumps(
                {"status": "error", "error": {"code": "invalid_value", "message": "params_json is not valid JSON."}}
            )
        return json.dumps(api.dispatch(method, params), ensure_ascii=False)

    async def fetch(self, request):
        """Health check only. Calculations go through ``call``."""
        return Response(
            json.dumps(api.ping()),
            headers={"content-type": "application/json", "cache-control": "no-store"},
        )
