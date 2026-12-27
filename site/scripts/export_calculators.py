"""Data for the calculators on calculation pages, written by export_site_data.py.

A calculator is a copy of an engine calculation in the browser (src/calculators). This runs the engine over a grid of
inputs and over the calculation's own verification cases; check-calculators.mjs then compares the copy with it. The
tables on the same pages (steam tables, pipe roughness, water, standard gears) are engine results too.
"""

from __future__ import annotations

import itertools
import json
import re
from pathlib import Path

from calcbasis import api, validation

STEAM, FRICTION, REYNOLDS, GEAR = "mechanical/P-123", "mechanical/P-303", "mechanical/P-301", "mechanical/M-4003"


def _grid(**axes: list) -> list[dict]:
    return [
        {k: v for k, v in zip(axes, row, strict=True) if v is not None} for row in itertools.product(*axes.values())
    ]


def _steam() -> list[dict]:
    pressures = [0.5, 0.6117, 1, 10, 101.325, 500, 1000, 3000, 10000, 16000, 16529, 16530, 25000, 60000, 100000, 100001]
    temperatures = [-5, 0.01, 5, 60, 99.9, 100, 180, 250, 349, 350, 351, 400, 550, 800, 801]
    return [
        *_grid(pressure=[None, *pressures], temperature=[None, *temperatures]),
        *_grid(pressure=[1, 101.325, 1000, 16000], quality=[-0.1, 0, 0.35, 0.9, 1, 1.1]),
        *_grid(temperature=[20, 100, 340], quality=[0, 0.5, 1]),
        {"pressure": 1000, "temperature": 300, "quality": 0.5},
        {"pressure": 0},
        {"temperature": -300},
    ]


CASES = {
    STEAM: _steam(),
    FRICTION: _grid(
        reynolds_number=[0, 1, 500, 1999, 2000, 3000, 4000, 4001, 5000, 1e5, 1e6, 1e8, 2e8],
        relative_roughness=[-0.001, 0, 1e-7, 1e-5, 1e-3, 0.02, 0.06, 0.1, 0.11],
        method=[None, "colebrook", "churchill", "swamee_jain", "haaland", "serghides"],
    ),
    REYNOLDS: _grid(
        velocity=[0, 0.02, 0.04, 2, 30],
        inside_diameter=[None, 25, 100],
        density=[None, 1.2, 998.2],
        dynamic_viscosity=[None, 0.0181, 1.002],
        kinematic_viscosity=[None, 0, 1, 2],
    ),
    GEAR: [
        *_grid(
            module=[1, 2.5],
            teeth=[0.5, 1, 8, 17, 20.5, 40, 200],
            helix_angle=[None, 15, 45, 61],
            pressure_angle=[None, 14.5, 25],
            profile_shift=[-0.5, None, 0.4, 1.2],
        ),
        *_grid(
            module=[2],
            teeth=[6, 25],
            addendum_coefficient=[0.8, 1, 2.1],
            dedendum_coefficient=[1.25, 1.4],
            tip_shortening=[0, 0.1],
            straight_dedendum_coefficient=[None, 0.9],
        ),
        {"teeth": 20},
    ],
}


def _run(calc_id: str, inputs: dict, **options) -> dict:
    result = api.run_calculation(calc_id, inputs, **options)
    if result["status"] != "ok":
        raise SystemExit(f"{calc_id} with {inputs}: {result['error']}")
    return {k: v["value"] for k, v in result["results"].items()}


def _case(calc_id: str, inputs: dict, canonical: dict[str, str]) -> dict:
    """Inputs in the engine's units, with what the engine answers: results and warning codes, or an error code."""
    given = {k: v if isinstance(v, str) else {"value": v, "unit": canonical[k]} for k, v in inputs.items()}
    result = api.run_calculation(calc_id, given)
    if result["status"] != "ok":
        return {"inputs": inputs, "error": result["error"]["code"]}
    values = {**result["results"], **result["intermediates"]}
    return {
        "inputs": inputs,
        "results": {k: v["value"] for k, v in values.items()},
        "warnings": [w["code"] for w in result.get("warnings", [])],
    }


def _own_cases(cases: list[validation.Case], canonical: dict[str, str]) -> list[dict]:
    """The inputs of the calculation's verification cases, converted to the engine's units."""
    out = []
    for case in cases:
        inputs = {}
        for name, given in case.data.get("inputs", {}).items():
            value, unit = (given["value"], given.get("unit", "1")) if isinstance(given, dict) else (given, "1")
            if not isinstance(value, str) and unit != canonical[name]:
                value = api.convert_units(value, unit, canonical[name])["result"]["value"]
            inputs[name] = value
        out.append(inputs)
    return out


