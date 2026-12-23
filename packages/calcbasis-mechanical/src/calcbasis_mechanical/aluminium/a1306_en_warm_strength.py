"""mechanical/A-1306 — aluminium strength between 80 and 100 °C (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EN_NOTE, PROOF, ULTIMATE, choice, en1999, optional, outside, positive

CALC_ID = "mechanical/A-1306"
LOSS = {"heat_treated": 0.2, "strain_hardened": 0.1}


def _formula(v, ctx):
    temperature = v["temperature"]
    if temperature > 100.0:
        raise outside(
            CALC_ID,
            "the rule ends at 100 °C.",
            "For a fire use A-8001. For long service above 100 °C ask the supplier.",
        )
    above = max(0.0, temperature - 80.0) / 20.0
    factor = 1.0 - LOSS[v["alloy_group"]] * above
    if above > 0.0:
        ctx.warn(
            "buckling_class", "Between 80 and 100 °C also interpolate the buckling resistance between classes A and B."
        )
    out = {"strength_factor": factor, "class_b_share": above}
    for name in ("proof_strength", "ultimate_strength", "haz_proof_strength", "haz_ultimate_strength"):
        if v[name] is not None:
            out["warm_" + name] = factor * v[name]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium strength in service at 80 to 100 °C (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Reduced strength of aluminium parts that work at up to 100 °C, by Eurocode 9. Below 80 °C the "
            "full strength counts."
        ),
        keywords=(
            "aluminium strength at 90 °C service temperature",
            "k100 aluminum elevated service temperature",
            "EN 1999 3.2.2 temperature reduction",
            "铝合金 使用温度 80 到 100 度 强度折减",
            "欧标铝合金 工作温度 折减",
        ),
        inputs=(
            choice(
                "alloy_group",
                "heat_treated for 6xxx alloys and 7020, strain_hardened for 3xxx, 5xxx and 8011A.",
                "heat_treated",
                "strain_hardened",
            ),
            Param(
                "temperature",
                "Highest service temperature of the metal.",
                unit="degC",
                symbol="T",
                hard_min=-40.0,
                range_reason="Colder service is not looked at here.",
            ),
            PROOF,
            optional(ULTIMATE),
            positive("haz_proof_strength", "0.2 % proof strength in the soft zone.", "MPa", "f_o,haz", required=False),
            positive("haz_ultimate_strength", "Tensile strength in the soft zone.", "MPa", "f_u,haz", required=False),
        ),
        outputs=(
            Output("strength_factor", "Factor on all strengths.", "1", "k_T"),
            Output("warm_proof_strength", "0.2 % proof strength at this temperature.", "MPa", "f_o,T"),
            Output("warm_ultimate_strength", "Tensile strength at this temperature.", "MPa", "f_u,T"),
            Output("warm_haz_proof_strength", "Proof strength in the soft zone.", "MPa", "f_o,haz,T"),
            Output("warm_haz_ultimate_strength", "Tensile strength in the soft zone.", "MPa", "f_u,haz,T"),
            Output("class_b_share", "Share of buckling class B for alloys of class A.", "1", "s_B"),
        ),
        formulas=(
            "k_T = 1 − k_100·(T − 80 °C)/20 °C, not above 1",
            "k_100 = 0.2 (heat treated), 0.1 (strain hardened)",
            "f_T = k_T·f for f_o, f_u, f_o,haz and f_u,haz",
            "s_B = (T − 80 °C)/20 °C between 0 and 1",
        ),
        assumptions=("The loss is not permanent: the strength comes back when the metal cools.",),
        limitations=(
            EN_NOTE,
            "Above 100 °C stiffness also falls and the loss grows with time. That is not covered.",
            "This is the recommended rule; a national annex may set another.",
        ),
        sources=(en1999("3.2.2(2)", "Strength between 80 and 100 °C."),),
        related=(
            "mechanical/A-1004",
            "mechanical/A-8001",
            "mechanical/A-2202",
        ),
        formula=_formula,
    )
)
