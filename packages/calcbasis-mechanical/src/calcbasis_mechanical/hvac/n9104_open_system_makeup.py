"""mechanical/N-9104 — make-up and blowdown of open cooling water systems."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GBT_50050, scope_error

CALC_ID = "mechanical/N-9104"


FACTORS = (0.0008, 0.0010, 0.0012, 0.0014, 0.0015, 0.0016)  # at -10, 0, ... 40 degC


def _formula(v, ctx):
    place = (v["air_temperature"] + 10.0) / 10.0
    i = min(int(place), len(FACTORS) - 2)
    factor = FACTORS[i] + (place - i) * (FACTORS[i + 1] - FACTORS[i])
    flow = v["circulating_flow"]
    evaporation, drift = factor * v["range"] * flow, v["drift_share"] * flow
    away = evaporation / (v["cycles"] - 1.0)
    if drift > away:
        ctx.warn("drift_is_enough", "The drift alone keeps the salts below these cycles: no blowdown is needed.")
        away = drift
    makeup = evaporation + away
    if makeup > 0.5 * flow:
        raise scope_error(CALC_ID, "the make-up would be more than half of the flow.", "Raise the cycles.")
    if v["cycles"] < 3.0:
        ctx.warn("few_cycles", "Below 3 cycles much water is wasted.")
    out = {
        "makeup": makeup,
        "evaporation": evaporation,
        "blowdown": away - drift,
        "drift": drift,
        "evaporation_factor": factor,
        "makeup_share": makeup / flow,
    }
    if v["running_hours"] is not None:
        out["yearly_makeup"] = makeup * v["running_hours"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Open cooling water system: evaporation, blowdown and make-up (GB/T 50050-2017)",
        version="1.0.0",
        summary=(
            "Evaporation, blowdown and make-up water of an open recirculating cooling water system from the "
            "circulating flow, the cooling range and the design air temperature after GB/T 50050-2017."
        ),
        keywords=(
            "cooling water make-up",
            "GB/T 50050",
            "blowdown of cooling water",
            "concentration cycles",
            "evaporation loss factor",
            "open recirculating system",
            "循环冷却水补充水量",
            "排污水量",
            "蒸发损失系数",
            "浓缩倍数",
            "开式系统",
            "风吹损失",
        ),
        inputs=(
            Param(
                "circulating_flow",
                "Circulating water flow.",
                unit="m**3/h",
                symbol="Q_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "range",
                "Temperature drop of the water in the tower.",
                unit="delta_degC",
                symbol="Δt",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=40.0,
            ),
            Param(
                "air_temperature",
                "Design dry bulb temperature of the air that enters the tower.",
                unit="degC",
                symbol="t_a",
                hard_min=-10.0,
                hard_max=40.0,
            ),
            Param(
                "cycles", "Cycles of concentration.", symbol="N", hard_min=1.0, hard_min_exclusive=True, hard_max=30.0
            ),
            Param(
                "drift_share",
                "Water carried away by the wind, as a share of the circulating flow.",
                symbol="w_d",
                hard_min=0.0,
                hard_max=0.05,
                default=0.0,
                default_reason="counted in the blowdown",
            ),
            Param(
                "running_hours",
                "Running hours per year.",
                unit="h",
                symbol="τ_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("makeup", "Make-up water.", "m**3/h", "Q_m"),
            Output("evaporation", "Evaporation.", "m**3/h", "Q_e"),
            Output("blowdown", "Blowdown.", "m**3/h", "Q_b"),
            Output("drift", "Water carried away by the wind.", "m**3/h", "Q_w"),
            Output("evaporation_factor", "Factor of evaporation.", "1/K", "k"),
            Output("makeup_share", "Make-up over the circulating flow.", "1", "s_m"),
            Output("yearly_makeup", "Make-up water of a year.", "m**3", "V_a"),
        ),
        formulas=(
            "k = 0.0008, 0.0010, 0.0012 at −10, 0, 10 °C",
            "k = 0.0014, 0.0015, 0.0016 at 20, 30, 40 °C, linear between",
            "Q_e = k·Δt·Q_r",
            "Q_w = w_d·Q_r",
            "Q_b = Q_e/(N − 1) − Q_w ≥ 0",
            "Q_m = Q_e + Q_b + Q_w",
            "s_m = Q_m/Q_r",
            "V_a = Q_m·τ_a",
        ),
        assumptions=(
            "The salts of the make-up water leave only with blowdown and drift.",
            "Leaks and water drawn off for other uses are zero.",
        ),
        limitations=(
            (
                "The factor takes the cooling by warming of the air into account only through the temperature. For a "
                "tower with known air states use mechanical/N-9101."
            ),
            (
                "The cycles must follow from the quality of the make-up water and the treatment. The code asks for at "
                "least 5 as a rule and at least 3 in all cases for indirect open systems."
            ),
            "Side filters that are backwashed count as blowdown.",
        ),
        sources=(GBT_50050,),
        related=(
            "mechanical/N-9101",
            "mechanical/N-9102",
            "mechanical/N-9001",
        ),
        formula=_formula,
    )
)
