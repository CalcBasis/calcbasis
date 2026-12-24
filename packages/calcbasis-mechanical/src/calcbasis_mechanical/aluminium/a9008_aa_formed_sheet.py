"""mechanical/A-9008 — trapezoidal sheet in bending (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._aa1967 import (
    AA_NOTE,
    COMPRESSIVE_YIELD,
    MODULUS,
    STRUCTURE,
    TEMPER,
    TENSION_FACTOR,
    aa1967,
    allowable,
    compare,
    factor,
)
from ._en1999 import EPS, choice, load, need, positive

CALC_ID = "mechanical/A-9008"


def _formula(v, ctx):
    share = v["web_height"] / (3.0 * v["flange_width"])
    t = v["thickness"]
    flange = allowable("16", v["flange_width"] / t, v)[0]
    web = allowable("18" if v["web_stiffener"] == "no" else "19", v["web_height"] / t, v)[0]
    compression = (flange + web * share) / (1.0 + share)
    out = {"allowable_stress": compression, "flange_stress": flange, "web_stress": web}
    moments = [compression * v["compression_modulus"]]
    if v["tensile_yield"] is not None:
        yield_factor = factor("yield", v["structure"])
        fracture = need(v, "tensile_ultimate", "The tension side") / (
            v["tension_factor"] * factor("ultimate", v["structure"])
        )
        tension_flange = min(v["tensile_yield"] / yield_factor, fracture)
        width = need(v, "tension_flange_width", "The tension side")
        tension_share = v["web_height"] / (3.0 * width)
        tension = (tension_flange + min(1.30 * v["tensile_yield"] / yield_factor, 1.42 * fracture) * tension_share) / (
            1.0 + tension_share
        )
        if width > v["flange_width"] * (1.0 + EPS):
            tension = min(tension, allowable("16", width / t, v)[0])
        out["tension_stress"] = tension
        moments.append(tension * need(v, "tension_modulus", "The tension side"))
    out["allowable_moment"] = min(moments) / 1.0e6
    if v["moment"] is not None:
        compare(ctx, out, v["moment"], out["allowable_moment"], "moment")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Trapezoidal aluminium sheet in bending (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable stresses and moment of formed trapezoidal aluminium sheet, averaged over flange and "
            "web, by the 1967 US specification."
        ),
        keywords=(
            "aluminum trapezoidal formed sheet beam",
            "aluminum roofing siding allowable moment 1967",
            "formed sheet weighted average stress",
            "铝合金 美标 压型铝板 受弯",
            "压型铝板 加权平均应力 美标",
        ),
        inputs=(
            positive("flange_width", "Clear width of the compression flange of one rib.", "mm", "b"),
            positive("web_height", "Flat width of the web, along its slope.", "mm", "h"),
            positive("thickness", "Thickness of the sheet.", "mm", "t"),
            choice(
                "web_stiffener",
                "yes if the web has a lengthwise stiffener as in A-5303.",
                "no",
                "yes",
                default="no",
                default_reason="Plain webs.",
            ),
            positive(
                "compression_modulus",
                "Section modulus of the compression side, for the width you check.",
                "mm**3",
                "S_c",
            ),
            COMPRESSIVE_YIELD,
            TEMPER,
            MODULUS,
            STRUCTURE,
            positive("tensile_yield", "For the tension side: tensile yield strength.", "MPa", "F_ty", required=False),
            positive("tensile_ultimate", "For the tension side: tensile strength.", "MPa", "F_tu", required=False),
            positive(
                "tension_flange_width",
                "For the tension side: clear width of the tension flange.",
                "mm",
                "b_t",
                required=False,
            ),
            positive("tension_modulus", "For the tension side: section modulus.", "mm**3", "S_t", required=False),
            TENSION_FACTOR,
            load("moment", "Bending moment on the same width.", "kN*m", "M", required=False),
        ),
        outputs=(
            Output("allowable_moment", "Allowable moment.", "kN*m", "M_a"),
            Output("utilization", "Moment over allowable moment; at most 1.", "1", "U"),
            Output("allowable_stress", "Average allowable compressive stress.", "MPa", "F_ba"),
            Output("flange_stress", "Allowable stress of the compression flange.", "MPa", "F_bf"),
            Output("web_stress", "Allowable stress of the web in bending.", "MPa", "F_bh"),
            Output("tension_stress", "Average allowable tensile stress.", "MPa", "F_bt"),
        ),
        formulas=(
            "F_ba = (F_bf + F_bh·h/(3·b))/(1 + h/(3·b))",
            "F_bf: flange held along both edges, F_bh: web in bending (A-3204)",
            "tension: the same average with the values of A-3201 (structural and solid) and b_t",
            "b_t > b: F_bt also at most the compressive value of a flange of width b_t",
            "M_a = min(F_ba·S_c, F_bt·S_t)",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            AA_NOTE,
            "Without the tensile strengths only the compression side is checked.",
            "Bearing of the webs on supports and deflection need their own checks (A-9104, A-3702).",
            ("The limit for wide tension flanges covers their tendency to curl towards the neutral axis."),
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Sections 4.7.2 and 4.7.3", "Trapezoidal formed sheet beams."),),
        related=(
            "mechanical/A-1608",
            "mechanical/A-3204",
            "mechanical/A-9102",
            "mechanical/A-9110",
        ),
        formula=_formula,
    )
)
