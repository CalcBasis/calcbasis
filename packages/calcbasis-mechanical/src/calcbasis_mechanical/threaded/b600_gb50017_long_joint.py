"""mechanical/B-600 — GB 50017 reduction for long bolted joints and increases of the number of bolts (11.4.4, 11.4.5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb_detailing import GB_50017_DETAILING

CALC_ID = "mechanical/B-600"
INCREASES = {
    "none": 0.0,
    "filler_plate": 0.10,
    "single_lap_eccentric": 0.10,
    "lug_angle_outstand": 0.50,
}


def _formula(v, ctx):
    l1, d0 = v["joint_length"], v["hole_diameter"]
    ratio = l1 / d0
    if ratio <= 15.0:
        eta = 1.0
        ctx.warn("not_long", "The joint is not longer than 15 d0: no reduction.")
    elif ratio > 60.0:
        eta = 0.7
        ctx.warn("lower_limit", "The joint is longer than 60 d0: the factor is fixed at 0.7.")
    else:
        eta = 1.1 - ratio / 150.0
    inc = INCREASES[v["case"]]
    out = {"length_ratio": ratio, "reduction_factor": eta, "count_increase": inc}
    if v["case"] != "none":
        ctx.warn(
            "friction_bolts_excluded",
            "The increases of 11.4.4 for filler plates and single lap joints do not apply to slip-critical "
            "high-strength bolts. The 50 % increase on the outstanding leg of a short lug angle applies to "
            "all bolt types.",
        )
    n = v["required_bolts"]
    if n is not None:
        out["bolts_after_increase"] = float(math.ceil(n * (1.0 + inc) - 1e-9))
    r = v["bolt_resistance"]
    if r is not None:
        out["reduced_resistance"] = eta * r
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Long joint reduction and bolt number increase (GB 50017)",
        version="1.1.0",
        summary=(
            "Works out the GB 50017-2017 11.4.5 reduction factor 1.1 - l1/(150 d0) on the design resistance of "
            "every bolt of a joint longer than 15 d0 in the force direction (0.7 beyond 60 d0), and the "
            "increase of the number of bolts of 11.4.4: 10 % through a filler plate, 10 % for a single lap or "
            "splice plate joint with eccentric bending, 50 % on one leg of a short lug angle."
        ),
        keywords=("long joint", "GB 50017", "11.4.5", "reduction factor", "长连接", "折减系数", "螺栓数目增加", "填板"),
        inputs=(
            Param(
                "joint_length",
                "Connection length l1 along the force, between the end bolts.",
                unit="mm",
                symbol="l_1",
                hard_min=0.0,
            ),
            Param("hole_diameter", "Hole diameter d0.", unit="mm", symbol="d_0", hard_min=3.0, hard_max=110.0),
            Param(
                "case",
                "Case of 11.4.4 that needs more bolts: none; filler_plate (connection through a filler or "
                "intermediate plate); single_lap_eccentric (single lap or single splice plate with eccentric "
                "bending); lug_angle_outstand (bolts on one leg of a short lug angle that shortens the connection).",
                kind="choice",
                choices=tuple(INCREASES),
                default="none",
                default_reason="Most joints need no increase.",
            ),
            Param(
                "required_bolts",
                "Number of bolts required by calculation. Optional.",
                symbol="n",
                required=False,
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "bolt_resistance",
                "Design resistance of one bolt, to be reduced. Optional.",
                unit="kN",
                symbol="N^b",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("length_ratio", "l1 / d0.", "1", "l_1/d_0", intermediate=True),
            Output("reduction_factor", "Reduction factor on the bolt resistance.", "1", "η"),
            Output("count_increase", "Fraction by which the number of bolts is increased.", "1", "Δn/n"),
            Output("bolts_after_increase", "Number of bolts after the increase (round up).", "1", "n'"),
            Output("reduced_resistance", "Reduced design resistance of one bolt.", "kN", "η N^b"),
        ),
        formulas=(
            "l1 ≤ 15 d0: η = 1; 15 d0 < l1 ≤ 60 d0: η = 1.1 - l1/(150 d0); l1 > 60 d0: η = 0.7",
            "n' = n (1 + Δn/n), Δn/n = 0.10, 0.10 or 0.50 by case",
        ),
        assumptions=("Bolts in a line along the force at one end of a member connection.",),
        limitations=(
            "The rivet grip rule of 11.4.4 item 4 is not included.",
            "Note the factor is 1.1 - l1/(150 d0) with the hole diameter, unlike EN 1993-1-8 (mechanical/B-402).",
        ),
        sources=(GB_50017_DETAILING,),
        related=("mechanical/B-28", "mechanical/B-29", "mechanical/B-601", "mechanical/B-402"),
        formula=_formula,
    )
)
