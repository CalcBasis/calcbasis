"""mechanical/R-2805 — Seismic beam: shear force from plastic hinges (EN 1998-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    check_range,
    en1998_1,
    en_tension,
)

CALC_ID = "mechanical/R-2805"


def _formula(v, ctx):
    high = v["ductility_class"] == "high"
    extra = 1.2 if high else 1.0
    span = v["clear_span"]
    own = v["load"] * span / 2.0
    left, right = extra * min(1.0, v["column_ratio_1"]), extra * min(1.0, v["column_ratio_2"])
    # hinges with tension at the top of one end and at the bottom of the other
    first = (left * v["top_strength_1"] + right * v["bottom_strength_2"]) / span
    second = (left * v["bottom_strength_1"] + right * v["top_strength_2"]) / span
    ends = ((own + first, own - second), (own + second, own - first))
    result = {
        "gravity_shear": own,
        "largest_shear_1": ends[0][0],
        "smallest_shear_1": ends[0][1],
        "largest_shear_2": ends[1][0],
        "smallest_shear_2": ends[1][1],
        "shear_ratio_1": ends[0][1] / ends[0][0],
        "shear_ratio_2": ends[1][1] / ends[1][0],
        "overstrength": extra,
    }
    given = [v[name] for name in ("width", "effective_depth", "concrete_strength", "yield_strength")]
    if any(item is not None for item in given):
        if None in given:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the check for sloping bars needs width, effective_depth, concrete_strength and yield_strength.",
                hint="Give all four, or none of them.",
            )
        if not high:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the check for sloping bars is only for high ductility.",
                hint="Leave out width, effective_depth, concrete_strength and yield_strength.",
            )
        b, d, f, fy = given
        check_range("en1992", f, fy, CALC_ID)
        for number, (most, least) in enumerate(ends, 1):
            ratio = least / most
            bars = 0.0
            if ratio < -0.5:
                limit = (2.0 + ratio) * en_tension(f) * b * d / 1e3
                result[f"shear_limit_{number}"] = limit
                force = max(most, -least)
                if force > limit * (1.0 + 1e-9):
                    bars = 0.5 * force * 1e3 / (2.0 * fy / 1.15 * math.sin(math.pi / 4.0))
                    ctx.warn(
                        f"sloping_bars_{number}",
                        f"End {number} needs sloping bars in two directions for half of the shear force.",
                    )
            result[f"sloping_bars_{number}"] = bars
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Seismic beam: shear force from plastic hinges (EN 1998-1)",
        version="1.0.0",
        summary="Largest and smallest shear forces at both ends of a beam when plastic hinges form, for buildings of medium or high ductility, to EN 1998-1, 5.4.2.2 and 5.5.2.1.",
        keywords=(
            "capacity design",
            "plastic hinge",
            "seismic beam",
            "shear force",
            "overstrength",
            "inclined reinforcement",
            "DCM",
            "DCH",
            "EN 1998",
            "Eurocode 8",
            "欧标抗震梁",
            "能力设计剪力",
            "强剪弱弯",
        ),
        inputs=(
            Param(
                "ductility_class",
                "Ductility class of the building: medium (DCM) or high (DCH).",
                kind="choice",
                choices=("medium", "high"),
            ),
            positive("clear_span", "Clear span of the beam between the columns.", "m", "l_cl"),
            not_negative("load", "Load along the beam in the seismic case, g + ψ_2·q.", "kN/m", "w"),
            positive("top_strength_1", "Moment strength at end 1 with tension at the top.", "kN*m", "M_t1"),
            positive("bottom_strength_1", "Moment strength at end 1 with tension at the bottom.", "kN*m", "M_b1"),
            positive("top_strength_2", "Moment strength at end 2 with tension at the top.", "kN*m", "M_t2"),
            positive("bottom_strength_2", "Moment strength at end 2 with tension at the bottom.", "kN*m", "M_b2"),
            Param(
                "column_ratio_1",
                "Sum of the moment strengths of the columns over that of the beams at the joint of end 1. Above 1 the beam yields first, and 1 counts.",
                unit="1",
                symbol="r_1",
                default=1.0,
                default_reason="the beam yields first, as in a building with strong columns",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "column_ratio_2",
                "The same ratio at the joint of end 2.",
                unit="1",
                symbol="r_2",
                default=1.0,
                default_reason="the beam yields first, as in a building with strong columns",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "width",
                "High ductility only: width of the web, to check if sloping bars are needed.",
                "mm",
                "b_w",
                False,
            ),
            positive("effective_depth", "High ductility only: effective depth of the beam.", "mm", "d", False),
            Param(
                "concrete_strength",
                "High ductility only: characteristic cylinder strength of the concrete.",
                unit="MPa",
                symbol="f_ck",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "High ductility only: characteristic yield strength of the sloping bars.",
                unit="MPa",
                symbol="f_yk",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("largest_shear_1", "Largest shear force at end 1.", "kN", "V_max1"),
            Output(
                "smallest_shear_1", "Smallest shear force at end 1. Negative if it changes direction.", "kN", "V_min1"
            ),
            Output("largest_shear_2", "Largest shear force at end 2.", "kN", "V_max2"),
            Output("smallest_shear_2", "Smallest shear force at end 2.", "kN", "V_min2"),
            Output("gravity_shear", "Shear force at the ends from the load alone.", "kN", "V_g"),
            Output("shear_ratio_1", "Smallest over largest shear force at end 1.", "1", "ζ_1"),
            Output("shear_ratio_2", "Smallest over largest shear force at end 2.", "1", "ζ_2"),
            Output("overstrength", "Factor for bars that are stronger than planned.", "1", "γ_Rd"),
            Output(
                "shear_limit_1",
                "Shear force at end 1 above which sloping bars are needed, if the force almost reverses.",
                "kN",
                "V_s1",
            ),
            Output("shear_limit_2", "The same at end 2.", "kN", "V_s2"),
            Output("sloping_bars_1", "Sloping bars at 45 degrees at end 1, in each direction.", "mm**2", "A_s1"),
            Output("sloping_bars_2", "The same at end 2.", "mm**2", "A_s2"),
        ),
        formulas=(
            "V_g = w·l_cl/2",
            "V_max1 = V_g + γ_Rd·(ρ_1·M_t1 + ρ_2·M_b2)/l_cl",
            "V_min1 = V_g − γ_Rd·(ρ_1·M_b1 + ρ_2·M_t2)/l_cl",
            "V_max2 = V_g + γ_Rd·(ρ_1·M_b1 + ρ_2·M_t2)/l_cl",
            "V_min2 = V_g − γ_Rd·(ρ_1·M_t1 + ρ_2·M_b2)/l_cl",
            "ρ_1 = min(1, r_1), ρ_2 = min(1, r_2), γ_Rd = 1.0 for DCM, 1.2 for DCH",
            "ζ_1 = V_min1/V_max1, ζ_2 = V_min2/V_max2",
            "DCH, ζ < −0.5: V_s = (2 + ζ)·f_ctd·b_w·d, f_ctd = 0.7·f_ctm/1.5",
            "V > V_s: A_s1 = 0.5·V/(2·f_yd·sin 45°), V = max(V_max, −V_min), f_yd = f_yk/1.15",
        ),
        assumptions=(
            "Plastic hinges form at both ends of the beam, or in the columns if those are weaker.",
            "The load is even along the beam.",
        ),
        limitations=(
            "Uses the values that EN 1998-1 recommends. A National Annex may change them.",
            "The ratio of columns to beams can differ between the two directions of shaking. Then use the larger one.",
            "The links for these forces follow from EN 1992-1-1. In the end zones of DCH beams the struts count at 45 degrees.",
            "The rules are for primary beams that rest on columns. An end on another beam may use the moment of the analysis.",
        ),
        sources=(
            en1998_1("5.4.2.2", "Capacity shear force of beams."),
            en1998_1("5.5.2.1", "Factor for high ductility."),
            en1998_1("5.5.3.1.2", "Sloping bars for forces that reverse."),
        ),
        related=(
            "mechanical/R-2806",
            "mechanical/R-4509",
            "mechanical/R-2502",
            "mechanical/R-2801",
        ),
        formula=_formula,
    )
)
