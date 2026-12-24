"""mechanical/C-4105 — Column on a footing of weaker concrete: local pressure (GB 50007)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, above_c50, cube, gb50010
from ._gb import SCOPE, gb50007, positive

CALC_ID = "mechanical/C-4105"


def _formula(v, ctx):
    a, b = v["column_length"], v["column_width"]
    room = ((v["length"] * 1e3 - a) / 2.0, (v["width"] * 1e3 - b) / 2.0)
    if min(room) < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column must not be larger than the footing.",
            hint="width and length are in m, the column in mm unless you give other units.",
        )
    short = min(a, b)
    loaded = a * b
    base = (a + 2.0 * min(short, room[0])) * (b + 2.0 * min(short, room[1]))
    gain = math.sqrt(base / loaded)
    spread = {"even": 1.0, "uneven": 0.75}[v["load_spread"]]
    fc = CONCRETE[v["footing_concrete"]][0]
    plain = spread * gain * 0.85 * fc * loaded / 1e3
    most = 1.35 * above_c50(v["footing_concrete"], 1.0, 0.8) * gain * fc * loaded / 1e3
    use = 100.0 * v["load"] / plain
    if cube(v["footing_concrete"]) >= cube(v["column_concrete"]):
        ctx.warn(
            "check_not_required", "The footing is not weaker than the column, so 8.2.7 does not ask for this check."
        )
    if v["load"] > most * (1.0 + 1e-9):
        ctx.warn(
            "too_much_load",
            "Even with a steel mesh the footing cannot take this load. Use stronger concrete or a pedestal.",
        )
    elif use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "mesh_needed",
            "Plain concrete is not enough. Use stronger concrete, a pedestal, or a steel mesh to mechanical/C-1408.",
        )
    return {
        "utilization": use,
        "capacity": plain,
        "mesh_limit": most,
        "gain": gain,
        "loaded_area": loaded,
        "base_area": base,
        "pressure": v["load"] * 1e3 / loaded,
        "needed_strength": v["load"] * 1e3 / (spread * gain * 0.85 * loaded),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Column on a footing of weaker concrete: local pressure (GB 50007)",
        version="1.0.0",
        summary="Check of the top of a footing below a column whose concrete is stronger than that of the footing, to GB 50007-2011, 8.2.7, and GB/T 50010, 6.6 and Appendix D.",
        keywords=(
            "local bearing",
            "column on footing",
            "weaker concrete",
            "bearing under a column",
            "concrete grade difference",
            "局部受压",
            "柱下局部承压",
            "基础混凝土强度低于柱",
            "扩展基础",
            "GB 50007",
        ),
        inputs=(
            positive("load", "Design load of the column.", "kN", "N"),
            positive("column_length", "Side of the column along the length of the footing.", "mm", "a"),
            positive("column_width", "Side of the column along the width of the footing.", "mm", "b"),
            positive("length", "Length of the footing, or of its top step.", "m", "L"),
            positive("width", "Width of the footing, or of its top step.", "m", "B"),
            Param("column_concrete", "Strength grade of the column.", kind="choice", choices=tuple(CONCRETE)),
            Param("footing_concrete", "Strength grade of the footing.", kind="choice", choices=tuple(CONCRETE)),
            Param(
                "load_spread",
                "even: the column brings little moment. uneven: it brings a moment, factor 0.75.",
                kind="choice",
                choices=("even", "uneven"),
                default="even",
                default_reason="an axially loaded column",
            ),
        ),
        outputs=(
            Output("utilization", "Load over the capacity of plain concrete.", "percent", "η"),
            Output("capacity", "Load that plain concrete carries below the column.", "kN", "N_u"),
            Output("mesh_limit", "Largest load that a steel mesh can make possible.", "kN", "N_m"),
            Output("gain", "Gain from the concrete around the column.", "1", "β_l"),
            Output("loaded_area", "Area of the column.", "mm**2", "A_l"),
            Output("base_area", "Area over which the load spreads, with the same centre.", "mm**2", "A_b"),
            Output("pressure", "Pressure below the column.", "MPa", "p_l"),
            Output("needed_strength", "Design strength that plain concrete needs.", "MPa", "f_req"),
        ),
        formulas=(
            "A_l = a·b, p_l = N/A_l",
            "A_b = (a + 2·c_a)·(b + 2·c_b), c = min(a, b, distance to the edge)",
            "β_l = √(A_b/A_l)",
            "N_u = ω·β_l·0.85·f_c·A_l, ω = 1 (even) or 0.75 (uneven)",
            "N_m = 1.35·β_c·β_l·f_c·A_l, β_c = 1 to C50, 0.8 at C80",
            "f_req = N/(ω·β_l·0.85·A_l), η = N/N_u",
        ),
        assumptions=(
            "The column stands in the middle of the footing.",
            "The bars that run from the column into the footing are not counted.",
        ),
        limitations=(
            SCOPE,
            "A pedestal between column and footing must itself be large and strong enough.",
            "For a column at the edge or a round column use mechanical/C-1408, which also designs the mesh.",
            "Punching, shear and bending of the footing are separate checks.",
        ),
        sources=(
            gb50007("8.2.7", "Local pressure when the footing is weaker than the column."),
            gb50010("6.6.1, 6.6.2 and D.5.1", "Local pressure with and without steel."),
        ),
        related=(
            "mechanical/C-1408",
            "mechanical/C-4101",
            "mechanical/C-4204",
            "mechanical/C-1409",
        ),
        formula=_formula,
    )
)
