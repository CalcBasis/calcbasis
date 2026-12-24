"""mechanical/R-2003 — Limit depth of the compressed zone and stress in the bars (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    ALONG,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    cube,
    gb50010,
    need_together,
    stress_block,
)

CALC_ID = "mechanical/R-2003"


def _formula(v, ctx):
    grade, kind = v["concrete"], v["steel"]
    strength, modulus, zero_stress = v["strength"], v["modulus"], v["zero_stress"]
    if kind in STEEL:
        if strength is not None or modulus is not None or zero_stress is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: strength, modulus and zero_stress go only with no_yield_point or prestressed.",
                hint="Leave them out for HPB300, HRB400 and HRB500.",
            )
        _, strength, modulus = STEEL[kind]
        zero_stress = 0.0
    else:
        if strength is None or modulus is None or (kind == "prestressed" and zero_stress is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {kind} needs strength and modulus, and prestressed also zero_stress.",
                hint="Take them from Tables 4.2.3 and 4.2.5 and from the prestress after losses.",
            )
        if kind != "prestressed":
            zero_stress = 0.0
    if zero_stress >= strength:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: zero_stress must be below strength.",
            hint="It is the stress of the tendon when the concrete beside it has no stress.",
        )
    alpha, beta = stress_block(grade)
    strain = 0.0033 - max(cube(grade) - 50.0, 0.0) * 1e-5
    limit = beta / (1.0 + (0.0 if kind in STEEL else 0.002 / strain) + (strength - zero_stress) / (modulus * strain))
    result = {
        "limit_depth": limit,
        "ultimate_strain": strain,
        "block_depth_factor": beta,
        "block_stress_factor": alpha,
        "largest_ratio": 100.0 * limit * alpha * CONCRETE[grade][0] / strength,
    }
    depth, x = v["bar_depth"], v["block_depth"]
    if depth is not None:
        result["limit_block"] = limit * depth
    if x is not None and need_together(
        CALC_ID,
        "The stress needs the place of the bars and the depth of the stress block.",
        bar_depth=depth,
        block_depth=x,
    ):
        plane = modulus * strain * (beta * depth / x - 1.0) + zero_stress
        line = (strength - zero_stress) / (limit - beta) * (x / depth - beta) + zero_stress
        lowest = (
            zero_stress - v["compressive_strength"]
            if kind == "prestressed" and v["compressive_strength"] is not None
            else -strength
        )
        if kind == "prestressed" and v["compressive_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the stress of a tendon needs compressive_strength.",
                hint="Design strength f'_py of Table 4.2.3-2.",
            )
        result["neutral_axis"] = x / beta
        result["steel_stress"] = min(max(plane, lowest), strength)
        result["steel_stress_linear"] = min(max(line, lowest), strength)
        if x > limit * depth * (1.0 + 1e-9):
            ctx.warn("steel_not_yielding", "The bars do not reach their design strength in tension.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Limit depth of the compressed zone and stress in the bars (GB/T 50010)",
        version="1.0.0",
        summary="Largest relative depth of the stress block for which the tension steel still yields, and the stress in a layer of bars for a known depth of the block, to GB/T 50010, 6.2.7 and 6.2.8, for ordinary and prestressed steel.",
        keywords=(
            "limit depth",
            "balanced section",
            "relative depth of compression zone",
            "steel stress",
            "neutral axis",
            "ultimate strain",
            "界限受压区高度",
            "相对界限受压区高度",
            "ξb",
            "钢筋应力",
            "平截面假定",
            "超筋",
            "大小偏心界限",
            "GB 50010",
        ),
        inputs=(
            CONCRETE_GRADE,
            Param(
                "steel",
                "Grade of the bars, or no_yield_point for cold worked bars, or prestressed for tendons.",
                kind="choice",
                choices=(*STEEL, "no_yield_point", "prestressed"),
            ),
            positive(
                "strength", "Design strength in tension, for no_yield_point and prestressed.", "MPa", "f_y", False
            ),
            positive("modulus", "Elastic modulus, for no_yield_point and prestressed.", "MPa", "E_s", False),
            not_negative(
                "zero_stress",
                "Stress in the tendon when the concrete beside it is free of stress (10.1.6).",
                "MPa",
                "σ_p0",
                False,
            ),
            positive(
                "compressive_strength",
                "Design strength of the tendon in compression, for its stress.",
                "MPa",
                "f'_py",
                False,
            ),
            positive("bar_depth", "Distance from the compressed edge to this layer of bars.", "mm", "h_0i", False),
            positive("block_depth", "Depth of the stress block, to get the stress in the bars.", "mm", "x", False),
        ),
        outputs=(
            Output("limit_depth", "Largest relative depth x/h_0 for which the steel yields.", "1", "ξ_b"),
            Output("limit_block", "Largest depth of the stress block for this layer.", "mm", "x_b"),
            Output("steel_stress", "Stress in the bars from plane strains, tension positive.", "MPa", "σ_s"),
            Output("steel_stress_linear", "Stress from the simpler straight line (6.2.8-3).", "MPa", "σ_l"),
            Output("neutral_axis", "Depth of the neutral axis.", "mm", "x_n"),
            Output(
                "largest_ratio",
                "Tension steel over b·h_0 at the limit, for a rectangle without compression steel.",
                "percent",
                "ρ_max",
            ),
            Output("ultimate_strain", "Largest strain of the concrete.", "1", "ε_cu"),
            Output("block_depth_factor", "Depth of the stress block over the depth of the neutral axis.", "1", "β_1"),
            Output("block_stress_factor", "Stress of the block over f_c.", "1", "α_1"),
        ),
        formulas=(
            "ε_cu = 0.0033 − (f_cu,k − 50)·10⁻⁵ ≤ 0.0033",
            "ξ_b = β_1/(1 + ε_r/ε_cu + (f_y − σ_p0)/(E_s·ε_cu)), ε_r = 0 with a yield point, else 0.002",
            "x_b = ξ_b·h_0i, x_n = x/β_1",
            "σ_s = E_s·ε_cu·(β_1·h_0i/x − 1) + σ_p0, −f_y ≤ σ_s ≤ f_y",
            "σ_l = (f_y − σ_p0)/(ξ_b − β_1)·(x/h_0i − β_1) + σ_p0, same limits",
            "ρ_max = ξ_b·α_1·f_c/f_y",
            "tendon: lower limit σ_p0 − f'_py",
        ),
        assumptions=(
            ALONG,
            "The concrete at the edge reaches its largest strain.",
        ),
        limitations=(
            SCOPE,
            "With several kinds of tension steel the smallest limit depth counts.",
            "The largest ratio holds for ordinary bars. In an earthquake GB 55008 sets lower limits for the ends of frame beams.",
            "Columns with an axial force need the equations of 6.2.17.",
        ),
        sources=(gb50010("6.2.1, 6.2.6, 6.2.7 and 6.2.8", "Strains, stress block, limit depth and steel stress."),),
        related=(
            "mechanical/C-1401",
            "mechanical/R-2002",
            "mechanical/C-1403",
        ),
        formula=_formula,
    )
)
