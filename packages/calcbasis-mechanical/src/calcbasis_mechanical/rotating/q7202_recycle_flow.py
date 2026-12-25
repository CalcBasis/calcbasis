"""mechanical/Q-7202 — recycle flow against surge."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IDEAL_GAS, KELVIN, R_GAS, RECYCLE

CALC_ID = "mechanical/Q-7202"


def _formula(v, ctx):
    fresh, back = v["suction_temperature"] + KELVIN, v["recycle_temperature"] + KELVIN
    unit = v["compressibility"] * R_GAS / (v["molar_mass"] * v["suction_pressure"])  # m³/(kg·K)
    control = (1.0 + v["control_margin"]) * v["surge_flow"]
    net = v["net_mass_flow"]
    recycled = max(0.0, (control / unit - net * fresh) / back)
    total = net + recycled
    out = {
        "control_flow": control,
        "recycle_mass_flow": recycled,
        "recycle_share": recycled / total,
        "suction_mass_flow": total,
        "mixed_temperature": (net * fresh + recycled * back) / total - KELVIN,
        "net_flow": unit * net * fresh,
        "opening_flow": control / (unit * fresh),
        "valve_flow": v["valve_factor"] * v["surge_flow"] / (unit * back),
    }
    if v["work"] is not None:
        out["lost_power"] = recycled / 3600.0 * v["work"]
    if v["recycle_temperature"] > v["suction_temperature"] + 30.0:
        ctx.warn(
            "hot_recycle",
            "The recycled gas is hot: in steady service it heats the suction again and again, so cool it.",
        )
    if recycled > out["valve_flow"]:
        ctx.warn("valve_too_small", "The recycle in steady service exceeds the flow of the valve: raise valve_factor.")
    if recycled == 0.0:
        ctx.warn("no_recycle", "The plant takes enough gas: the valve stays closed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Recycle flow against surge",
        version="1.0.0",
        summary="Gas that a compressor must send back to stay to the right of its control line when the plant takes less, with the mixed suction temperature, the power that is lost, the flow for which the recycle valve must be sized and the state of the gas before it.",
        keywords=(
            "anti-surge valve",
            "recycle flow",
            "control line",
            "surge control",
            "turndown",
            "防喘振阀",
            "回流量",
            "控制线",
            "喘振控制",
            "调节范围",
        ),
        inputs=(
            Param(
                "surge_flow",
                "Suction flow at the surge limit, for this head and speed.",
                unit="m**3/h",
                symbol="Q_su",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "control_margin",
                "Distance of the control line from the surge limit, over the surge flow.",
                symbol="b",
                required=False,
                default=0.1,
                default_reason="usual distance",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "net_mass_flow",
                "Mass flow that the plant takes; 0 for a closed discharge.",
                unit="kg/hour",
                symbol="m_n",
                hard_min=0.0,
            ),
            Param(
                "suction_pressure",
                "Absolute suction pressure.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_temperature",
                "Temperature of the gas from the plant.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "recycle_temperature",
                "Temperature of the recycled gas at the suction, behind its cooler and valve.",
                unit="degC",
                symbol="t_r",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass", "Molar mass of the gas.", unit="g/mol", symbol="M", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "compressibility",
                "Compressibility factor at the suction.",
                symbol="Z",
                required=False,
                default=1.0,
                default_reason="ideal gas",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work",
                "Work given to the gas.",
                unit="kJ/kg",
                symbol="w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "valve_factor",
                "Flow of the valve when fully open over the surge flow, both as mass.",
                symbol="k_v",
                required=False,
                default=1.8,
                default_reason="often taken so that the valve can pull the machine out of surge",
                hard_min=1.0,
                hard_max=4.0,
            ),
        ),
        outputs=(
            Output("control_flow", "Suction flow at the control line.", "m**3/h", "Q_c"),
            Output("recycle_mass_flow", "Gas that goes back.", "kg/hour", "m_r"),
            Output("recycle_share", "Gas that goes back over the gas in the machine.", "1", "x_r"),
            Output("suction_mass_flow", "Gas in the machine.", "kg/hour", "m_t"),
            Output("mixed_temperature", "Temperature at the suction of the machine.", "degC", "t_m"),
            Output("net_flow", "Suction flow without recycle.", "m**3/h", "Q_n"),
            Output("opening_flow", "Mass flow of the plant below which the valve opens.", "kg/hour", "m_o"),
            Output("lost_power", "Power spent on the gas that goes back.", "kW", "P_r"),
            Output("valve_flow", "Mass flow for which the valve is sized.", "kg/hour", "m_v"),
        ),
        formulas=(
            "Q_c = (1 + b)·Q_su",
            "Q = Z·R·(m_n·T_1 + m_r·T_r)/(M·p_1)",
            "m_r = [M·p_1·Q_c/(Z·R) − m_n·T_1]/T_r",
            "P_r = m_r·w, m_v = k_v·M·p_1·Q_su/(Z·R·T_r)",
        ),
        assumptions=(
            "The gas from the plant and the recycled gas have the same specific heat and mix fully.",
            "The surge flow belongs to the head and the speed of this state.",
        ),
        limitations=(
            "The surge limit moves with speed, gas and temperature; use mechanical/Q-7201 for the distance from it.",
            "Choose the valve for the valve flow with mechanical/P-412, and make sure that it opens fast enough.",
            "A trip needs more: see mechanical/Q-7203.",
        ),
        sources=(
            RECYCLE,
            IDEAL_GAS,
        ),
        related=(
            "mechanical/Q-7201",
            "mechanical/Q-7203",
            "mechanical/P-412",
            "mechanical/Q-7107",
        ),
        formula=_formula,
    )
)
