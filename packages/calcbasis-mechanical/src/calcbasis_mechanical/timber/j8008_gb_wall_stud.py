"""mechanical/J-8008 — wall stud under vertical load and wind (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_E_K, GB_SCOPE, GB_WOOD, gb50005, gb_bent_column, gb_column_factor, missing

CALC_ID = "mechanical/J-8008"


def _formula(v, ctx):
    width, depth, span, pitch = v["stud_width"], v["stud_depth"], 1000.0 * v["length"], v["spacing"]
    force = v["wall_load"] * pitch  # N, from kN/m times mm
    moment = v["wind_load"] / 1000.0 * pitch * span**2 / 8.0
    offset = v["eccentricity"] or 0.05 * depth
    area, modulus = width * depth, width * depth**2 / 6.0
    push = force / (area * v["compressive_strength"])
    resistance = modulus * v["bending_strength"]
    phi = gb_column_factor(CALC_ID, v, span * math.sqrt(12.0) / depth)
    strength, stability = gb_bent_column(push, moment / resistance, force * offset / resistance, phi)
    if v["bare_stud"] == "yes":
        stability = max(stability, push / gb_column_factor(CALC_ID, v, span * math.sqrt(12.0) / width))
    sag = 0.0
    if v["service_wind"] > 0.0:
        if v["modulus"] is None:
            raise missing(CALC_ID, "the deflection needs modulus.", "Give the modulus of elasticity.")
        inertia = width * depth**3 / 12.0
        sag = 5.0 * v["service_wind"] / 1000.0 * pitch * span**4 / (384.0 * v["modulus"] * inertia)
    limit = span / (360.0 if v["finish"] == "rigid" else 250.0)
    use = max(strength, stability)
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The stud is not strong enough.")
    if sag > limit * (1.0 + 1e-9):
        ctx.warn("too_soft", "The stud bends too much under wind.")
    return {
        "utilization": use,
        "force": force / 1000.0,
        "moment": moment / 1e6,
        "strength_utilization": strength,
        "stability_utilization": stability,
        "stability_factor": phi,
        "eccentricity_used": offset,
        "deflection": sag,
        "deflection_utilization": sag / limit,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wall stud under vertical load and wind (GB 50005)",
        version="1.0.0",
        summary="Strength, buckling and bending under wind of a stud in a light timber frame wall, with the eccentricity that the standard asks for.",
        keywords=(
            "wall stud",
            "stud",
            "beam-column",
            "wind",
            "墙骨柱",
            "压弯",
            "偏心受压",
            "风荷载",
            "GB 50005",
            "timber",
            "light timber frame",
            "木结构",
            "轻型木结构",
        ),
        inputs=(
            GB_WOOD,
            Param("length", "Length of the stud.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "stud_width",
                "Width of the stud, along the wall.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stud_depth",
                "Depth of the stud, across the wall.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("spacing", "Spacing of the studs.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "wall_load",
                "Design vertical load on the wall per length.",
                unit="kN/m",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wind_load",
                "Design wind load on the wall, or other load across it, per area.",
                unit="kN/m**2",
                symbol="w",
                required=False,
                default=0.0,
                default_reason="inner wall",
                hard_min=0.0,
            ),
            Param(
                "eccentricity",
                "Initial eccentricity. Without it, or with 0, 0.05 times the depth.",
                unit="mm",
                symbol="e_0",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "compressive_strength",
                "Design compressive strength along the grain, with its adjustments.",
                unit="MPa",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Design bending strength, with its adjustments.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bare_stud",
                "yes: no panels on the stud, so it can buckle along the wall as well.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="panels on both sides hold it",
            ),
            Param(
                "service_wind",
                "Characteristic wind load per area. Brings the deflection.",
                unit="kN/m**2",
                symbol="w_k",
                required=False,
                default=0.0,
                default_reason="no deflection wanted",
                hard_min=0.0,
            ),
            Param(
                "modulus",
                "Modulus of elasticity for the deflection.",
                unit="MPa",
                symbol="E",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "finish",
                "rigid: brittle finish, limit l/360. flexible: limit l/250.",
                kind="choice",
                choices=("rigid", "flexible"),
                required=False,
                default="rigid",
                default_reason="plaster or gypsum board",
            ),
            Param(
                "compressive_strength_k",
                "Characteristic compressive strength from Annex E. Needed for dimension lumber and glulam.",
                unit="MPa",
                symbol="f_ck",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GB_E_K,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("force", "Compression in one stud.", "kN", "N"),
            Output("moment", "Moment from the load across the wall.", "kN*m", "M_0"),
            Output("strength_utilization", "Utilization of the section.", "1", "U_s"),
            Output(
                "stability_utilization",
                "Utilization for buckling across the wall, or along it if that is worse.",
                "1",
                "U_b",
            ),
            Output("stability_factor", "Stability factor across the wall.", "1", "φ"),
            Output("eccentricity_used", "Eccentricity that counts.", "mm", "e"),
            Output("deflection", "Deflection under the characteristic wind.", "mm", "w_s"),
            Output("deflection_utilization", "Deflection over its limit.", "1", "U_w"),
        ),
        formulas=(
            "N = n·s, M_0 = w·s·l²/8, e = max(e_0, 0.05·h if e_0 = 0)",
            "U_s = N/(A·f_c) + (M_0 + N·e)/(W·f_m)",
            "U_b = N/(φ·φ_m·A·f_c)",
            "φ_m = (1 - k)²·(1 - k_0)",
            "w_s = 5·w_k·s·l⁴/(384·E·I) ≤ l/360 or l/250",
        ),
        assumptions=(
            "Both ends are hinged, so the effective length is the length of the stud.",
            "Panels on both sides keep the stud from buckling along the wall.",
            "The studs share the load of the wall evenly.",
        ),
        limitations=(
            GB_SCOPE,
            "Give strengths with all their factors: size, load, moisture and shared action.",
            "Check the bearing on the plates, which often governs, with mechanical/J-6007.",
        ),
        sources=(gb50005("9.3.1 to 9.3.3, 5.1.4, 5.3.2, Table 4.3.15", "Studs as beam-columns with hinged ends."),),
        related=(
            "mechanical/J-6202",
            "mechanical/J-8005",
            "mechanical/J-6007",
            "mechanical/J-5004",
        ),
        formula=_formula,
    )
)
