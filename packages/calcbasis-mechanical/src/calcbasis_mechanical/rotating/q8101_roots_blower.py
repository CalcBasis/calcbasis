"""mechanical/Q-8101 — flow, power and discharge temperature of a lobe (Roots) blower."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ATMOSPHERE, BALANCE, HEAT_RATIO, IDEAL_GAS, KELVIN, isentropic_exponent, ordered, scope_error

CALC_ID = "mechanical/Q-8101"


def _formula(v, ctx):
    p1, p2 = v["suction_pressure"], v["discharge_pressure"]
    ordered(CALC_ID, p1, p2)
    theory = 60.0 * v["displacement"] / 1000.0 * v["speed"]
    flow = theory - v["slip_flow"]
    if flow <= 0.0:
        raise scope_error(
            CALC_ID, "all of the gas leaks back.", "Run the blower faster or lower the pressure difference."
        )
    kappa = isentropic_exponent(v["heat_capacity_ratio"])
    t1 = v["suction_temperature"] + KELVIN
    power = theory * (p2 - p1) / 3600.0 / v["mechanical_efficiency"]
    t2 = t1 * (1.0 + kappa * (p2 - p1) / p1 * theory / flow)
    if t2 - KELVIN > 140.0:
        ctx.warn(
            "hot_discharge", f"The gas leaves at {t2 - KELVIN:.4g} °C. The lobes grow and can touch; ask the maker."
        )
    return {
        "suction_flow": flow,
        "shaft_power": power,
        "discharge_temperature": t2 - KELVIN,
        "volumetric_efficiency": flow / theory,
        "adiabatic_efficiency": p1 * flow / 3600.0 * ((p2 / p1) ** kappa - 1.0) / kappa / power,
        "theoretical_flow": theory,
        "normal_flow": flow * p1 / ATMOSPHERE * KELVIN / t1,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flow, power and discharge temperature of a lobe (Roots) blower",
        version="1.0.0",
        summary="Suction flow, shaft power, discharge temperature and adiabatic efficiency of a lobe blower, which moves the gas without compressing it inside, from its displacement, speed, slip and pressures.",
        keywords=(
            "Roots blower",
            "lobe blower",
            "positive displacement blower power",
            "blower slip",
            "blower discharge temperature",
            "罗茨鼓风机",
            "罗茨风机选型",
            "罗茨风机功率",
            "内泄漏",
            "三叶罗茨",
        ),
        inputs=(
            Param(
                "displacement", "Volume moved per turn.", unit="L", symbol="V_g", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("speed", "Speed of the shaft.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "slip_flow",
                "Flow that leaks back at this pressure difference, at suction conditions.",
                unit="m**3/h",
                symbol="Q_s",
                hard_min=0.0,
            ),
            Param(
                "suction_pressure",
                "Suction pressure, absolute.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Discharge pressure, absolute.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_temperature",
                "Temperature at the suction.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            HEAT_RATIO,
            Param(
                "mechanical_efficiency",
                "Power of the pressure over shaft power.",
                symbol="η_m",
                required=False,
                default=0.95,
                default_reason="a common value for bearings, seals and timing gears; ask the maker",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("suction_flow", "Delivered flow at suction conditions.", "m**3/h", "Q_1"),
            Output("shaft_power", "Shaft power.", "kW", "P"),
            Output("discharge_temperature", "Temperature at the discharge.", "degC", "t_2"),
            Output("volumetric_efficiency", "Delivered over theoretical flow.", "1", "η_v"),
            Output("adiabatic_efficiency", "Isentropic power over shaft power.", "1", "η_s"),
            Output("theoretical_flow", "Flow without slip.", "m**3/h", "Q_0"),
            Output("normal_flow", "Delivered flow at 0 °C and 101.325 kPa.", "m**3/h", "Q_n"),
        ),
        formulas=(
            "Q_0 = 60·V_g·N/1000, Q_1 = Q_0 − Q_s, η_v = Q_1/Q_0",
            "P = Q_0·(p_2 − p_1)/(3600·η_m)",
            "T_2 = T_1·{1 + [(k − 1)/k]·(p_2 − p_1)/(p_1·η_v)}",
            "η_s = p_1·Q_1/3600·[k/(k − 1)]·[(p_2/p_1)^((k − 1)/k) − 1]/P",
            "Q_n = Q_1·(p_1/101.325)·(273.15/T_1)",
        ),
        assumptions=(
            "The gas is compressed only when it meets the discharge side, by gas that flows back.",
            "The work of the pressure ends up in the delivered gas; the loss of bearings and gears does not heat it.",
        ),
        limitations=(
            "The slip depends on clearance, pressure difference and gas; take it from the curves of the maker.",
            "Machines with screw rotors compress inside and need less power.",
        ),
        sources=(
            IDEAL_GAS,
            BALANCE,
        ),
        related=(
            "mechanical/Q-7110",
            "mechanical/Q-7001",
            "mechanical/Q-7008",
        ),
        formula=_formula,
    )
)
