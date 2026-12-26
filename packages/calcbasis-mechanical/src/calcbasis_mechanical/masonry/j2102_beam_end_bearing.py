"""mechanical/J-2102 — bearing of a beam end on masonry (GB 50003)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BEARING_MASONRY, SCOPE, STRENGTH, gb50003, spread_factor, wrong

CALC_ID = "mechanical/J-2102"


def _formula(v, ctx):
    b, h, strength = v["beam_width"], v["wall_thickness"], v["strength"]
    if v["bearing_length"] > h:
        raise wrong(CALC_ID, "the beam reaches out of the wall.", "bearing_length is at most wall_thickness.")
    length = min(10.0 * math.sqrt(v["beam_height"] / strength), v["bearing_length"])
    loaded = length * b
    reach = b + 2.0 * h
    if v["pier_width"] is not None:
        if v["pier_width"] < b:
            raise wrong(CALC_ID, "the pier is narrower than the beam.", "Check pier_width.")
        reach = min(reach, v["pier_width"])
    around = reach * h
    ratio = around / loaded
    factor = spread_factor(ratio, 2.0, v["masonry"])
    counted = 0.0 if ratio >= 3.0 else 1.5 - 0.5 * ratio
    above = v["stress_above"] * loaded / 1000.0
    demand = counted * above + v["beam_reaction"]
    capacity = (0.7 if v["beam"] == "floor_beam" else 1.0) * factor * strength * loaded / 1000.0
    used = demand / capacity
    if used > 1.0:
        ctx.warn(
            "overloaded",
            "The masonry below the beam is overloaded. Put a pad (mechanical/J-2103) or a bearing beam below it.",
        )
    return {
        "capacity": capacity,
        "demand": demand,
        "utilization": used,
        "effective_length": length,
        "loaded_area": loaded,
        "influence_area": around,
        "strength_factor": factor,
        "reduction": counted,
        "load_above": above,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing of a beam end on masonry (GB 50003)",
        version="1.0.0",
        summary="Check of the masonry below the end of a beam that rests on a wall: effective bearing length, share of the load from above that counts, raised strength, and load that the masonry carries.",
        keywords=(
            "beam bearing",
            "beam end",
            "effective bearing length",
            "local compression",
            "masonry wall",
            "lintel bearing",
            "梁端",
            "局部受压",
            "有效支承长度",
            "a0",
            "梁端支承处",
            "上部荷载折减系数",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "beam_reaction",
                "Design reaction of the beam.",
                unit="kN",
                symbol="N_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("beam_width", "Width of the beam.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("beam_height", "Height of the beam.", unit="mm", symbol="h_c", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bearing_length",
                "Real length by which the beam reaches into the wall.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness", "Thickness of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "stress_above",
                "Mean design stress in the wall from the load above.",
                unit="MPa",
                symbol="σ_0",
                required=False,
                default=0.0,
                default_reason="no load above",
                hard_min=0.0,
            ),
            STRENGTH,
            BEARING_MASONRY,
            Param(
                "beam",
                "floor_beam: usual beam that turns at its end. lintel: lintel or wall beam, which presses evenly.",
                kind="choice",
                choices=("floor_beam", "lintel"),
                required=False,
                default="floor_beam",
                default_reason="the usual beam",
            ),
            Param(
                "pier_width",
                "Width of the masonry between two openings. It limits the area that helps.",
                unit="mm",
                symbol="b_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("capacity", "Load that the bearing area carries.", "kN", "N_u"),
            Output("demand", "Beam reaction and the counted part of the load from above.", "kN", "N_d"),
            Output("utilization", "Demand over capacity.", "1", "u"),
            Output("effective_length", "Effective bearing length.", "mm", "a_0"),
            Output("loaded_area", "Loaded area.", "mm**2", "A_l"),
            Output("influence_area", "Area of masonry that helps.", "mm**2", "A_0"),
            Output("strength_factor", "Factor by which the masonry around raises the strength.", "1", "γ"),
            Output("reduction", "Share of the load from above that counts.", "1", "ψ"),
            Output("load_above", "Load from above on the bearing area.", "kN", "N_0"),
        ),
        formulas=(
            "ψ·N_0 + N_l ≤ η·γ·f·A_l",
            "a_0 = 10·√(h_c/f) ≤ a, A_l = a_0·b",
            "ψ = 1.5 − 0.5·A_0/A_l, 0 for A_0/A_l ≥ 3",
            "N_0 = σ_0·A_l, A_0 = (b + 2·h)·h",
            "γ = 1 + 0.35·√(A_0/A_l − 1) ≤ 2.0",
            "η = 0.7, for lintels and wall beams 1.0",
        ),
        assumptions=(
            "The beam lies at right angles to the wall and away from its ends.",
            "Next to openings the area that helps is taken equally on both sides, up to the width of the pier.",
            "The strength is used without the factor for small sections, as the code allows here.",
        ),
        limitations=(
            SCOPE,
            "The code holds for concrete beams; its short formula for a_0 is about 15 % off the exact one in usual spans.",
            "Beams on pilasters need a pad and mechanical/J-2103.",
        ),
        sources=(
            gb50003(
                "5.2.2 to 5.2.4",
                "Eq. 5.2.4-1 to 5.2.4-5, area and limit of case b in Fig. 5.2.2, and the commentary on a_0.",
            ),
        ),
        related=(
            "mechanical/J-1304",
            "mechanical/J-2001",
            "mechanical/J-2101",
            "mechanical/J-2103",
            "mechanical/J-2104",
        ),
        formula=_formula,
    )
)
