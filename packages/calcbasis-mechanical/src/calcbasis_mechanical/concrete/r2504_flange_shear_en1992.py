"""mechanical/R-2504 — Shear between the web and the flange of a beam (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    ALPHA_CC,
    BAR_STRENGTH,
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
    en_cot,
    en_softening,
    en_tension,
)

CALC_ID = "mechanical/R-2504"


def _formula(v, ctx):
    f, fy, thick, length = v["concrete_strength"], v["yield_strength"], v["flange_thickness"], v["length"]
    check_range("en1992", f, fy, CALC_ID)
    if v["side_share"] > 50.0 and v["flange"] == "compression":
        ctx.warn(
            "large_share",
            "More than half of the flange force is on one side of the web. This happens only with a flange on one side.",
        )
    force = v["moment_change"] * 1e6 / v["lever_arm"] * v["side_share"] / 100.0
    stress = force / (thick * length)
    design = v["long_term_factor"] * f / v["concrete_factor"]
    strength = en_softening(f) * design
    top = 2.0 if v["flange"] == "compression" else 1.25
    cot = en_cot(stress / strength, 0.0, top)
    if cot is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the struts in the flange would crush. The shear stress of {stress:.4g} MPa is above {strength / 2.0:.4g} MPa.",
            hint="Use a thicker flange or stronger concrete.",
        )
    steel = fy / 1.15
    small = 0.4 * en_tension(f, v["concrete_factor"])
    by_shear = stress * thick / (steel * cot)
    bending = v["bending_steel"] / 1e3
    if stress <= small * (1.0 + 1e-9):
        needed = bending
        ctx.warn("no_extra_steel", "The shear stress is so small that the bars for bending of the slab are enough.")
    else:
        needed = max(by_shear, by_shear / 2.0 + bending)
    return {
        "transverse_steel": needed * 1e3,
        "steel_by_shear": by_shear * 1e3,
        "shear_stress": stress,
        "side_force": force / 1e3,
        "free_stress": small,
        "cot_used": cot,
        "strut_angle": math.degrees(math.atan(1.0 / cot)),
        "strut_utilization": 100.0 * stress * (1.0 + cot**2) / (cot * strength),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear between the web and the flange of a beam (EN 1992-1-1)",
        version="1.0.0",
        summary="Longitudinal shear where the flange of a T-beam or box beam meets its web, and the bars across it, to EN 1992-1-1, 6.2.4.",
        keywords=(
            "web flange shear",
            "longitudinal shear",
            "T-beam flange",
            "transverse reinforcement",
            "flange strut",
            "EN 1992",
            "Eurocode 2",
            "翼缘与腹板纵向受剪",
            "T形梁翼缘",
            "横向钢筋",
        ),
        inputs=(
            Param(
                "flange",
                "compression: the bending moment presses the flange. tension: it pulls the flange, as over a support.",
                kind="choice",
                choices=("compression", "tension"),
            ),
            positive(
                "moment_change",
                "Change of the design moment over the length, from one end of it to the other.",
                "kN*m",
                "ΔM",
            ),
            positive(
                "length",
                "Length along the beam. At most half the distance between the points of zero and of largest moment, and not more than the distance between point loads.",
                "mm",
                "Δx",
            ),
            positive("lever_arm", "Lever arm between the flange force and the other chord.", "mm", "z"),
            Param(
                "side_share",
                "Share of the flange force that lies on one side of the web. For a flange in compression it is the width of this side over the whole effective width, if the stress block stays in the flange. For a flange in tension it is the share of the bars beside the web.",
                unit="percent",
                symbol="κ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            positive("flange_thickness", "Thickness of the flange at the web.", "mm", "h_f"),
            CYLINDER,
            BAR_STRENGTH,
            zero(
                "bending_steel",
                "Bars that the slab needs across the beam for its own bending, per metre.",
                "mm**2/m",
                "a_b",
                "only the shear",
            ),
            ALPHA_CC,
            SAFETY,
        ),
        outputs=(
            Output(
                "transverse_steel",
                "Bars across the joint of flange and web, per metre of beam, both layers together.",
                "mm**2/m",
                "a_st",
            ),
            Output("steel_by_shear", "Bars for the shear alone.", "mm**2/m", "a_sf"),
            Output("shear_stress", "Shear stress in the joint.", "MPa", "v_Ed"),
            Output("side_force", "Force that goes into this side of the flange over the length.", "kN", "ΔF_d"),
            Output("free_stress", "Stress up to which no extra bars are needed.", "MPa", "v_0"),
            Output("cot_used", "Slope of the struts in the flange.", "1", "c"),
            Output("strut_angle", "Angle of these struts to the beam.", "deg", "θ_f"),
            Output("strut_utilization", "Stress over the strength of the struts.", "percent", "η_c"),
        ),
        formulas=(
            "v_Ed = ΔF_d/(h_f·Δx), ΔF_d = κ·ΔM/z",
            "a_sf = v_Ed·h_f/(f_yd·c), f_yd = f_yk/1.15",
            "c = cot θ_f, 1.0 ≤ c ≤ 2.0 for compression, 1.0 ≤ c ≤ 1.25 for tension; the largest c with η_c ≤ 1",
            "η_c = v_Ed·(1 + c²)/(c·ν·f_cd), ν = 0.6·(1 − f_ck/250), f_cd = α_cc·f_ck/γ_c",
            "v_0 = 0.4·f_ctd, f_ctd = 0.7·f_ctm/γ_c",
            "v_Ed > v_0: a_st = max(a_sf, a_sf/2 + a_b)",
            "v_Ed ≤ v_0: a_st = a_b",
        ),
        assumptions=("Struts in the flange and bars across it form a truss, and the shear is even over the length.",),
        limitations=(
            SCOPE_EN,
            "Repeat it for each length between the support and midspan. The first one at the support is mostly the worst.",
            "Anchor the bars across the joint on both sides, and the bars of a tension flange beyond the strut, see 6.2.4 (7).",
            "For a steel beam with a concrete slab see mechanical/G-7511.",
        ),
        sources=(en1992("6.2.4", "Shear between web and flanges."),),
        related=(
            "mechanical/R-2501",
            "mechanical/R-2502",
            "mechanical/R-6503",
            "mechanical/G-7511",
        ),
        formula=_formula,
    )
)
