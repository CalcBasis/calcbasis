"""mechanical/C-2508 — Does soft clay settle in an earthquake (GB 50011, GB 50191)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50011, gb50191, not_negative, positive

CALC_ID = "mechanical/C-2508"
SCOPE = "Follows GB 50011-2010 (2016) or GB 50191-2012. GB 55002-2021 overrides them where they differ."
# f_ak above which soft soil may be left out; firm thickness as a share of the width and in m
_LIMITS = {
    "gb50011": {"7": (70.0, 0.5, 3.0), "8": (90.0, 1.0, 5.0), "8_strong": (90.0, 1.0, 5.0), "9": (100.0, 1.5, 8.0)},
    "gb50191": {"8": (100.0, 1.0, 5.0), "8_strong": (100.0, 1.0, 5.0), "9": (120.0, 1.5, 8.0)},
}


def _formula(v, ctx):
    code, degree, capacity = v["code"], v["intensity"], v["characteristic_capacity"]
    limits = _LIMITS[code]
    if degree not in limits:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: GB 50191 does not ask for this check at 7 degrees when the soil meets GB 50007.",
            hint="Choose code gb50011 to check weak soil at 7 degrees as well.",
        )
    liquid, plastic, water = v["liquid_limit"], v["plastic_limit"], v["water_content"]
    index = liquid - plastic
    if index <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the liquid limit must be above the plastic limit.",
            hint="Check the three water contents.",
        )
    state = (water - plastic) / index
    silty = (
        degree in ("8_strong", "9") and index < 15.0 and water >= 0.9 * liquid * (1.0 - 1e-9) and state >= 0.75 - 1e-9
    )
    limit, share, least = limits[degree]
    weak = capacity < limit if code == "gb50191" or degree == "7" else capacity <= limit
    need = max(share * v["base_width"], least)
    covered = v["firm_thickness"] >= need * (1.0 - 1e-9)
    risk = silty or (weak and not covered)
    if silty:
        ctx.warn(
            "silty_clay",
            "This silty clay settles in an earthquake by its water content (Ip < 15, Ws ≥ 0.9·WL, IL ≥ 0.75).",
        )
    if weak and not covered:
        ctx.warn(
            "weak_clay",
            f"The soft soil is weaker than {limit:g} kPa and the firm soil above it is thinner than {need:.4g} m.",
        )
    if risk:
        ctx.warn(
            "measures",
            "Use piles, a deep foundation or ground treatment, or estimate the settlement (GB 50011, 4.3.12).",
        )
    result = {
        "at_risk": 1.0 if risk else 0.0,
        "liquidity_index": state,
        "plasticity_index": index,
        "water_ratio": water / liquid,
        "capacity_limit": limit,
        "firm_thickness_needed": need,
    }
    if code == "gb50191":
        for name, depth in (("full", need), ("partial", 0.75 * need)):
            result[name + "_treatment_depth"] = depth
            result[name + "_treatment_side"] = max(depth / 3.0, 2.0)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Does soft clay settle in an earthquake (GB 50011, GB 50191)",
        version="1.0.0",
        summary="Checks whether soft clay or silty clay below a footing can settle suddenly in an earthquake, and gives the firm soil or the treatment depth that is needed.",
        keywords=(
            "seismic settlement",
            "soft clay",
            "cyclic softening",
            "liquidity index",
            "water content",
            "liquid limit",
            "软土震陷",
            "震陷性软土",
            "软弱黏性土",
            "液性指数",
            "含水量",
            "非软黏性土层厚度",
            "GB 50011",
            "GB 50191",
        ),
        inputs=(
            Param(
                "code",
                "gb50011 for buildings, gb50191 for special structures.",
                kind="choice",
                choices=("gb50011", "gb50191"),
                default="gb50011",
                default_reason="the code for buildings",
            ),
            Param(
                "intensity",
                "Seismic intensity; 8_strong is 8 degrees with 0.30g.",
                kind="choice",
                choices=("7", "8", "8_strong", "9"),
            ),
            positive("liquid_limit", "Liquid limit.", "percent", "W_L"),
            positive("plastic_limit", "Plastic limit.", "percent", "W_P"),
            positive("water_content", "Natural water content.", "percent", "W_S"),
            positive("characteristic_capacity", "Characteristic capacity of the soft soil.", "kPa", "f_ak"),
            positive("base_width", "Width of the base.", "m", "b"),
            not_negative(
                "firm_thickness", "Thickness of the soil directly below the base that is not soft clay.", "m", "h_f"
            ),
        ),
        outputs=(
            Output("at_risk", "1 when the soil can settle in the earthquake, else 0.", "1", "G_s"),
            Output("liquidity_index", "Liquidity index.", "1", "I_L"),
            Output("plasticity_index", "Plasticity index.", "1", "I_P"),
            Output("water_ratio", "Water content over the liquid limit.", "1", "r_w"),
            Output("capacity_limit", "Capacity above which the soil may be left out.", "kPa", "f_lim"),
            Output("firm_thickness_needed", "Firm soil below the base that makes measures unnecessary.", "m", "h_n"),
            Output("full_treatment_depth", "GB 50191: treatment depth that removes nearly all settlement.", "m", "h_1"),
            Output("full_treatment_side", "Width of this treatment beyond the edge.", "m", "w_1"),
            Output("partial_treatment_depth", "GB 50191: treatment depth that removes a part of it.", "m", "h_2"),
            Output("partial_treatment_side", "Width of this treatment beyond the edge.", "m", "w_2"),
        ),
        formulas=(
            "I_P = W_L − W_P, I_L = (W_S − W_P)/I_P",
            "silty clay: I_P < 15, W_S ≥ 0.9·W_L, I_L ≥ 0.75",
            "soft clay: f_ak below f_lim and h_f < h_n",
            "h_n: 0.5·b and 3 m, 1.0·b and 5 m, 1.5·b and 8 m at 7, 8, 9 degrees",
            "GB 50191: h_1 = h_n, h_2 = 0.75·h_n, w = max(h/3, 2)",
        ),
        assumptions=(
            "The soil is saturated.",
            "The liquid limit was measured with the combined cone method.",
        ),
        limitations=(
            SCOPE,
            "For GB 50011 the limits of the capacity and the firm soil come from the explanation of 4.3.11, not from the rule itself.",
            "The settlement itself is not computed. Loess needs its own study.",
        ),
        sources=(
            gb50011(
                "4.3.11, 4.3.12 and their explanation",
                "Rule for silty clay, limits of the capacity and of the firm soil.",
            ),
            gb50191("4.4.1 to 4.4.4, Table 4.4.3", "Same check for special structures and the treatment depth."),
        ),
        related=(
            "mechanical/C-2503",
            "mechanical/C-2512",
            "mechanical/C-2502",
        ),
        formula=_formula,
    )
)
