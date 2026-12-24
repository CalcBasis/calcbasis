"""mechanical/C-4509 — Lifting loops in precast concrete: stress and anchorage (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import gb50010
from ._gb import positive

CALC_ID = "mechanical/C-4509"
SCOPE = "Follows GB/T 50010-2010 (2024), 9.7.6. The low limits hold the effect of the lift. Never use ribbed or cold-worked bars for loops."
LIMITS = {"hpb300": 65.0, "q235b": 50.0}  # MPa


def _formula(v, ctx):
    count, d = v["loop_count"], v["bar_diameter"]
    if count < 2:
        ctx.warn("one_loop", "One loop carries everything. The part can turn, and nothing is left if the loop fails.")
    working = v["working_loops"]
    if working is None:
        working = 3.0 if count == 4 else count
    if working > count or (count == 4 and working > 3):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: too many loops count.", hint="With four loops the standard counts three."
        )
    if count > 4 and v["working_loops"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: more than four loops need working_loops.",
            hint="Without equalising beams only two or three loops share the load for certain.",
        )
    angle = math.radians(v["sling_angle"])
    pull = v["weight"] / working / math.sin(angle)
    steel = math.pi * d**2 / 4.0
    stress = 1000.0 * pull / (2.0 * steel)
    limit = LIMITS[v["steel"]]
    result = {
        "utilization": 100.0 * stress / limit,
        "stress": stress,
        "allowed_stress": limit,
        "loop_force": pull,
        "counted_loops": float(working),
        "least_diameter": math.sqrt(1000.0 * pull / (2.0 * limit) * 4.0 / math.pi),
        "least_depth": 30.0 * d,
        "largest_weight": 2.0 * steel * limit / 1000.0 * working * math.sin(angle),
    }
    if stress > limit * (1.0 + 1e-9):
        ctx.warn("overloaded", f"The loops get {stress:.4g} MPa; allowed are {limit:g} MPa.")
    if v["sling_angle"] < 45.0 * (1.0 - 1e-9):
        ctx.warn(
            "flat_slings",
            "The slings are flatter than 45 degrees. They pull the loops sideways and press the part together.",
        )
    if v["embedment_depth"] is not None and v["embedment_depth"] < 30.0 * d * (1.0 - 1e-9):
        ctx.warn("short_anchorage", f"The loops need {30 * d:.4g} mm in the concrete.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lifting loops in precast concrete: stress and anchorage (GB/T 50010)",
        version="1.0.0",
        summary="Stress in the loops of plain bar that lift a precast part, the bar that is needed, and the depth in the concrete, to GB/T 50010-2010 (2024), 9.7.6.",
        keywords=(
            "lifting loop",
            "lifting eye",
            "precast concrete",
            "hoisting",
            "lifting point",
            "plain bar",
            "anchorage",
            "吊环",
            "吊点",
            "预制构件",
            "吊装",
            "HPB300",
            "Q235B",
            "锚入深度",
            "GB 50010",
        ),
        inputs=(
            positive("weight", "Characteristic weight of the part, with what sticks to it.", "kN", "G_k"),
            Param("loop_count", "Number of loops.", unit="1", symbol="n", whole=True, hard_min=1.0),
            Param(
                "working_loops",
                "Number of loops that share the weight for certain. Without it all of up to three loops count, and three of four.",
                unit="1",
                symbol="n_w",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
            Param(
                "steel",
                "Steel of the loops: bars HPB300 or round steel Q235B.",
                kind="choice",
                choices=("hpb300", "q235b"),
            ),
            positive("bar_diameter", "Diameter of the bar.", "mm", "d"),
            Param(
                "sling_angle", "Angle between sling and level.", unit="deg", symbol="α", hard_min=15.0, hard_max=90.0
            ),
            positive("embedment_depth", "Depth of the loop in the concrete.", "mm", "l_e", False),
        ),
        outputs=(
            Output("utilization", "Stress over the allowed stress.", "percent", "η"),
            Output("stress", "Stress in the two legs of a loop.", "MPa", "σ"),
            Output("allowed_stress", "Allowed stress for characteristic loads.", "MPa", "σ_a"),
            Output("loop_force", "Pull on one loop.", "kN", "T"),
            Output("counted_loops", "Number of loops that count.", "1", "n_c"),
            Output("least_diameter", "Least diameter of the bar.", "mm", "d_n"),
            Output("least_depth", "Least depth in the concrete.", "mm", "l_n"),
            Output("largest_weight", "Largest weight for these loops.", "kN", "G_a"),
        ),
        formulas=(
            "n_c = n for up to 3 loops, n_c = 3 for 4 loops, n_c = n_w if given",
            "T = G_k/(n_c·sin α)",
            "σ = T/(2·A_s), A_s = π·d²/4, η = σ/σ_a",
            "σ_a = 65 MPa for HPB300, 50 MPa for Q235B",
            "d_n = √(2·T/(π·σ_a))",
            "l_n = 30·d",
            "G_a = 2·A_s·σ_a·n_c·sin α",
        ),
        assumptions=(
            "Both legs of a loop carry the same force.",
            "The loops that count carry equal shares, and the slings make the same angle.",
        ),
        limitations=(
            SCOPE,
            "The concrete around the loop, near edges and in young concrete, needs its own check (9.7.7).",
            "The standard gives stresses for the weight alone. A form that sticks or a crane that jerks can add more than usual.",
            "Weld or tie the loops to the cage of the part.",
            "The bending of the part in the lift needs its own check (C-6809 for piles).",
        ),
        sources=(gb50010("9.7.6", "Steel, stresses and depth of lifting loops."),),
        related=(
            "mechanical/C-6809",
            "mechanical/C-1411",
        ),
        formula=_formula,
    )
)
