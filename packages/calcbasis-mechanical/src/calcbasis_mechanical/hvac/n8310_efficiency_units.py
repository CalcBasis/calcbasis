"""mechanical/N-8310 — conversion of COP, EER and kW per ton."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import one_of, own, scope_error

CALC_ID = "mechanical/N-8310"


BTU = 3600.0 / 1055.05585262  # Btu per W·h
TON = 12.0 / BTU  # kW, 12 000 Btu/h


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("cop", "eer", "kw_per_ton", "kcal_per_wh"))
    x = v[given]
    cop = {"cop": x, "eer": x / BTU, "kw_per_ton": TON / x, "kcal_per_wh": 1.163 * x}[given]
    if not 0.1 <= cop <= 50.0:
        raise scope_error(CALC_ID, f"a coefficient of performance of {cop:.3g} is not plausible.", "Check the unit.")
    out = {"cop_result": cop, "eer_result": BTU * cop, "kw_per_ton_result": TON / cop, "kcal_result": cop / 1.163}
    if v["capacity"] is not None:
        out["power"] = v["capacity"] / cop
        out["tons"] = v["capacity"] / TON
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conversion of refrigeration efficiencies: COP, EER, kW per ton",
        version="1.0.0",
        summary=(
            "Converts the efficiency of refrigeration machines and heat pumps between the coefficient of "
            "performance, the American EER in Btu per watt hour, kilowatt per ton of refrigeration and "
            "kilocalories per watt hour, with the power for a capacity."
        ),
        keywords=(
            "COP to EER",
            "kW per ton",
            "Btu per watt hour",
            "energy efficiency ratio conversion",
            "ton of refrigeration",
            "HSPF to COP",
            "能效比换算",
            "冷吨换算",
            "千瓦每冷吨",
            "EER与COP换算",
            "美国冷吨",
        ),
        inputs=(
            Param(
                "cop",
                "Coefficient of performance, kW per kW. The Chinese EER is this ratio too.",
                symbol="COP",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
                required=False,
            ),
            Param(
                "eer",
                "American EER, in Btu per watt hour. Give the number without a unit.",
                symbol="EER",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
                required=False,
            ),
            Param(
                "kw_per_ton",
                "Electric power per ton of refrigeration, in kW per ton. Give the number without a unit.",
                symbol="e_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
                required=False,
            ),
            Param(
                "kcal_per_wh",
                "Kilocalories per watt hour. Give the number without a unit.",
                symbol="e_k",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
                required=False,
            ),
            Param(
                "capacity",
                "Capacity, to find the power.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("cop_result", "Coefficient of performance.", "1", "COP_1"),
            Output("eer_result", "American EER, in Btu per watt hour.", "1", "EER_1"),
            Output("kw_per_ton_result", "Power per ton of refrigeration, in kW per ton.", "1", "e_t1"),
            Output("kcal_result", "Kilocalories per watt hour.", "1", "e_k1"),
            Output("power", "Electric power.", "kW", "P"),
            Output("tons", "Capacity in tons of refrigeration of 12 000 Btu/h.", "1", "Q_t"),
        ),
        formulas=(
            "EER_1 = 3.412142·COP_1",
            "e_t1 = 3.516853/COP_1",
            "e_k1 = COP_1/1.163",
            "P = Q/COP_1",
            "Q_t = Q/3.516853",
        ),
        assumptions=(
            (
                "1 Btu = 1055.05585 J and 1 kcal = 4186.8 J (International Table values). A ton of refrigeration is "
                "12 000 Btu/h."
            ),
        ),
        limitations=(
            (
                "Seasonal values such as SEER, HSPF, IPLV and SCOP convert their units in the same way, but they "
                "cannot be turned into a value at full load."
            ),
            "Compare machines only at the same temperatures and with the same parts counted, such as fans.",
            "The Japanese ton of refrigeration is 3.861 kW and is not used here.",
        ),
        sources=(own("Definitions of the units", "Ratio of the energy units Btu, kcal and kWh."),),
        related=(
            "mechanical/N-8002",
            "mechanical/N-8301",
            "mechanical/N-8309",
        ),
        formula=_formula,
    )
)
