"""mechanical/C-6306 — Drilled displacement pile (screw pile that pushes the soil aside), FHWA GEC 8."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec8, not_negative, positive

CALC_ID = "mechanical/C-6306"
SCOPE = "Follows FHWA GEC 8, 5.4.2, for piles of 0.36 to 0.46 m in sand and gravel with up to 40 % fines."


def _formula(v, ctx):
    cone = v["test"] == "cpt"
    top = 20.0 if cone else 50.0
    d = v["diameter"]
    side = 0.0
    cut = False
    for row in v["layers"]:
        grade = row["grading"]
        if grade > 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: grading goes from 0 to 1.",
                hint="0 for uniform, rounded grains, 1 for well graded, angular grains.",
            )
        cut = cut or row["reading"] > top * (1.0 + 1e-9)
        reading = min(row["reading"], top)
        unit = (10.0 if cone else 5.0) * reading + 50.0 * grade
        side += math.pi * d * row["thickness"] * min(unit, 160.0 + 50.0 * grade)
    if cut or v["tip_reading"] > top * (1.0 + 1e-9):
        ctx.warn(
            "reading_cut",
            f"Readings above {top:g} are counted as {top:g}{' MPa' if cone else ' blows'}, where the correlation ends.",
        )
    grade = v["tip_grading"]
    tip = min(v["tip_reading"], top)
    unit_tip = min((400.0 if cone else 190.0) * tip + 1340.0 * grade, 7200.0 + 1420.0 * grade)
    end = unit_tip * math.pi * d**2 / 4.0
    total = side + end
    if not 0.36 * (1.0 - 1e-9) <= d <= 0.46 * (1.0 + 1e-9):
        ctx.warn("diameter", "The tests behind the method used piles of 0.36 to 0.46 m.")
    result = {"ultimate_resistance": total, "side_resistance": side, "tip_resistance": end, "unit_tip": unit_tip}
    safety = v["safety_factor"]
    if safety is not None:
        result["allowable_load"] = total / safety
        if v["load"] is not None:
            use = 100.0 * v["load"] * safety / total
            result["utilization"] = use
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn("overloaded", f"The load is {use:.4g} % of the allowable one.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Drilled displacement pile (screw pile that pushes the soil aside), FHWA GEC 8",
        version="1.0.0",
        summary="Side and tip resistance of a drilled displacement pile in sand and gravel from SPT blow counts or cone resistance, by the method of NeSmith in FHWA GEC 8, 5.4.2.",
        keywords=(
            "把土挤开的螺旋桩",
            "screw pile that pushes the soil aside",
            "drilled displacement pile",
            "screw pile",
            "auger pressure grouted displacement",
            "NeSmith",
            "SPT",
            "CPT",
            "side shear",
            "end bearing",
            "CFA pile",
            "挤土螺旋桩",
            "螺旋挤土灌注桩",
            "双向螺旋挤土桩",
            "标准贯入",
            "静力触探",
            "桩侧阻力",
            "桩端阻力",
            "GEC 8",
        ),
        inputs=(
            positive("diameter", "Diameter of the pile.", "m", "D"),
            Param(
                "test",
                "Test that gives the readings. spt: blow counts N60, not corrected for depth. cpt: cone resistance in MPa.",
                kind="choice",
                choices=("spt", "cpt"),
            ),
            Param(
                "layers",
                "Soil layers along the pile. Leave out the part that may be scoured.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param(
                        "thickness",
                        "Thickness of the layer.",
                        unit="m",
                        symbol="ΔL",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "reading",
                        "N60 of the layer, or its cone resistance in MPa.",
                        unit="1",
                        symbol="N",
                        hard_min=0.0,
                    ),
                    Param(
                        "grading",
                        "0 for uniform, rounded grains with up to 40 % fines, 1 for well graded, angular grains with up to 10 % fines, between them for soils in between.",
                        unit="1",
                        symbol="g",
                        hard_min=0.0,
                    ),
                ),
            ),
            not_negative(
                "tip_reading", "Mean reading from 4 diameters above to 4 diameters below the tip.", "1", "N_t"
            ),
            Param(
                "tip_grading",
                "Grading of the soil at the tip, 0 to 1 as in the table.",
                unit="1",
                symbol="g_t",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "safety_factor",
                "Safety factor. The example in the manual uses 2.5.",
                unit="1",
                symbol="F_S",
                hard_min=1.0,
                hard_max=10.0,
                required=False,
            ),
            positive("load", "Load on the pile.", "kN", "N_k", False),
        ),
        outputs=(
            Output("ultimate_resistance", "Ultimate resistance of the pile.", "kN", "R_T"),
            Output("side_resistance", "Side resistance.", "kN", "R_S"),
            Output("tip_resistance", "Tip resistance.", "kN", "R_B"),
            Output("unit_tip", "Unit tip resistance.", "kPa", "q_p"),
            Output("allowable_load", "Allowable load.", "kN", "R_all"),
            Output("utilization", "Load over allowable load.", "percent", "η"),
        ),
        formulas=(
            "SPT, kPa: f_s = 5·N + 50·g, N ≤ 50",
            "CPT, kPa: f_s = 10·q_c + 50·g, q_c in MPa, ≤ 20",
            "f_s ≤ 160 + 50·g",
            "SPT, kPa: q_p = 190·N_t + 1340·g_t",
            "CPT, kPa: q_p = 400·q_c + 1340·g_t",
            "q_p ≤ 7200 + 1420·g_t",
            "R_T = π·D·Σ f_s·ΔL + q_p·π·D²/4, R_all = R_T/F_S",
        ),
        assumptions=(
            "The auger pushes the soil into the wall of the hole, so sand and gravel get denser.",
            "Failure is at 25 mm of tip movement or when the curve gets steep.",
            "For soils between the two kinds a straight line is used, as the manual says.",
        ),
        limitations=(
            SCOPE,
            "The result depends a lot on the tool and the crew. The manual asks for load tests on the site.",
            "Not for clay. No gain from sand or stone added at the head of the hole (amelioration) is counted.",
            "The manual gives 0.05·N tsf and 0.005·N MPa; the second is 4 % higher and is used here.",
            "Closely spaced piles need a check of the group.",
        ),
        sources=(gec8("5.4.2, Equations 5.28 to 5.31", "Side and tip resistance, limits and example 5.8.2."),),
        related=(
            "mechanical/C-6305",
            "mechanical/C-6209",
            "mechanical/C-6901",
        ),
        formula=_formula,
    )
)
