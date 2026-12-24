"""mechanical/R-5602 — Concrete column with a concrete-filled steel tube inside (GB/T 51446)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, not_negative, positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    STIRRUP_STEEL,
    cube,
    gb50010,
    stirrup_strength,
)
from ._prestress import (
    release_strength,
)

CALC_ID = "mechanical/R-5602"
gbt51446 = _read(
    "GB/T 51446-2021, Technical standard for concrete-filled steel tubular hybrid structures",
    _MOHURD,
    2021,
    _LIBRARY + "23b51f2394.html",
)


def _formula(v, ctx):
    d, t, b, h = v["tube_diameter"], v["tube_wall"], v["width"], v["height"]
    if 2.0 * t >= d or d >= min(b, h):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tube does not fit.",
            hint="The tube must lie inside the column, and its wall must be thinner than its radius.",
        )
    yielding = v["tube_yield"]
    core = math.pi / 4.0 * (d - 2.0 * t) ** 2
    steel = math.pi / 4.0 * d**2 - core
    share = steel / core
    strength = release_strength(cube(v["core_concrete"]), CALC_ID)[0]
    confine = share * yielding / strength
    slender = 150.0 * 235.0 / yielding
    problems = (
        (
            d < 200.0 * (1.0 - 1e-9) or t < 4.0 * (1.0 - 1e-9),
            "the tube needs a diameter of at least 200 mm and a wall of at least 4 mm",
        ),
        (
            not 25.0 * (1.0 - 1e-9) <= d / t <= slender * (1.0 + 1e-9),
            f"D/t is {d / t:.3g} and must lie between 25 and {slender:.3g}",
        ),
        (
            not 0.06 * (1.0 - 1e-9) <= share <= 0.20 * (1.0 + 1e-9),
            f"the steel ratio of the tube is {share:.3g} and must lie between 0.06 and 0.20",
        ),
        (
            not 0.6 * (1.0 - 1e-9) <= confine <= 4.0 * (1.0 + 1e-9),
            f"the confinement factor is {confine:.3g} and must lie between 0.6 and 4.0",
        ),
    )
    for wrong, text in problems:
        if wrong:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: {text}.",
                hint="GB/T 51446 only covers tubes inside these limits. Change the tube or the concrete in it.",
            )
    tube = (1.14 + 1.02 * confine) * strength / v["safety_factor"]
    inside = steel + core
    outside = b * h - math.pi / 4.0 * d**2 - v["bar_area"]
    if outside <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there is no concrete outside the tube.",
            hint="Check bar_area, width and height.",
        )
    bar = STEEL[v["steel"]][1]
    press_out = CONCRETE[v["concrete"]][0] * outside + min(bar, 400.0) * v["bar_area"]
    press_in = tube * inside
    pull_out = bar * v["bar_area"]
    pull_in = (1.1 - 0.4 * share) * steel * v["tube_strength"]
    result = {
        "steel_ratio": share,
        "confinement": confine,
        "tube_section_strength": tube,
        "tube_compression": press_in / 1000.0,
        "compression_strength": 0.9 * (press_out + press_in) / 1000.0,
        "tension_strength": (pull_out + pull_in) / 1000.0,
        "tube_share": 100.0 * press_in / (press_out + press_in),
    }
    if (v["tie_area"] is None) != (v["tie_spacing"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the shear strength needs tie_area and tie_spacing.",
            hint="Give both, or leave both out.",
        )
    if v["tie_area"] is not None:
        ratio = 100.0 * v["bar_area"] / (b * h - math.pi / 4.0 * d**2)
        if ratio > 2.5:
            ctx.warn("bars_capped", "Only 2.5 % of bars count for the shear strength.")
        ties = v["tie_area"] / (b * v["tie_spacing"])
        out = (
            0.45
            * outside
            * math.sqrt(
                (2.0 + 60.0 * min(ratio, 2.5) / 100.0)
                * math.sqrt(cube(v["concrete"]))
                * ties
                * stirrup_strength(v["stirrup_steel"])
            )
        )
        shear = (0.422 + 0.313 * share**2.33) * confine**0.134 * tube
        into = 0.9 * (0.97 + 0.2 * math.log(confine)) * inside * shear
        result |= {"outer_shear": out / 1000.0, "tube_shear": into / 1000.0, "shear_strength": (out + into) / 1000.0}
    if v["axial_force"] is not None:
        result["utilization"] = 100.0 * v["axial_force"] / result["compression_strength"]
        if result["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("too_weak", "The force is above the strength in compression.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Concrete column with a concrete-filled steel tube inside (GB/T 51446)",
        version="1.0.0",
        summary="Strength in axial compression, axial tension and shear of a concrete column that holds one concrete-filled steel tube in its core, to GB/T 51446-2021.",
        keywords=(
            "concrete-encased CFST",
            "concrete-filled steel tube",
            "composite column",
            "steel tube",
            "confinement factor",
            "GB/T 51446",
            "钢管混凝土加劲混合结构",
            "钢管混凝土叠合柱",
            "叠合柱",
            "内置钢管",
            "约束效应系数",
        ),
        inputs=(
            positive("width", "Side of the column across the shear force.", "mm", "b"),
            positive("height", "Side of the column along the shear force.", "mm", "h"),
            CONCRETE_GRADE,
            BARS,
            not_negative("bar_area", "Area of all bars along the column.", "mm**2", "A_l"),
            positive("tube_diameter", "Outer diameter of the steel tube.", "mm", "D"),
            positive("tube_wall", "Wall of the steel tube.", "mm", "t"),
            Param(
                "core_concrete", "Strength grade of the concrete in the tube.", kind="choice", choices=tuple(CONCRETE)
            ),
            Param(
                "tube_yield",
                "Yield strength of the steel of the tube, such as 355 MPa for Q355.",
                unit="MPa",
                symbol="f_y",
                hard_min=235.0,
                hard_max=460.0,
            ),
            positive(
                "tube_strength",
                "Design strength of the steel of the tube (GB 50017), such as 305 MPa for Q355 up to 16 mm.",
                "MPa",
                "f",
            ),
            Param(
                "safety_factor",
                "Material factor of the filled tube: 1.20 for buildings, power towers and ports, 1.40 for road bridges.",
                unit="1",
                symbol="γ_sc",
                default=1.2,
                default_reason="buildings",
                hard_min=1.0,
                hard_max=2.0,
            ),
            positive("tie_area", "Area of all tie legs along the shear force in one layer.", "mm**2", "A_sv", False),
            positive("tie_spacing", "Spacing of the ties.", "mm", "s", False),
            STIRRUP_STEEL,
            not_negative("axial_force", "Design compression to check.", "kN", "N", False),
        ),
        outputs=(
            Output("steel_ratio", "Steel ratio of the tube.", "1", "α_s"),
            Output("confinement", "Confinement factor of the tube.", "1", "ξ"),
            Output(
                "tube_section_strength", "Design strength of the filled tube over its whole section.", "MPa", "f_sc"
            ),
            Output("tube_compression", "Strength of the filled tube in compression.", "kN", "N_cfst"),
            Output("compression_strength", "Strength of the short column in axial compression.", "kN", "N_0"),
            Output("tension_strength", "Strength in axial tension.", "kN", "N_t"),
            Output("tube_share", "Part of the compression that the filled tube carries.", "percent", "n_c"),
            Output("outer_shear", "Shear strength of the concrete outside with its ties.", "kN", "V_rc"),
            Output("tube_shear", "Shear strength of the filled tube.", "kN", "V_cfst"),
            Output("shear_strength", "Both together.", "kN", "V_u"),
            Output("utilization", "Force over the strength.", "percent", "η"),
        ),
        formulas=(
            "α_s = A_s/A_c, ξ = A_s·f_y/(A_c·f_ck)",
            "f_sc = (1.14 + 1.02·ξ)·f_ck/γ_sc",
            "N_cfst = f_sc·(A_s + A_c)",
            "N_0 = 0.9·(f_c·A_oc + f'_l·A_l + N_cfst)",
            "N_t = f_l·A_l + (1.1 − 0.4·α_s)·A_s·f",
            "V_rc = 0.45·A_oc·√((2 + 60·ρ)·√f_cu·ρ_sv·f_yv)",
            "f_sv = (0.422 + 0.313·α_s^2.33)·ξ^0.134·f_sc, V_cfst = 0.9·(0.97 + 0.2·ln ξ)·(A_s + A_c)·f_sv",
            "V_u = V_rc + V_cfst",
        ),
        assumptions=(
            "The outer concrete A_oc is the column less the tube and less the bars.",
            "The steel ratio of the ties is ρ_sv = A_sv/(b·s). The bars count with ρ = A_l/(b·h − π·D²/4), at most 2.5 %.",
            "The tube stands in the middle of the section.",
        ),
        limitations=(
            "Follows GB/T 51446-2021. Check that no newer edition is in force before use.",
            "Strength of the section only. A slender column needs the check of 7.3 of the standard with its buckling factor.",
            "Axial force with bending is not covered. Use 7.2.2 of the standard or a fibre model.",
            "Columns with four or six tubes have other rules and are not covered.",
            "Table 4.2.2 of the standard pairs the grade of the concrete in the tube with the grade of the steel. Check it there.",
            "The load on the empty tube while concrete is cast must stay below 35 % of its buckling stress (7.1.2).",
        ),
        sources=(
            gbt51446(
                "5.2.1, 5.2.2, 7.1.4, 7.2.1, 7.2.6 and 7.7.1 to 7.7.3", "Filled tube, compression, tension and shear."
            ),
            gb50010("4.1.4 and 4.2.3", "Design strengths."),
        ),
        related=(
            "mechanical/R-5601",
            "mechanical/R-4001",
            "mechanical/R-4105",
        ),
        formula=_formula,
    )
)
