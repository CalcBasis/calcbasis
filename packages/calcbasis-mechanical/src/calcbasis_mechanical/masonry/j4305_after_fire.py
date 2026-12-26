"""mechanical/J-4305 — strength of brickwork after a fire (T/CECS 252)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import cecs252, gb50003, missing

CALC_ID = "mechanical/J-4305"


_COMPRESSION = (1.0 - 1.645 * 0.17) / 1.6  # mean to design strength, class B workmanship
_TENSION = (1.0 - 1.645 * 0.20) / 1.6
_ALPHA = ((0.0, 0.009), (2.5, 0.002), (5.0, 0.0015))  # J.0.7


def _mean(brick: float, mortar: float) -> float:
    weak = 0.6 + 0.4 * mortar if mortar < 1.0 else 1.0
    return 0.78 * math.sqrt(brick) * (1.0 + 0.07 * mortar) * weak


def _alpha(mortar: float) -> float:
    """The value of the next lower mortar of the standard, which is on the safe side."""
    return [value for grade, value in _ALPHA if mortar >= grade * (1.0 - 1e-9)][-1]


def _formula(v, ctx):
    mortar = v["mortar_share"] * v["mortar_strength"]
    mean = _mean(v["brick_share"] * v["brick_strength"], mortar)
    joint = math.sqrt(mortar) * _TENSION * v["adjustment"]
    out = {
        "strength": v["adjustment"] * mean * _COMPRESSION,
        "mean_strength": mean,
        "strength_left": mean / _mean(v["brick_strength"], v["mortar_strength"]),
        "tension": 0.141 * joint,
        "toothed_flexure": 0.250 * joint,
        "bed_flexure": 0.125 * joint,
        "shear": 0.125 * joint,
    }
    given = [v[name] is not None for name in ("load", "area", "slenderness")]
    if any(given) and not all(given):
        raise missing(CALC_ID, "the check of a wall needs load, area and slenderness.", "Give all three or none.")
    if all(given):
        out["factor"] = 1.0 / (1.0 + _alpha(mortar) * v["slenderness"] ** 2) if v["slenderness"] > 3.0 else 1.0
        out["capacity"] = out["factor"] * out["strength"] * v["area"] * 1000.0
        out["utilization"] = v["load"] / out["capacity"]
        if out["utilization"] > 1.0:
            ctx.warn("overloaded", "The load is larger than the strength after the fire.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strength of brickwork after a fire (T/CECS 252)",
        version="1.0.0",
        summary="Compressive, tensile and shear strength that brickwork keeps after a fire, from the strength of bricks and mortar before the fire and the shares that are left, and the load a wall or pier can still carry.",
        keywords=(
            "fire damage",
            "after fire",
            "火灾后砖墙承受荷载",
            "火灾后砖墙承载力",
            "residual strength",
            "brickwork",
            "火灾后鉴定",
            "火灾后砌体强度",
            "折减系数",
            "砂浆强度",
            "受压承载力",
            "masonry",
            "砌体结构",
            "CECS 252",
        ),
        inputs=(
            Param(
                "brick_strength",
                "Mean compressive strength of the bricks before the fire.",
                unit="MPa",
                symbol="f_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mortar_strength",
                "Mean compressive strength of the mortar before the fire.",
                unit="MPa",
                symbol="f_2",
                hard_min=0.0,
            ),
            Param(
                "brick_share",
                "Share of the brick strength left after the fire, from tests or from Table J.0.1-1 of the standard. 1 when brick_strength was measured after the fire.",
                symbol="C_t1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "mortar_share",
                "Share of the mortar strength left after the fire, from tests or from Table J.0.1-2 of the standard. 1 when mortar_strength was measured after the fire.",
                symbol="C_t2",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "adjustment",
                "Factor γ_a of GB 50003, 3.2.3, for example for small sections.",
                symbol="γ_a",
                required=False,
                default=1.0,
                default_reason="no reduction",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load",
                "Design axial load, for the check of a wall or pier.",
                unit="kN",
                symbol="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area",
                "Area of the wall or pier.",
                unit="m**2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slenderness",
                "Height to thickness ratio, for example from mechanical/J-1401.",
                symbol="β",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("strength", "Design compressive strength after the fire.", "MPa", "f_t"),
            Output("mean_strength", "Mean compressive strength after the fire.", "MPa", "f_tm"),
            Output("strength_left", "Share of the compressive strength left.", "1", "k_f"),
            Output("tension", "Design tensile strength along toothed joints.", "MPa", "f_tt"),
            Output("toothed_flexure", "Design bending tensile strength along toothed joints.", "MPa", "f_tm1"),
            Output("bed_flexure", "Design bending tensile strength across the bed joints.", "MPa", "f_tm2"),
            Output("shear", "Design shear strength.", "MPa", "f_tv"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Compression strength of the wall or pier with a central load.", "kN", "N_t"),
            Output("factor", "Buckling factor after the fire.", "1", "φ_t"),
        ),
        formulas=(
            "f_tm = 0.78·√(C_t1·f_1)·(1 + 0.07·C_t2·f_2)·k_2",
            "f_t = γ_a·f_tm·(1 - 1.645·0.17)/1.6; others: k·√(C_t2·f_2)·(1 - 1.645·0.20)/1.6",
            "N ≤ φ_t·f_t·A, φ_t = 1/(1 + α·β²)",
        ),
        assumptions=(
            "Fired solid or perforated bricks, or autoclaved bricks: factor 0.78 and square root of the brick strength.",
            "The step from mean to design strength is the one behind the tables of GB 50003: scatter 0.17 in compression and 0.20 else, γ_f = 1.6 for workmanship of class B. It gives back the values of its tables.",
            "Mortar between two grades gets the buckling value of the lower one.",
        ),
        limitations=(
            "T/CECS 252-2019 is a standard of an association, for the appraisal of buildings after a fire. The text that could be read does not show its tables for the shares left, so give them yourself.",
            "The bricks and the mortar near the fire are weaker than the mean. For a wall heated from one side look at the strength that is left layer by layer too.",
            "The load must be central. For an eccentric load use the design strength in mechanical/J-2001.",
        ),
        sources=(
            cecs252("J.0.1 to J.0.7", "Factors k_1 to k_5, α and k_2 for weak mortar; the buckling factor."),
            gb50003("4.1.5, B.0.1", "Mean, characteristic and design strength of masonry."),
        ),
        related=(
            "mechanical/J-1001",
            "mechanical/J-2001",
            "mechanical/J-4302",
            "mechanical/J-4509",
        ),
        formula=_formula,
    )
)
