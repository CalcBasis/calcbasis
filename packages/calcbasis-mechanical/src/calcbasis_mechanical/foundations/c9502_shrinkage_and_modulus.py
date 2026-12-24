"""mechanical/C-9502 — Shrinkage temperature and modulus of young concrete (GB 50496)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50496, positive
from ._mass import AGE, EXPANSION, FLY_ASH, GRADES, SCOPE, SLAG, between, check_shares

CALC_ID = "mechanical/C-9502"
_SHARES = (0.0, 20.0, 30.0, 40.0, 50.0)
_ASH = (1.0, 0.99, 0.98, 0.96, 0.95)
_SLAG = (1.0, 1.02, 1.03, 1.04, 1.05)
_FACTORS = (
    "cement_factor",
    "fineness_factor",
    "water_factor",
    "paste_factor",
    "curing_factor",
    "humidity_factor",
    "size_factor",
    "steel_factor",
    "reducer_factor",
    "ash_factor",
    "slag_factor",
)


def _formula(v, ctx):
    if (v["grade"] is None) == (v["modulus_28"] is None):
        raise CalcError(
            "missing_input" if v["grade"] is None else "invalid_value",
            f"{CALC_ID}: give grade or modulus_28.",
            hint="One of them sets the modulus after 28 days.",
        )
    check_shares(v["fly_ash"], v["slag"], CALC_ID)
    base = v["modulus_28"] if v["grade"] is None else GRADES[v["grade"]][0]
    product = math.prod(v[name] for name in _FACTORS)
    final = v["standard_shrinkage"] * product
    strain = final * (1.0 - math.exp(-0.01 * v["age"]))
    beta = between(v["fly_ash"], _SHARES, _ASH) * between(v["slag"], _SHARES, _SLAG)
    return {
        "shrinkage_temperature": strain / EXPANSION,
        "shrinkage": strain,
        "modulus": beta * base * (1.0 - math.exp(-0.09 * v["age"])),
        "final_shrinkage": final,
        "factor_product": product,
        "addition_factor": beta,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shrinkage temperature and modulus of young concrete (GB 50496)",
        version="1.0.0",
        summary="Shrinkage of concrete at an age, the drop in temperature that would shorten it as much, and the growth of its elastic modulus, to GB 50496-2018, Appendix B.2 and B.3.",
        keywords=(
            "mass concrete",
            "shrinkage",
            "equivalent temperature",
            "elastic modulus growth",
            "young concrete",
            "thermal cracking",
            "大体积混凝土",
            "收缩当量温度",
            "混凝土收缩",
            "弹性模量",
            "龄期",
            "掺合料修正系数",
            "GB 50496",
        ),
        inputs=(
            AGE,
            Param(
                "grade",
                "Strength grade of the concrete, for its modulus after 28 days.",
                kind="choice",
                choices=("C25", "C30", "C35", "C40", "C50"),
                required=False,
            ),
            positive("modulus_28", "Modulus after 28 days, instead of grade.", "MPa", "E_0", False),
            FLY_ASH,
            SLAG,
            Param(
                "cement_factor",
                "Factor for the kind of cement, from Table B.2.1.",
                unit="1",
                symbol="M_1",
                default=1.0,
                default_reason="value of the table for ordinary cement",
                hard_min=0.3,
                hard_max=4.0,
            ),
            Param(
                "fineness_factor",
                "Factor for the fineness of the cement, from Table B.2.1.",
                unit="1",
                symbol="M_2",
                default=1.0,
                default_reason="value of the table for 300 m²/kg",
                hard_min=0.3,
                hard_max=4.0,
            ),
            Param(
                "water_factor",
                "Factor for the water to binder ratio, from Table B.2.1.",
                unit="1",
                symbol="M_3",
                default=1.0,
                default_reason="value of the table for a ratio of 0.4",
                hard_min=0.3,
                hard_max=4.0,
            ),
            Param(
                "paste_factor",
                "Factor for the share of paste, from Table B.2.1.",
                unit="1",
                symbol="M_4",
                default=1.0,
                default_reason="value of the table for 20 % of paste",
                hard_min=0.3,
                hard_max=4.0,
            ),
            Param(
                "curing_factor",
                "Factor for the days of curing, from Table B.2.1.",
                unit="1",
                symbol="M_5",
                default=1.0,
                default_reason="value of the table for 7 days of curing",
                hard_min=0.3,
                hard_max=4.0,
            ),
            Param(
                "humidity_factor",
                "Factor for the humidity of the air, from Table B.2.1.",
                unit="1",
                symbol="M_6",
                default=1.0,
                default_reason="value of the table for 50 % humidity",
                hard_min=0.3,
                hard_max=4.0,
            ),
            Param(
                "size_factor",
                "Factor for the perimeter over area of the section, from Table B.2.1.",
                unit="1",
                symbol="M_7",
                default=1.0,
                default_reason="value of the table for 0.2 per cm; a thick block has less",
                hard_min=0.3,
                hard_max=4.0,
            ),
            Param(
                "steel_factor",
                "Factor for the reinforcement, from Table B.2.1.",
                unit="1",
                symbol="M_8",
                default=1.0,
                default_reason="value of the table for no reinforcement",
                hard_min=0.3,
                hard_max=4.0,
            ),
            Param(
                "reducer_factor",
                "Factor for the water reducer, from Table B.2.1.",
                unit="1",
                symbol="M_9",
                default=1.0,
                default_reason="value of the table for no water reducer",
                hard_min=0.3,
                hard_max=4.0,
            ),
            Param(
                "ash_factor",
                "Factor for the fly ash, from Table B.2.1.",
                unit="1",
                symbol="M_10",
                default=1.0,
                default_reason="value of the table for no fly ash",
                hard_min=0.3,
                hard_max=4.0,
            ),
            Param(
                "slag_factor",
                "Factor for the slag, from Table B.2.1.",
                unit="1",
                symbol="M_11",
                default=1.0,
                default_reason="value of the table for no slag",
                hard_min=0.3,
                hard_max=4.0,
            ),
            positive(
                "standard_shrinkage",
                "Final shrinkage under standard conditions.",
                "1",
                "ε_0",
                default=0.0004,
                default_reason="the value of the standard",
            ),
        ),
        outputs=(
            Output(
                "shrinkage_temperature",
                "Drop in temperature that shortens the concrete as much as the shrinkage.",
                "delta_degC",
                "T_y",
            ),
            Output("shrinkage", "Shrinkage at this age.", "1", "ε_y"),
            Output("modulus", "Elastic modulus at this age.", "MPa", "E_t"),
            Output("final_shrinkage", "Shrinkage after a long time.", "1", "ε_u"),
            Output("factor_product", "Product of the factors.", "1", "M"),
            Output("addition_factor", "Factor for fly ash and slag on the modulus.", "1", "β"),
        ),
        formulas=(
            "M = M_1·M_2·…·M_11",
            "ε_u = ε_0·M, ε_y = ε_u·(1 − e^(−0.01·t))",
            "T_y = ε_y/α, α = 1.0·10⁻⁵ per K",
            "β = β_1·β_2",
            "E_t = β·E_0·(1 − e^(−0.09·t))",
            "t in days",
        ),
        assumptions=(
            "β_1 for fly ash and β_2 for slag come from Table B.3.2, read in a straight line between its columns.",
            "The modulus after 28 days by grade comes from Table B.3.1.",
        ),
        limitations=(
            SCOPE,
            "Table B.2.1 with its 11 columns is not copied here. Read the factors there and enter them. All factors at 1.0 describe the reference conditions named at each input.",
            "With a water reducer the factor M_9 is 1.30 in the table, so the default is not on the safe side for most modern mixes.",
            "Give the factor for fly ash and slag on the shrinkage as M_10 and M_11. The shares fly_ash and slag act on the modulus only.",
            "Tests of the real mix come first (B.2.1).",
        ),
        sources=(gb50496("B.2, B.3", "Shrinkage, its equivalent temperature, and the modulus of young concrete."),),
        related=(
            "mechanical/C-9501",
            "mechanical/C-9504",
            "mechanical/C-9505",
        ),
        formula=_formula,
    )
)
