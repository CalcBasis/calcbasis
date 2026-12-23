"""mechanical/C-1102 — Plasticity index, liquidity index and name of a fine soil (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, gec5, positive

CALC_ID = "mechanical/C-1102"


def _formula(v, ctx):
    w, liquid, plastic = v["water_content"], v["liquid_limit"], v["plastic_limit"]
    ip = liquid - plastic
    if ip <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the liquid limit must be above the plastic limit.",
            hint="A soil without a plastic limit is not plastic; sort it by its grain sizes.",
        )
    il = (w - plastic) / ip
    kind = 3.0 if ip > 17.0 else 2.0 if ip > 10.0 else 1.0
    result = {"plasticity_index": ip, "liquidity_index": il, "soil_type": kind}
    if kind > 1.0:
        result["state"] = 1.0 + sum(il > limit for limit in (0.0, 0.25, 0.75, 1.0))
    e = v["void_ratio"]
    if e is not None:
        soft = 0.0
        if w > liquid and e >= 1.0:
            soft = 2.0 if e >= 1.5 and kind > 1.0 else 1.0
            ctx.warn("mud", "This is mud or muddy soil. It is weak and settles a lot; check it as a soft layer.")
        result["mud"] = soft
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Plasticity index, liquidity index and name of a fine soil (GB 50007)",
        version="1.0.0",
        summary="Plasticity and liquidity index from the water content and the two limits, and the name and state of the soil after GB 50007, with a check for mud.",
        keywords=(
            "Atterberg limits",
            "plasticity index",
            "liquidity index",
            "liquid limit",
            "consistency",
            "塑性指数",
            "液性指数",
            "液限",
            "塑限",
            "黏性土分类",
            "淤泥",
            "GB 50007",
        ),
        inputs=(
            Param("water_content", "Natural water content.", unit="percent", symbol="w", hard_min=0.0),
            positive("liquid_limit", "Liquid limit from the 76 g cone at 10 mm.", "percent", "w_L"),
            Param("plastic_limit", "Plastic limit.", unit="percent", symbol="w_P", hard_min=0.0),
            positive("void_ratio", "Natural void ratio. Give it to check for mud.", "1", "e", False),
        ),
        outputs=(
            Output(
                "plasticity_index",
                "Plasticity index, as a number without the percent sign in the code.",
                "percent",
                "I_P",
            ),
            Output("liquidity_index", "Liquidity index.", "1", "I_L"),
            Output("soil_type", "Name of the soil: 1 silt or sand, 2 silty clay, 3 clay.", "1", "K_s"),
            Output("state", "State of clay and silty clay: 1 hard, 2 stiff, 3 plastic, 4 soft, 5 fluid.", "1", "K_c"),
            Output("mud", "Mud: 0 no, 1 muddy soil, 2 mud.", "1", "K_m"),
        ),
        formulas=(
            "I_P = w_L − w_P",
            "I_L = (w − w_P)/I_P",
            "K_s: clay for I_P > 17, silty clay for I_P > 10, otherwise silt or sand",
            "K_c: limits of I_L at 0, 0.25, 0.75 and 1",
            "K_m: w > w_L with e ≥ 1.5 is mud, with 1.0 ≤ e < 1.5 muddy soil",
        ),
        assumptions=("The limits come from the 76 g cone with 10 mm of penetration.",),
        limitations=(
            SCOPE,
            "Limits from the Casagrande cup or from 17 mm of penetration give another plasticity index.",
            "With a plasticity index of 10 or less, the grain sizes decide between silt and sand.",
            "Peat and soil with much organic matter have their own names in 4.1.12.",
        ),
        sources=(
            gb50007("4.1.9 to 4.1.12, Tables 4.1.9 and 4.1.10", "Names and states of clay, silt and mud."),
            gec5("Equation 21", "Liquidity index."),
        ),
        related=(
            "mechanical/C-1103",
            "mechanical/C-2101",
            "mechanical/C-1101",
        ),
        formula=_formula,
    )
)
