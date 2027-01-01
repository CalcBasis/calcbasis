"""mechanical/J-3606 — headed anchor bolt in grouted masonry: tension and shear (US manual, 1992)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import PSI, US_SCOPE, US_STRENGTH, scope_error, tm5809

CALC_ID = "mechanical/J-3606"


_POUND = 0.0044482216152605  # kN


def _formula(v, ctx):
    bolt, deep, edge = v["diameter"] / 25.4, v["embedment"] / 25.4, v["edge_distance"] / 25.4
    if deep < 4.0 * bolt * (1.0 - 1e-9):
        raise scope_error(CALC_ID, "the embedment is less than 4 bolt diameters.", "Use a longer bolt.")
    if edge <= 1.5:
        raise scope_error(CALC_ID, "at 1.5 inch from the edge a bolt carries no shear.", "Move the bolt inward.")
    strength, yielding = v["masonry_strength"] / PSI, v["yield_strength"] / PSI
    area = math.pi * bolt**2 / 4.0
    masonry = 0.5 * math.pi * min(deep, edge) ** 2 * math.sqrt(strength)
    steel = 0.2 * area * yielding
    factor = min(1.0, (edge - 1.5) / (12.0 * bolt - 1.5))
    shear = factor * min(350.0 * (strength * area) ** 0.25, 0.12 * area * yielding)
    tension = min(masonry, steel)
    if v["bolt_spacing"] is not None and v["bolt_spacing"] < 2.0 * v["embedment"] * (1.0 - 1e-9):
        ctx.warn("cones_overlap", "The cones of two bolts overlap. The allowable tension must be reduced for that.")
    use = v["tension"] / (tension * _POUND) + v["shear"] / (shear * _POUND)
    if use > 1.0:
        ctx.warn("overloaded", "Tension and shear together are more than the bolt is allowed.")
    return {
        "utilization": use,
        "allowed_tension": tension * _POUND,
        "masonry_tension": masonry * _POUND,
        "steel_tension": steel * _POUND,
        "allowed_shear": shear * _POUND,
        "edge_factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Headed anchor bolt in grouted masonry: tension and shear (US manual, 1992)",
        version="1.0.0",
        summary="Allowable tension and shear of a headed anchor bolt grouted into masonry, from its embedment, edge distance and diameter.",
        keywords=(
            "anchor bolt",
            "headed bolt",
            "embedment",
            "edge distance",
            "pull-out",
            "锚栓",
            "预埋螺栓",
            "受拉",
            "受剪",
            "边距",
            "masonry",
            "砌体结构",
            "TM 5-809-3",
            "CMU",
            "concrete block",
        ),
        inputs=(
            Param("tension", "Tension on the bolt.", unit="kN", symbol="b_a", hard_min=0.0),
            Param("shear", "Shear on the bolt.", unit="kN", symbol="b_v", hard_min=0.0),
            Param(
                "diameter",
                "Diameter of the bolt.",
                unit="mm",
                symbol="d_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "embedment", "Embedment of the bolt.", unit="mm", symbol="l_b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "edge_distance",
                "Bolt to the edge of the masonry in the direction of the load.",
                unit="mm",
                symbol="l_be",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            US_STRENGTH,
            Param(
                "yield_strength",
                "Yield strength of the bolt.",
                unit="MPa",
                symbol="f_y",
                required=False,
                default=248.2,
                default_reason="36,000 psi, the steel of the tables",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolt_spacing",
                "Distance to the next bolt.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("allowed_tension", "Allowable tension.", "kN", "B_a"),
            Output("masonry_tension", "Tension the masonry allows.", "kN", "B_am"),
            Output("steel_tension", "Tension the bolt allows.", "kN", "B_as"),
            Output("allowed_shear", "Allowable shear.", "kN", "B_v"),
            Output("edge_factor", "Factor of the shear for the edge distance.", "1", "c_e"),
        ),
        formulas=(
            "B_a = min(0.5·π·l²·√f_m, 0.2·A_b·f_y), l = min(l_b, l_be)",
            "B_v = c_e·min(350·(f_m·A_b)^(1/4), 0.12·A_b·f_y)",
            "c_e = (l_be - 1.5 in)/(12·d_b - 1.5 in) ≤ 1, u = b_a/B_a + b_v/B_v (lb, in, psi)",
        ),
        assumptions=(
            "The manual prints only tables. The formulas here give every value of its tables, to the rounding of the print.",
            "The bolt is grouted in solidly with at least 1 inch of grout around it.",
            "Tension and shear are added in a straight line. This rule is ours, the manual does not give one.",
            "No rise for wind or earthquakes.",
        ),
        limitations=(
            US_SCOPE,
            "Plate, headed and bent bar bolts only. The manual warns against expansion anchors between main parts of the structure.",
            "A bolt near a cell without grout counts as near an edge.",
        ),
        sources=(
            tm5809(
                "5-7, Tables 5-12 to 5-14, Figure 5-5",
                "Allowable tension and shear of bolts and the rule for small edge distances.",
            ),
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Formulas behind the tables",
                note="A cone of 45 degrees in tension and shares of the yield strength, matched to all 70 values of the three tables.",
            ),
        ),
        related=(
            "mechanical/J-3602",
            "mechanical/J-1111",
        ),
        formula=_formula,
    )
)
