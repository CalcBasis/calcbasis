"""mechanical/C-1415 — Crack width of a slab in bending (EN 1992, Hong Kong, IS 456)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import SCOPE_EN, code_param, en1992, en_mean_tension, hk_concrete, is456, strength_param
from ._gb import positive, zero

CALC_ID = "mechanical/C-1415"
SCOPE = SCOPE_EN
STEEL_MODULUS = 200000.0


def _formula(v, ctx):
    code, f = v["code"], v["concrete_strength"]
    b, h, bar, spacing, cover = 1000.0, v["thickness"], v["bar_diameter"], v["bar_spacing"], v["cover"]
    d = h - cover - bar / 2.0
    if d <= 0.0 or spacing < bar:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars do not fit into the slab.",
            hint="Check thickness, cover, bar_diameter and bar_spacing, all in the same unit.",
        )
    steel = math.pi * bar**2 / 4.0 * b / spacing
    if code == "en1992":
        modulus = 22000.0 * ((f + 8.0) / 10.0) ** 0.3 / (1.0 + v["creep_coefficient"])
    elif code == "hk2013":
        modulus = (3.46 * math.sqrt(f) + 3.21) * 1000.0 / 2.0
    else:
        modulus = 5000.0 * math.sqrt(f) / (1.0 + v["creep_coefficient"])
    ratio = STEEL_MODULUS / modulus
    k = ratio * steel / b
    x = -k + math.sqrt(k**2 + 2.0 * k * d)
    stress = 1e6 * v["moment"] / (steel * (d - x / 3.0))
    if code == "en1992":
        tension = en_mean_tension(f)
        depth = min(2.5 * (h - d), (h - x) / 3.0, h / 2.0)
        share = steel / (b * depth)
        kt = 0.4 if v["duration"] == "long" else 0.6
        exact = 1.0 + STEEL_MODULUS / (22000.0 * ((f + 8.0) / 10.0) ** 0.3) * share
        strain = max(stress - kt * tension / share * exact, 0.6 * stress) / STEEL_MODULUS
        k1 = 0.8 if v["bar_surface"] == "ribbed" else 1.6
        gap = 3.4 * cover + k1 * 0.5 * 0.425 * bar / share
        if spacing > 5.0 * (cover + bar / 2.0):
            gap = max(gap, 1.3 * (h - x))
            ctx.warn(
                "wide_spacing", "The bars are further apart than 5·(c + φ/2), so the crack spacing is 1.3·(h − x)."
            )
        crack = gap * strain
        extra = {"crack_spacing": gap}
    else:
        reach = math.hypot(spacing / 2.0, cover + bar / 2.0) - bar / 2.0
        grip = 1.5 if code == "hk2013" and v["allowed_width"] <= 0.1 * (1.0 + 1e-9) else 1.0
        outer = stress / STEEL_MODULUS * (h - x) / (d - x)
        strain = max(outer - grip * b * (h - x) ** 2 / (3.0 * STEEL_MODULUS * steel * (d - x)), 0.0)
        crack = 3.0 * reach * strain / (1.0 + 2.0 * (reach - cover) / (h - x))
        extra = {"bar_distance": reach}
        if strain == 0.0:
            ctx.warn("not_cracked", "The mean strain is not above zero, so the section stays without cracks.")
    if stress > 0.8 * v["steel_strength"] * (1.0 + 1e-9):
        ctx.warn(
            "steel_stress_high",
            "The steel stress is above 0.8 of its yield strength, where the formulas stop and wide cracks must be expected.",
        )
    if crack > v["allowed_width"] * (1.0 + 1e-9):
        ctx.warn(
            "crack_too_wide",
            f"The crack width of {crack:.3g} mm is above the limit of {v['allowed_width']:.3g} mm. Use more or thinner bars.",
        )
    return {
        "crack_width": crack,
        "utilization": 100.0 * crack / v["allowed_width"],
        "steel_stress": stress,
        "neutral_axis": x,
        "mean_strain": 1000.0 * strain,
        "steel_area": steel,
        "effective_depth": d,
        "modular_ratio": ratio,
        **extra,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crack width of a slab in bending (EN 1992, Hong Kong, IS 456)",
        version="1.0.0",
        summary="Crack width of a rectangular slab or footing section in bending by EN 1992-1-1, the Hong Kong concrete code or IS 456, with the steel stress of the cracked section.",
        keywords=(
            "crack width",
            "serviceability",
            "EN 1992 crack control",
            "Hong Kong concrete code",
            "IS 456 Annex F",
            "cracked section",
            "modular ratio",
            "slab",
            "footing",
            "裂缝宽度",
            "欧标裂缝",
            "香港规范裂缝",
            "开裂截面",
            "弹性模量比",
            "裂缝间距",
        ),
        inputs=(
            code_param(("en1992", "hk2013", "is456")),
            strength_param(),
            positive("steel_strength", "Characteristic yield strength of the bars.", "MPa", "f_yk"),
            positive(
                "moment",
                "Moment per metre of width under the service load: quasi-permanent for EN 1992, characteristic for the other two.",
                "kN*m/m",
                "M",
            ),
            positive("thickness", "Thickness of the slab or footing.", "mm", "h"),
            positive("cover", "Cover to these bars.", "mm", "c"),
            positive("bar_diameter", "Diameter of the bars.", "mm", "φ"),
            positive("bar_spacing", "Distance between the bars, centre to centre.", "mm", "s"),
            zero(
                "creep_coefficient",
                "Creep coefficient of the concrete, for EN 1992 and IS 456. Hong Kong halves the modulus instead.",
                "1",
                "φ_c",
                "no creep, which as a rule gives the wider crack",
            ),
            Param(
                "duration",
                "Duration of the load for EN 1992.",
                kind="choice",
                choices=("long", "short"),
                default="long",
                default_reason="service load of a building",
            ),
            Param(
                "bar_surface",
                "Surface of the bars, for EN 1992.",
                kind="choice",
                choices=("ribbed", "plain"),
                default="ribbed",
                default_reason="usual bars in foundations",
            ),
            Param(
                "allowed_width",
                "Largest crack width that is allowed.",
                unit="mm",
                symbol="w_lim",
                default=0.2,
                default_reason="IS 456 for concrete in the ground; EN 1992 and Hong Kong allow 0.3 mm",
                hard_min=0.05,
                hard_max=0.4,
            ),
        ),
        outputs=(
            Output("crack_width", "Crack width at the surface.", "mm", "w_k"),
            Output("utilization", "Crack width over the limit.", "percent", "η"),
            Output("steel_stress", "Steel stress of the cracked section.", "MPa", "σ_s"),
            Output("neutral_axis", "Depth of the compression zone.", "mm", "x"),
            Output("mean_strain", "Mean strain behind the crack width, in thousandths.", "1", "ε_m"),
            Output("crack_spacing", "Largest crack spacing of EN 1992.", "mm", "s_r"),
            Output(
                "bar_distance",
                "Distance from the surface midway between two bars to the nearest bar, Hong Kong and IS 456.",
                "mm",
                "a_cr",
            ),
            Output("steel_area", "Steel per metre of width.", "mm**2/m", "A_s"),
            Output("effective_depth", "Effective depth.", "mm", "d"),
            Output("modular_ratio", "Modulus of steel over that of concrete.", "1", "α_e"),
        ),
        formulas=(
            "b·x²/2 = α_e·A_s·(d − x), σ_s = M/(A_s·(d − x/3)), d = h − c − φ/2",
            "en1992: w_k = s_r·ε_m, s_r = 3.4·c + 0.425·k_1·k_2·φ/ρ_p",
            "en1992: ε_m = (σ_s − k_t·f_ctm/ρ_p·(1 + α_e·ρ_p))/E_s ≥ 0.6·σ_s/E_s",
            "en1992: ρ_p = A_s/(b·min(2.5·(h − d), (h − x)/3, h/2))",
            "hk2013, is456: w_k = 3·a_cr·ε_m/(1 + 2·(a_cr − c)/(h − x))",
            "hk2013, is456: ε_m = (σ_s/E_s − b·(h − x)/(3·E_s·A_s))·(h − x)/(d − x)",
            "a_cr = √((s/2)² + (c + φ/2)²) − φ/2",
        ),
        assumptions=(
            "Plane sections stay plane, and the concrete in tension carries nothing in the cracked section. There is no compression steel.",
            "Hong Kong: for a limit of 0.1 mm the tension of the concrete counts 1.5 times, as equation 7.2(a) says.",
            "EN 1992: the short-term modulus of the concrete is used in the strain formula; k_2 is 0.5 for bending.",
        ),
        limitations=(
            SCOPE,
            "Hong Kong and IS 456 give the width midway between two bars, the widest place of a slab. The corner of a beam needs its own check.",
            "Cracks from shrinkage and heat are not covered; see C-9506.",
            "Hong Kong adds half of the shrinkage strain when it is above 0.0006.",
        ),
        sources=(
            en1992("7.3.1, 7.3.2 (3) and 7.3.4", "Crack spacing, strain difference and limits."),
            hk_concrete("3.1.5, 7.2.1 and 7.2.3", "Crack width at the surface, limits and modulus."),
            is456("35.3.2 and Annex F", "Crack width at the surface and limits."),
        ),
        related=(
            "mechanical/C-1414",
            "mechanical/C-1405",
            "mechanical/C-4306",
        ),
        formula=_formula,
    )
)