def _units(source: str) -> list[dict]:
    """Every unit the calculators offer (src/calculators/units.ts), converted by the engine."""
    samples = []
    for quantity, block in re.findall(r"^  (\w+): \{ (.+) \},$", source, flags=re.M):
        names = re.findall(r"(?:'([^']+)'|(\w+)): \{ label", block)
        units = [a or b for a, b in names]
        for unit in units:
            for value in (1, 37.5):
                converted = api.convert_units(value, unit, units[0])["result"]["value"]
                samples.append({"quantity": quantity, "unit": unit, "value": value, "engine": converted})
    if not samples:
        raise SystemExit("export_calculators: no units found in src/calculators/units.ts")
    return samples


US = {
    "saturation_temperature": "degF", "saturation_pressure": "psi",
    "liquid_specific_volume": "ft**3/lb", "vapour_specific_volume": "ft**3/lb",
    "liquid_enthalpy": "Btu/lb", "evaporation_enthalpy": "Btu/lb", "vapour_enthalpy": "Btu/lb",
    "liquid_entropy": "Btu/(lb*delta_degF)", "vapour_entropy": "Btu/(lb*delta_degF)",
}  # fmt: skip


def _tables() -> dict:
    by_temperature = [0.01, *range(5, 100, 5), *range(100, 351, 10)]
    by_pressure = [
        *(1, 2, 3, 5, 7.5, 10, 15, 20, 30, 40, 50, 75, 100, 101.325, 125, 150, 175, 200, 250, 300, 350, 400, 450, 500),
        *(600, 700, 800, 900, 1000, 1200, 1400, 1600, 1800, 2000, 2500, 3000, 3500, 4000, 5000, 6000, 7000, 8000),
        *(9000, 10000, 12000, 14000, 16000),
    ]
    by_psi = [
        *(1, 2, 3, 5, 7.5, 10, 14.696, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150, 175, 200),
        *(225, 250, 300, 350, 400, 450, 500, 600, 700, 800, 900, 1000, 1200, 1400, 1600, 1800, 2000, 2200),
    ]
    superheated = []
    for pressure in (10, 50, 100, 200, 300, 500, 700, 1000, 1500, 2000, 3000, 4000, 6000, 8000, 10000, 15000):
        saturated = _run(STEAM, {"pressure": {"value": pressure, "unit": "kPa"}})
        above = [t for t in (100, 150, 200, 250, 300, 350, 400, 450, 500, 550, 600, 700, 800)
                 if t > saturated["saturation_temperature"]]  # fmt: skip
        rows = [
            {"t": t, **_run(STEAM, {"pressure": {"value": pressure, "unit": "kPa"},
                                    "temperature": {"value": t, "unit": "degC"}})} for t in above
        ]  # fmt: skip
        superheated.append({"pressure": pressure, "saturated": saturated, "rows": rows})

    roughness = []
    for material in next(p for p in api.describe_calculation("mechanical/P-106")["inputs"] if p["name"] == "material")[
        "choices"
    ]:
        result = api.run_calculation("mechanical/P-106", {"material": material})
        low, high = (result["intermediates"][k]["value"] for k in ("roughness_low", "roughness_high"))
        roughness.append({"material": material, "low": low, "high": high})

    water = []
    for t in (0.01, 5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100):
        water.append({"t": t, **_run("mechanical/P-122", {"temperature": {"value": t, "unit": "degC"}})})

    gears = [
        {"teeth": z, **_run(GEAR, {"module": {"value": 1, "unit": "mm"}, "teeth": z})}
        for z in (
            12,
            13,
            14,
            15,
            16,
            17,
            18,
            19,
            20,
            22,
            24,
            25,
            28,
            30,
            32,
            36,
            40,
            45,
            48,
            50,
            60,
            72,
            80,
            90,
            100,
            120,
        )
    ]
    return {
        "steam": {
            "by_temperature": [{"t": t, **_run(STEAM, {"temperature": {"value": t, "unit": "degC"}})}
                               for t in by_temperature],
            "by_pressure": [{"p": p, **_run(STEAM, {"pressure": {"value": p, "unit": "kPa"}})} for p in by_pressure],
            "by_psi": [{"p": p, **_run(STEAM, {"pressure": {"value": p, "unit": "psi"}}, output_units=US)}
                       for p in by_psi],
            "superheated": superheated,
        },
        "roughness": roughness,
        "water": water,
        "gears": gears,
    }  # fmt: skip


def write(site: Path, catalog: dict, by_calc: dict[str, list[validation.Case]]) -> int:
    """Write src/data/calculators.json; returns the number of comparison cases."""
    entries = {c["id"]: c for c in catalog["calculations"]}
    checks = {}
    for calc_id, grid in CASES.items():
        canonical = {p["name"]: p.get("unit", "1") for p in entries[calc_id]["inputs"]}
        cases = [*_own_cases(by_calc[calc_id], canonical), *grid]
        checks[calc_id] = {
            "version": entries[calc_id]["version"],
            "cases": [_case(calc_id, inputs, canonical) for inputs in cases],
        }
    units = _units((site / "src" / "calculators" / "units.ts").read_text(encoding="utf-8"))
    (site / "src" / "data" / "calculators.json").write_text(
        json.dumps({"checks": checks, "units": units, "tables": _tables()}, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return sum(len(c["cases"]) for c in checks.values())
