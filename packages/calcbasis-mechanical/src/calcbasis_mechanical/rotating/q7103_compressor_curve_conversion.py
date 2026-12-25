"""mechanical/Q-7103 — compressor curve with another gas, inlet state or speed."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HEAT_RATIO, IDEAL_GAS, KELVIN, R_GAS, SIMILARITY, isentropic_exponent, scope_error

CALC_ID = "mechanical/Q-7103"


def _formula(v, ctx):
    rows = v["points"]
    if any(b["flow"] <= a["flow"] for a, b in zip(rows, rows[1:], strict=False)):
        raise CalcError("invalid_value", f"{CALC_ID}: the flow must rise from row to row.", hint="Sort the points.")
    ratio = v["speed"] / v["reference_speed"]
    flow = v["flow"] / ratio
    if not rows[0]["flow"] * (1.0 - 1e-9) <= flow <= rows[-1]["flow"] * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"the flow corresponds to {flow:.5g} m³/h at the reference speed, outside the curve.",
            "The machine would surge or choke, or the curve needs more points.",
        )
    i = next((i for i, r in enumerate(rows[1:]) if r["flow"] >= flow), len(rows) - 2)
    a, b = rows[i], rows[i + 1]
    x = min(1.0, max(0.0, (flow - a["flow"]) / (b["flow"] - a["flow"])))
    head = (a["work"] + x * (b["work"] - a["work"])) * ratio**2
    efficiency = a["efficiency"] + x * (b["efficiency"] - a["efficiency"])
    k, start = v["heat_capacity_ratio"], v["inlet_temperature"] + KELVIN
    pv = v["compressibility"] * R_GAS * start / v["molar_mass"]  # kJ/kg
    exponent = isentropic_exponent(k) / efficiency
    rise = 1.0 + exponent * head / pv
    pressure_ratio = rise ** (1.0 / exponent)
    if pressure_ratio > 50.0:
        raise scope_error(
            CALC_ID, "the pressure ratio exceeds 50.", "Check the head, which is given in kJ/kg, and the gas."
        )
    mass = v["inlet_pressure"] / pv * v["flow"]  # kg/h
    out = {
        "pressure_ratio": pressure_ratio,
        "discharge_pressure": pressure_ratio * v["inlet_pressure"],
        "discharge_temperature": start * rise - KELVIN,
        "gas_power": mass / 3600.0 * head / efficiency,
        "mass_flow": mass,
        "polytropic_head": head,
        "polytropic_efficiency": efficiency,
        "equivalent_flow": flow,
    }
    if v["reference_sound_speed"] is not None and v["impeller_diameter"] is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: the Mach numbers need impeller_diameter.", hint="Give it as well."
        )
    if v["impeller_diameter"] is not None:
        tip = math.pi * v["impeller_diameter"] / 1000.0 * v["speed"] / 60.0
        out["mach"] = tip / math.sqrt(1000.0 * k * pv)
        if v["reference_sound_speed"] is not None:
            out["reference_mach"] = tip / ratio / v["reference_sound_speed"]
            if abs(out["mach"] / out["reference_mach"] - 1.0) > 0.05:
                ctx.warn(
                    "mach_differs",
                    "The Mach numbers differ by more than 5 %: head, efficiency, surge and choke flow will shift from the curve.",
                )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compressor curve with another gas, inlet state or speed",
        version="1.0.0",
        summary="Pressure ratio, discharge pressure and temperature, power and mass flow of a centrifugal compressor at a new gas, inlet state or speed, from its curve of polytropic head and efficiency, with the Mach numbers of both states.",
        keywords=(
            "compressor off-design",
            "molecular weight effect compressor",
            "polytropic head curve",
            "compressor speed change",
            "inlet temperature effect",
            "性能曲线换算",
            "分子量变化",
            "进气温度变化",
            "变转速",
            "多变能头",
        ),
        inputs=(
            Param(
                "points",
                "Curve at the reference speed, in the order of the flow.",
                kind="table",
                fields=(
                    Param("flow", "Flow.", unit="m**3/h", hard_min=0.0, hard_min_exclusive=True),
                    Param("work", "Polytropic head.", unit="kJ/kg", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "efficiency", "Efficiency at this flow.", hard_min=0.0, hard_min_exclusive=True, hard_max=1.0
                    ),
                ),
                min_rows=2,
                max_rows=40,
            ),
            Param(
                "reference_speed",
                "Speed of the curve.",
                unit="rpm",
                symbol="N_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed now.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "flow",
                "Volume flow at the inlet now.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_pressure",
                "Absolute pressure at the inlet now.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_temperature",
                "Temperature at the inlet now.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass",
                "Molar mass of the gas now.",
                unit="g/mol",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            HEAT_RATIO,
            Param(
                "compressibility",
                "Compressibility factor of the gas.",
                symbol="Z",
                required=False,
                default=1.0,
                default_reason="ideal gas",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "impeller_diameter",
                "Diameter of the first impeller, for the Mach numbers.",
                unit="mm",
                symbol="D_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reference_sound_speed",
                "Speed of sound at the inlet for which the curve was drawn.",
                unit="m/s",
                symbol="a_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pressure_ratio", "Discharge over inlet pressure.", "1", "r"),
            Output("discharge_pressure", "Absolute pressure at the outlet.", "kPa", "p_2"),
            Output("discharge_temperature", "Temperature at the outlet.", "degC", "t_2"),
            Output("gas_power", "Power given to the gas.", "kW", "P_g"),
            Output("mass_flow", "Mass flow.", "kg/hour", "m"),
            Output("polytropic_head", "Polytropic head now.", "kJ/kg", "Y_p"),
            Output("polytropic_efficiency", "Polytropic efficiency.", "1", "η_p"),
            Output("equivalent_flow", "Flow at the reference speed with the same angles.", "m**3/h", "Q_0"),
            Output("mach", "Tip speed over the speed of sound now.", "1", "M_u"),
            Output("reference_mach", "The same for the curve.", "1", "M_u0"),
        ),
        formulas=(
            "Q_0 = Q·N_0/N, Y_p = Y_0(Q_0)·(N/N_0)²",
            "m_x = (k − 1)/(k·η_p), r = [1 + m_x·Y_p·M/(Z·R·T_1)]^(1/m_x)",
            "T_2 = T_1·r^m_x, m = p_1·M·Q/(Z·R·T_1), P_g = m·Y_p/η_p",
            "M_u = π·D_2·N/a_1, a_1 = √(k·Z·R·T_1/M)",
        ),
        assumptions=(
            "Head coefficient and efficiency depend on the flow coefficient alone; Mach and Reynolds number change little.",
            "Between the points of the curve straight lines are used.",
            "The compressibility factor and the ratio of specific heats are constant means.",
        ),
        limitations=(
            "A machine with several stages leaves similarity when the volume ratio changes; keep the change of the pressure ratio small or go stage by stage.",
            "Losses of bearings, seals and gear are not in the gas power.",
        ),
        sources=(
            SIMILARITY,
            IDEAL_GAS,
        ),
        related=(
            "mechanical/Q-1006",
            "mechanical/Q-7001",
            "mechanical/Q-7201",
            "mechanical/Q-7208",
        ),
        formula=_formula,
    )
)
