"""mechanical/R-1106 — Tension from restrained shrinkage."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    en1992,
)
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-1106"


def _formula(v, ctx):
    kind = v["restraint"]
    soft = v["elastic_modulus"] / (1.0 + v["ageing_factor"] * v["creep_coefficient"])
    area = holder = None
    if kind == "share":
        share = v["restraint_factor"]
        if share is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: restraint share needs restraint_factor.",
                hint="0 is free, 1 is held completely.",
            )
    else:
        area, holder = v["area"], v["holder_area"]
        if area is None or holder is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this restraint needs area and holder_area.",
                hint="holder_area is the area of the old part or of the bars.",
            )
        stiff = v["holder_modulus"]
        if stiff is None:
            if kind == "older_part":
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: older_part needs holder_modulus.",
                    hint="Use the long-term modulus of the old concrete.",
                )
            stiff = 200000.0
        share = 1.0 / (1.0 + soft * area / (stiff * holder))
    strain = v["shrinkage"] / 1000.0
    stress = share * strain * soft
    use = 100.0 * stress / v["tensile_strength"]
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("cracks", "The tension is above the strength. The concrete cracks, so check the width of the cracks.")
    result = {
        "stress": stress,
        "utilization": use,
        "restraint_used": share,
        "adjusted_modulus": soft,
        "shrinkage_at_cracking": 1000.0 * v["tensile_strength"] / (share * soft) if share > 0.0 else None,
        "left_strain": 1000.0 * (1.0 - share) * strain,
    }
    if share <= 0.0:
        del result["shrinkage_at_cracking"]
    if holder is not None:
        result["force"] = stress * area / 1000.0
        result["holder_stress"] = stress * area / holder
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tension from restrained shrinkage",
        version="1.0.0",
        summary="Tension stress in concrete that wants to shrink but is held by an older part, by its own bars or by its supports, with creep, and a check whether it cracks.",
        keywords=(
            "restrained shrinkage",
            "restraint",
            "tension stress",
            "cracking",
            "creep relief",
            "shrinkage crack",
            "约束收缩",
            "收缩应力",
            "开裂判断",
            "约束系数",
            "徐变松弛",
        ),
        inputs=(
            Param(
                "restraint",
                "What holds the concrete: older_part beside it, own_bars inside it, or a known share.",
                kind="choice",
                choices=("older_part", "own_bars", "share"),
            ),
            positive(
                "shrinkage", "Free shrinkage strain. Add the strain from cooling if there is any.", "mm/m", "ε_cs"
            ),
            positive("elastic_modulus", "Modulus of elasticity of the concrete.", "MPa", "E_c"),
            positive("tensile_strength", "Tension strength of the concrete at this age.", "MPa", "f_t"),
            not_negative("creep_coefficient", "Creep coefficient for the time in which the shrinkage grows.", "1", "φ"),
            Param(
                "ageing_factor",
                "Ageing coefficient, because the stress grows slowly.",
                unit="1",
                symbol="χ",
                default=0.8,
                default_reason="value inside Expression (5.46) of EN 1992-1-1",
                hard_min=0.5,
                hard_max=1.0,
            ),
            positive("area", "Area of the new concrete, without its bars.", "mm**2", "A_c", False),
            positive("holder_area", "Area of the older part, or of all bars along the member.", "mm**2", "A_h", False),
            positive(
                "holder_modulus",
                "Modulus of the older part or of the bars. Left out, bars have 200 000 MPa.",
                "MPa",
                "E_h",
                False,
            ),
            Param(
                "restraint_factor",
                "Share of the free strain that is held back, for restraint share.",
                unit="1",
                symbol="R",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("stress", "Tension stress in the concrete.", "MPa", "σ_ct"),
            Output("utilization", "Stress over the tension strength.", "percent", "η"),
            Output("shrinkage_at_cracking", "Shrinkage at which the concrete cracks.", "mm/m", "ε_crit"),
            Output("restraint_used", "Share of the free strain that is held back.", "1", "R"),
            Output("force", "Force between the concrete and what holds it.", "kN", "N"),
            Output("holder_stress", "Compression stress in the older part or in the bars.", "MPa", "σ_h"),
            Output("adjusted_modulus", "Age-adjusted modulus of the concrete.", "MPa", "E_adj"),
            Output("left_strain", "Strain that the concrete still shortens.", "mm/m", "ε_l"),
        ),
        formulas=(
            "E_adj = E_c/(1 + χ·φ)",
            "older_part, own_bars: R = 1/(1 + E_adj·A_c/(E_h·A_h))",
            "σ_ct = R·ε_cs·E_adj",
            "ε_crit = f_t/(R·E_adj)",
            "N = σ_ct·A_c, σ_h = N/A_h",
            "ε_l = (1 − R)·ε_cs",
            "η = σ_ct/f_t",
        ),
        assumptions=(
            "Both parts keep the same length, and neither of them bends.",
            "The stress grows together with the shrinkage, so the age-adjusted modulus counts.",
        ),
        limitations=(
            "If the older part lies on one side only, the member also bends, and the stress at the edge is higher.",
            "Shrinkage of the older part since the new concrete was cast lowers the stress. Take it off the shrinkage first.",
            "For the width of the cracks use R-9107 or R-2507.",
        ),
        sources=(
            statics,
            en1992("5.10.6 (2)", "Ageing coefficient of 0.8 inside Expression (5.46)."),
        ),
        related=(
            "mechanical/R-1102",
            "mechanical/R-1105",
            "mechanical/R-9107",
        ),
        formula=_formula,
    )
)
