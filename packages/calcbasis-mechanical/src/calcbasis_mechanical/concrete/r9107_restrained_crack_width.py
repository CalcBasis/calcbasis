"""mechanical/R-9107 — Crack width from restrained shrinkage and cooling (EN 1992-3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    BAR_STRENGTH,
    CYLINDER,
    ES,
    check_range,
    en1992,
    en_mean_tension,
    en_modulus,
)
from ._fire_en import (
    en1992_3,
    interpolate,
)

CALC_ID = "mechanical/R-9107"


def _formula(v, ctx):
    f, h, bar, cover = v["concrete_strength"], v["thickness"], v["bar_diameter"], v["cover"]
    check_range("en1992", f, v["yield_strength"], CALC_ID)
    if 2.0 * (cover + bar) >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the two layers of bars do not fit into the wall.",
            hint="Check cover, bar_diameter and thickness.",
        )
    ec = en_modulus(f)
    tension = v["tension_strength"] if v["tension_strength"] is not None else en_mean_tension(f)
    free = v["expansion"] * v["cooling"] / 1000.0 + v["shrinkage"]
    if free <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: cooling or shrinkage is needed.",
            hint="Enter the fall of the temperature or the shrinkage strain.",
        )
    held = v["restraint_factor"] * free
    stress = held / 1000.0 * ec / (1.0 + v["creep_coefficient"])
    face = math.pi * bar * bar / 4.0 * 1000.0 / v["bar_spacing"]
    ratio = 2.0 * face / (1000.0 * h)
    size = interpolate(((300.0, 1.0), (800.0, 0.65)), h)
    least = size * tension * h * 1000.0 / v["yield_strength"] / 2.0
    zone = min(2.5 * (cover + bar / 2.0), h / 2.0)
    local = face / (1000.0 * zone)
    gap = 3.4 * cover + 0.8 * 0.425 * bar / local
    if v["bar_spacing"] > 5.0 * (cover + bar / 2.0) * (1.0 + 1e-9):
        gap = max(gap, 1.3 * h)
        ctx.warn("wide_spacing", "The bars are farther apart than 5·(c + φ/2), so the crack spacing is taken as 1.3·h.")
    n = ES / ec
    if v["restraint"] == "one_edge":
        strain = held
    else:
        strain = 1000.0 * 0.5 * n * size * tension * (1.0 + 1.0 / (n * ratio)) / ES
    width = gap * strain / 1000.0
    if stress <= tension:
        ctx.warn(
            "may_not_crack",
            "The tension in the uncracked concrete stays below its mean strength, so the wall may not crack. The width holds if it does.",
        )
    if face < least * (1.0 - 1e-9):
        ctx.warn(
            "too_little_steel",
            "The bars are below the least steel. They would yield in the first crack, and the width would be larger than calculated.",
        )
    result = {
        "crack_width": width,
        "crack_spacing": gap,
        "crack_strain": strain,
        "free_strain": free,
        "held_strain": held,
        "concrete_stress": stress,
        "tension_strength_used": tension,
        "steel_per_face": face,
        "least_steel_per_face": least,
    }
    if v["restraint"] == "both_ends":
        result["steel_stress"] = size * tension / ratio
    if v["allowed_width"] is not None:
        result["utilization"] = 100.0 * width / v["allowed_width"]
        if width > v["allowed_width"] * (1.0 + 1e-9):
            ctx.warn(
                "crack_too_wide",
                "The crack is wider than allowed. Use thinner bars at a closer spacing, or let the concrete get less hot.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crack width from restrained shrinkage and cooling (EN 1992-3)",
        version="1.0.0",
        summary="Crack width of a wall that cannot shorten freely when it cools and shrinks, to EN 1992-3, Annexes L and M, with the least steel that keeps the cracks fine.",
        keywords=(
            "restrained shrinkage",
            "early thermal cracking",
            "restraint factor",
            "water tank",
            "wall on base",
            "crack width",
            "EN 1992-3",
            "Eurocode 2",
            "约束收缩",
            "温度裂缝",
            "约束系数",
            "水池",
            "裂缝宽度",
        ),
        inputs=(
            Param(
                "restraint",
                "one_edge: a wall cast on an older base that holds it along its foot. both_ends: a bay cast between two older parts that hold its ends.",
                kind="choice",
                choices=("one_edge", "both_ends"),
            ),
            Param(
                "restraint_factor",
                "Share of the free shortening that is held back. 0.5 just above a stiff base (Annex L).",
                unit="1",
                symbol="R_ax",
                default=0.5,
                default_reason="the value of Annex L beside the joint",
                hard_min=0.0,
                hard_max=1.0,
            ),
            not_negative(
                "cooling",
                "Fall of the temperature from the peak after casting to the coldest time that counts.",
                "K",
                "ΔT",
            ),
            zero(
                "shrinkage",
                "Shrinkage strain up to that time (mechanical/R-1102).",
                "mm/m",
                "ε_cs",
                "only cooling is counted",
            ),
            Param(
                "expansion",
                "Thermal expansion of the concrete.",
                unit="um/(m*K)",
                symbol="α_T",
                default=10.0,
                default_reason="the value of 3.1.3",
                hard_min=5.0,
                hard_max=15.0,
            ),
            positive("thickness", "Thickness of the wall.", "mm", "h"),
            positive("bar_diameter", "Diameter of the bars that cross the cracks.", "mm", "φ"),
            positive("bar_spacing", "Spacing of these bars in each face.", "mm", "s"),
            not_negative("cover", "Concrete cover of these bars.", "mm", "c"),
            CYLINDER,
            BAR_STRENGTH,
            positive(
                "tension_strength",
                "Mean tensile strength when the cracks form. Left out: the value at 28 days.",
                "MPa",
                "f_ct",
                False,
            ),
            zero(
                "creep_coefficient",
                "Creep coefficient, to relax the stress of the uncracked concrete.",
                "1",
                "φ_c",
                "no creep, which is safe",
            ),
            positive("allowed_width", "Largest crack width (mechanical/R-9106).", "mm", "w_lim", False),
        ),
        outputs=(
            Output("crack_width", "Crack width.", "mm", "w_k"),
            Output("utilization", "Crack width over its limit.", "percent", "η"),
            Output("crack_spacing", "Largest distance between cracks.", "mm", "s_r"),
            Output("crack_strain", "Strain that opens the cracks.", "mm/m", "ε_cr"),
            Output("free_strain", "Shortening of the wall if nothing held it.", "mm/m", "ε_free"),
            Output("held_strain", "Part of it that is held back.", "mm/m", "ε_r"),
            Output("concrete_stress", "Tension in the concrete if it did not crack.", "MPa", "σ_ct"),
            Output("tension_strength_used", "Mean tensile strength of the concrete.", "MPa", "f_ctm"),
            Output("steel_per_face", "Bars in each face.", "mm**2/m", "A_s"),
            Output("least_steel_per_face", "Least bars in each face.", "mm**2/m", "A_min"),
            Output("steel_stress", "Stress of the bars in the crack of a bay held at both ends.", "MPa", "σ_s"),
        ),
        formulas=(
            "ε_free = α_T·ΔT + ε_cs, ε_r = R_ax·ε_free",
            "σ_ct = ε_r·E_cm/(1 + φ_c)",
            "one_edge: ε_cr = ε_r",
            "both_ends: ε_cr = 0.5·α_e·k·f_ctm·(1 + 1/(α_e·ρ))/E_s, σ_s = k·f_ctm/ρ",
            "w_k = s_r·ε_cr",
            "s_r = 3.4·c + 0.8·0.425·φ/ρ_eff, ρ_eff = A_s/h_c, h_c = min(2.5·(c + φ/2), h/2)",
            "A_s = (π·φ²/4)/s, ρ = 2·A_s/h, α_e = E_s/E_cm",
            "A_min = 0.5·k·f_ctm·h/f_yk, k = 1 up to 300 mm, 0.65 from 800 mm, linear between",
            "η = w_k/w_lim",
        ),
        assumptions=(
            "The wall is pulled evenly over its thickness, and both faces have the same ribbed bars.",
            "With both ends held, each new crack relieves the wall. The width then depends on the strength of the concrete and not on the strain.",
        ),
        limitations=(
            "Uses the values that EN 1992-3 and EN 1992-1-1 recommend. A National Annex may change them.",
            "The annexes are for information. The code says that little is published on walls held along one edge.",
            "Above the base the restraint gets smaller. For a wall four times as long as high, Table L.1 gives 0.3 at the top.",
            "Water pressure and other loads open the cracks further and are not counted here.",
        ),
        sources=(
            en1992_3(
                "Annex L and Annex M, Expressions (L.1), (L.2) and (M.1) to (M.3)", "Strains and cracks from restraint."
            ),
            en1992("7.3.2, 7.3.4", "Least steel, crack spacing and width."),
        ),
        related=(
            "mechanical/R-9106",
            "mechanical/R-1102",
            "mechanical/R-2509",
            "mechanical/C-9504",
        ),
        formula=_formula,
    )
)
