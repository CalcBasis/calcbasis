"""mechanical/V-2302 — thickness of a bolted circular flat cover (blind flange), ASME VIII-1 UG-34."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .v2002_cylinder_thickness import ALLOWABLE, CORROSION, JOINT_EFFICIENCY, PRESSURE, WITH_ALLOWANCE

CALC_ID = "mechanical/V-2302"

FACTOR = 0.3  # C for a bolted cover with a full gasket reaction circle (Figure UG-34, sketches (j) and (k))

UG34 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-34 (unstayed flat heads and "
    "covers), equation (2)",
    license_status="method_cited",
    note="UG-34(c)(2), equation (2): t = d·√(C·P/(S·E) + 1.9·W·h_G/(S·E·d³)) with C = 0.3 for a cover bolted "
    "outside a gasket, checked for the operating condition (W the operating bolt load, S at design "
    "temperature) and for gasket seating (P = 0, W the seating bolt load, S at ambient temperature). The "
    "second term is the bending stress of the edge moment W·h_G spread over the circumference, "
    "6·W·h_G/(π·d·t²), with 6/π = 1.9. On 2026-12-17 the first term and C = 0.30 were checked against a public "
    "worked example and the form of the bolt term against the same page; on 2026-12-22 equation (2) as a "
    "whole was found printed in a public calculation report, and the two conditions (operating, and gasket "
    "seating with P = 0) in a public design guide (kezareng.com). The code text was not read.",
    url="https://industrialmonitordirect.com/blogs/knowledgebase/asme-ug-34-unstayed-flat-head-thickness-calculation",
)


def _formula(v, ctx):
    p, d, hg = v["design_pressure"], v["gasket_reaction_diameter"], v["gasket_moment_arm"]
    e = v["joint_efficiency"]
    se = v["allowable_stress"] * e
    se_ambient = v["allowable_stress_ambient"] * e
    operating = d * math.sqrt(FACTOR * p / se + 1.9 * v["bolt_load_operating"] * hg / (se * d**3))
    seating = d * math.sqrt(1.9 * v["bolt_load_seating"] * hg / (se_ambient * d**3))
    required = max(operating, seating)
    return {
        "required_thickness": required,
        "thickness_with_allowance": required + v["corrosion_allowance"],
        "thickness_operating": operating,
        "thickness_seating": seating,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bolted circular flat cover thickness (ASME VIII-1)",
        version="1.0.0",
        summary=(
            "Minimum thickness of a circular flat cover or blind flange bolted outside its gasket by ASME "
            "VIII-1 UG-34 equation (2): pressure bending plus the edge moment of the bolt load, for the "
            "operating condition and for gasket seating."
        ),
        keywords=(
            "bolted flat cover",
            "blind flange thickness",
            "UG-34",
            "ASME VIII-1",
            "gasket seating",
            "bolt load",
            "flat cover with gasket moment",
            "螺栓连接平盖",
            "法兰盖厚度",
            "盲板厚度",
            "垫片力矩",
        ),
        inputs=(
            PRESSURE,
            Param(
                "gasket_reaction_diameter",
                "Diameter d at the location of the gasket load reaction (G of the flange rules).",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gasket_moment_arm",
                "Radial distance h_G from the bolt circle to the gasket load reaction, (bolt circle − G)/2.",
                unit="mm",
                symbol="h_G",
                hard_min=0.0,
            ),
            Param(
                "bolt_load_operating",
                "Total bolt load W for the operating condition (W_m1 of the flange rules).",
                unit="N",
                symbol="W_o",
                hard_min=0.0,
            ),
            Param(
                "bolt_load_seating",
                "Total bolt load W for gasket seating, (A_m + A_b)·S_a/2 of the flange rules.",
                unit="N",
                symbol="W_g",
                hard_min=0.0,
            ),
            ALLOWABLE,
            Param(
                "allowable_stress_ambient",
                "Allowable stress of the cover material at ambient temperature, for gasket seating.",
                unit="MPa",
                symbol="S_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            JOINT_EFFICIENCY,
            CORROSION,
        ),
        outputs=(
            Output("required_thickness", "Minimum thickness, the larger of the two conditions.", "mm", "t"),
            WITH_ALLOWANCE,
            Output("thickness_operating", "Thickness for the operating condition.", "mm", "t_o"),
            Output("thickness_seating", "Thickness for gasket seating.", "mm", "t_g"),
        ),
        formulas=(
            "t_o = d·√(0.3·P/(S·E) + 1.9·W_o·h_G/(S·E·d³))",
            "t_g = d·√(1.9·W_g·h_G/(S_a·E·d³))",
            "t = max(t_o, t_g), t_m = t + c",
        ),
        assumptions=(
            "Circular cover of uniform thickness with the gasket entirely inside the bolt circle.",
            "The bolt loads come from the flange design (ASME VIII-1 Appendix 2); they are inputs here.",
            "E is the efficiency of a welded joint within the cover; 1 for a cover cut from one plate.",
        ),
        limitations=(
            "Full-face gaskets, covers grooved for a gasket and covers with openings follow other rules.",
            "The flange the cover is bolted to is not checked.",
        ),
        sources=(UG34,),
        formula=_formula,
    )
)
