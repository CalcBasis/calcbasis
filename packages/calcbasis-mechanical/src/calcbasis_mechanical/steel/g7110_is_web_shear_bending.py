"""mechanical/G-7110 — shear and bending in the web of cold-formed beams, IS 801:1975."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._is801 import KSC, NOTE_LOADS, POS, SP_6_5, is_801, refuse, yield_param

CALC_ID = "mechanical/G-7110"


def _formula(v, ctx):
    t, h, fy = v["thickness"], v["web_height"], v["yield_strength"] / KSC
    ratio = h / t
    limit = 200.0 if v["load_introduction"] == "stiffened" else 150.0
    if ratio > limit:
        raise refuse(
            CALC_ID,
            "out_of_scope",
            f"h/t = {ratio:.0f} is above the limit {limit:.0f} of 5.2.4.",
            "Use a thicker web, or stiffeners at loads and reactions (limit 200).",
        )
    border = 4590.0 / math.sqrt(fy)
    buckling = 1275.0 * math.sqrt(fy) / ratio if ratio <= border else 5_850_000.0 / ratio**2
    allowed_shear = min(buckling, 0.4 * fy)
    web_bending = 36_560_000.0 / ratio**2
    allowed_bending = min(web_bending, 0.6 * fy)
    area = v["web_count"] * h * t
    shear = v["shear_force"] * 1e3 / area / KSC
    bending = v["bending_stress"] / KSC
    combined = math.hypot(bending / web_bending, shear / buckling)
    use = max(shear / allowed_shear, bending / allowed_bending, combined)
    if use > 1.0:
        ctx.warn("web_exceeded", f"The web is used to {use:.2f} times what the code allows.")
    return {
        "utilization": use,
        "allowable_shear_stress": allowed_shear * KSC,
        "allowable_shear_force": allowed_shear * KSC * area / 1e3,
        "allowable_bending_stress": allowed_bending * KSC,
        "shear_utilization": shear / allowed_shear,
        "bending_utilization": bending / allowed_bending,
        "combined_utilization": combined,
        "shear_stress": shear * KSC,
        "web_slenderness": ratio,
        "shear_border": border,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Web shear and bending of cold-formed beams (IS 801)",
        version="1.0.0",
        summary=(
            "Allowable shear stress and bending stress of the flat web of a cold-formed beam and their interaction, by the "
            "Indian standard IS 801:1975, which follows the 1968 AISI specification."
        ),
        keywords=(
            "IS 801 web shear",
            "cold-formed beam shear strength",
            "light gauge web shear buckling allowable stress",
            "combined bending and shear in web",
            "h/t limit cold-formed web",
            "冷弯型钢 腹板 抗剪",
            "弯剪相互作用 冷弯薄壁",
        ),
        inputs=(
            Param("web_height", "Clear distance between flanges along the web.", unit="mm", symbol="h", **POS),
            Param("thickness", "Base steel thickness of one web sheet.", unit="mm", symbol="t", **POS),
            Param(
                "web_count",
                "Number of web sheets that share the shear force.",
                symbol="n",
                whole=True,
                default=1,
                default_reason="One web sheet.",
                hard_min=1,
                hard_max=100,
            ),
            yield_param(),
            Param("shear_force", "Shear force on the section.", unit="kN", symbol="V", hard_min=0.0),
            Param(
                "bending_stress",
                "Compressive bending stress at the junction of flange and web, at the same section.",
                unit="MPa",
                symbol="f_bw",
                hard_min=0.0,
            ),
            Param(
                "load_introduction",
                "stiffened if stiffeners or cleats carry loads and reactions into the web; h/t may then reach 200.",
                kind="choice",
                choices=("unstiffened", "stiffened"),
                default="unstiffened",
                default_reason="The lower limit of 150.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest of shear, bending and combination.", "1", "U"),
            Output("allowable_shear_stress", "Allowable average shear stress.", "MPa", "F_v"),
            Output("allowable_shear_force", "Allowable shear force of all webs.", "kN", "V_a"),
            Output("allowable_bending_stress", "Allowable bending stress in the web.", "MPa", "F_bw"),
            Output("shear_utilization", "Shear stress over allowable stress.", "1", "U_v"),
            Output("bending_utilization", "Bending stress over allowable stress.", "1", "U_b"),
            Output("combined_utilization", "Combined bending and shear.", "1", "U_c"),
            Output("shear_stress", "Average shear stress.", "MPa", "f_v", intermediate=True),
            Output("web_slenderness", "Web height over thickness.", "1", "h/t", intermediate=True),
            Output("shear_border", "h/t where elastic shear buckling starts.", "1", "h/t,lim", intermediate=True),
        ),
        formulas=(
            "F_v = 1275·√F_y/(h/t) ≤ 0.40·F_y",
            "F_v = 5850000/(h/t)²",
            "F_bw = 36560000/(h/t)² ≤ 0.60·F_y",
            "f_v = V/(n·h·t)",
            "U_c = √[(f_bw/F_bw)² + (f_v/F_v)²]",
        ),
        assumptions=(
            "The constants take stresses in kgf/cm²; the calculation converts them.",
            "The second formula for F_v applies above h/t = 4590/√F_y.",
            "In U_c the caps 0.40 F_y and 0.60 F_y are left off, as the code says.",
            NOTE_LOADS,
        ),
        limitations=(
            "Webs without transverse stiffeners between the supports; tension field action is not used.",
            "Web crippling is a separate check, mechanical/G-7109.",
            "This is the allowable stress method of 1975, not the current AISI S100.",
        ),
        sources=(is_801("5.2.4, 6.4"), SP_6_5),
        related=("mechanical/G-7109", "mechanical/G-7104", "mechanical/G-7007"),
        formula=_formula,
    )
)
