"""mechanical/G-6314 — bearing strength of surfaces in contact, AISC 360 section J7."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import BASIS, REQUIRED, finish

CALC_ID = "mechanical/G-6314"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J7 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter J, section J7 (bearing strength)",
    publisher="AISC",
    license_status="method_cited",
    section="J7, equations J7-1, J7-2M and J7-3M",
    note="φ = 0.75, Ω = 2.00. Finished surfaces, pins in reamed, drilled or bored holes, bolts or rods that "
    "pass completely through an unstiffened box or HSS member, and ends of fitted bearing stiffeners: "
    "R_n = 1.8·F_y·A_pb. Expansion rollers and rockers (SI form, F_y in MPa, l_b and d in mm, R_n in "
    "N): d ≤ 630 mm, R_n = 1.2·(F_y − 90)·l_b·d/20; d > 630 mm, R_n = 30.2·(F_y − 90)·l_b·√d/20. Method "
    "cited; text not reproduced. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as "
    "revised in January 2025) on 2026-12-25.",
)


def _formula(v, ctx):
    fy = v["yield_strength"]
    if v["surface"] == "finished":
        if v["bearing_area"] is None:
            raise CalcError(
                "invalid_value",
                "Finished surfaces need the projected bearing area.",
                hint="Enter bearing_area (for a pin: diameter times plate thickness).",
            )
        out = {"nominal_strength": 1.8 * fy * v["bearing_area"] / 1000.0}
    else:
        if v["roller_diameter"] is None or v["bearing_length"] is None:
            raise CalcError(
                "invalid_value",
                "Rollers and rockers need the diameter and the bearing length.",
                hint="Enter roller_diameter and bearing_length.",
            )
        if fy <= 90.0:
            raise CalcError(
                "out_of_scope",
                "The roller equations need F_y above 90 MPa.",
                hint="Check the yield stress.",
            )
        d, lb = v["roller_diameter"], v["bearing_length"]
        if d <= 630.0:
            rn = 1.2 * (fy - 90.0) * lb * d / 20.0
        else:
            rn = 30.2 * (fy - 90.0) * lb * math.sqrt(d) / 20.0
        out = {"nominal_strength": rn / 1000.0, "strength_per_length": rn / lb}
    return finish(out, v, ctx, 0.75, 2.00)


register(
    Calculation(
        id=CALC_ID,
        name="Bearing strength of finished surfaces, pins, rollers and rockers (AISC 360 J7)",
        version="1.1.0",
        summary=(
            "Bearing (local compressive yielding) strength of steel surfaces in contact by AISC 360 section J7: "
            "R_n = 1.8·F_y·A_pb for finished surfaces, pins in reamed, drilled or bored holes and fitted "
            "bearing stiffeners, and the roller and rocker equations for expansion bearings. φ = 0.75 and "
            "Ω = 2.00."
        ),
        keywords=(
            "AISC 360 J7",
            "bearing strength",
            "milled surface bearing 1.8 Fy Apb",
            "pin bearing",
            "expansion roller rocker bearing",
            "LRFD",
            "ASD",
            "美标",
            "端面承压",
            "铣平端",
            "销孔承压",
            "滚轴支座",
            "摇轴支座",
        ),
        inputs=(
            Param(
                "surface",
                "finished: finished surfaces, pins in reamed, drilled or bored holes, ends of fitted bearing "
                "stiffeners. roller: expansion rollers and rockers.",
                kind="choice",
                choices=("finished", "roller"),
            ),
            Param(
                "yield_strength",
                "Specified minimum yield stress (of the weaker part in contact). No default.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            BASIS,
            Param(
                "bearing_area",
                "Projected area in bearing (finished surfaces).",
                unit="mm**2",
                symbol="A_pb",
                required=False,
                **_POS,
            ),
            Param(
                "roller_diameter",
                "Diameter of the roller or rocker.",
                unit="mm",
                symbol="d",
                required=False,
                **_POS,
            ),
            Param(
                "bearing_length",
                "Length of bearing of the roller or rocker.",
                unit="mm",
                symbol="l_b",
                required=False,
                **_POS,
            ),
            REQUIRED,
        ),
        outputs=(
            Output("available_strength", "φ·R_n (LRFD) or R_n/Ω (ASD).", "kN", "R_c"),
            Output("nominal_strength", "Nominal bearing strength.", "kN", "R_n"),
            Output("utilization", "R_r/R_c, when the required strength is given.", "1"),
            Output("strength_per_length", "R_n/l_b for rollers.", "N/mm", intermediate=True),
        ),
        formulas=(
            "Finished surfaces, pins, fitted stiffeners: R_n = 1.8·F_y·A_pb",
            "Rollers, d ≤ 630 mm: R_n = 1.2·(F_y − 90)·l_b·d/20",
            "Rollers, d > 630 mm: R_n = 30.2·(F_y − 90)·l_b·√d/20",
            "R_c = 0.75·R_n (LRFD) or R_n/2.00 (ASD)",
        ),
        assumptions=("The roller equations are the SI forms: F_y in MPa, l_b and d in mm, R_n in N.",),
        limitations=("Bearing at bolt holes is in section J3.11 and on concrete in J8; neither is covered here.",),
        sources=(AISC_J7,),
        related=("mechanical/G-5301",),
        formula=_formula,
    )
)
