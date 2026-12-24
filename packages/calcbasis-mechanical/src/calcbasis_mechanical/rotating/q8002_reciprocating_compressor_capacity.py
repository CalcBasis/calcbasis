"""mechanical/Q-8002 — capacity and power of a reciprocating compressor cylinder."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    ATMOSPHERE,
    HEAT_RATIO,
    IDEAL_GAS,
    KELVIN,
    KINEMATICS,
    circle,
    isentropic_exponent,
    ordered,
    scope_error,
)

CALC_ID = "mechanical/Q-8002"


def _formula(v, ctx):
    p1, p2 = v["suction_pressure"], v["discharge_pressure"]
    ordered(CALC_ID, p1, p2)
    bore, rod, double = v["bore"], v["rod_diameter"], v["acting"] == "double"
    if rod >= bore:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the rod must be thinner than the piston.", hint="Check the units."
        )
    if rod > 0.0 and not double:
        ctx.warn("rod_not_used", "The rod has no effect on a single acting cylinder.")
    area = circle(bore) + (circle(bore) - circle(rod) if double else 0.0)
    swept = 60.0 * v["speed"] * v["cylinders"] * area * v["stroke"] / 1000.0
    k, c = v["heat_capacity_ratio"], v["clearance"]
    n = v["expansion_exponent"]
    if n is None:
        n = k
        ctx.default_used("expansion_exponent", k, "1", "equal to the ratio of specific heats")
    ratio = p2 / p1
    volumetric = 1.0 + c - c * ratio ** (1.0 / n) - v["other_losses"]
    if volumetric <= 0.0:
        raise scope_error(
            CALC_ID,
            "the gas left in the clearance expands over the whole stroke, so nothing is drawn in.",
            "Use a smaller clearance or more stages.",
        )
    kappa = isentropic_exponent(k)
    flow = volumetric * swept
    t1 = v["suction_temperature"] + KELVIN
    ideal = p1 * flow / 3600.0 * (ratio**kappa - 1.0) / kappa
    out = {
        "suction_flow": flow,
        "volumetric_efficiency": volumetric,
        "displacement": swept,
        "normal_flow": flow * p1 / ATMOSPHERE * KELVIN / t1,
        "ideal_power": ideal,
        "discharge_temperature": t1 * ratio**kappa - KELVIN,
    }
    if c > 0.0:
        out["limit_ratio"] = ((1.0 + c) / c) ** n
    if v["overall_efficiency"] is not None:
        out["shaft_power"] = ideal / v["overall_efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Capacity and power of a reciprocating compressor cylinder",
        version="1.0.0",
        summary="Swept volume, volumetric efficiency with clearance, suction flow, flow at normal conditions and ideal power of a single or double acting compressor cylinder, with the pressure ratio at which it stops delivering.",
        keywords=(
            "reciprocating compressor capacity",
            "volumetric efficiency clearance",
            "piston displacement",
            "indicated power compressor",
            "clearance volume",
            "往复压缩机排气量",
            "容积效率",
            "余隙容积",
            "活塞排量",
            "指示功率",
        ),
        inputs=(
            Param("bore", "Diameter of the cylinder.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param("stroke", "Stroke.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rod_diameter",
                "Diameter of the piston rod, for a double acting cylinder.",
                unit="mm",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="single acting cylinder",
                hard_min=0.0,
            ),
            Param(
                "acting",
                "single: compresses on the head side. double: on both sides.",
                kind="choice",
                choices=("single", "double"),
                required=False,
                default="single",
                default_reason="trunk piston",
            ),
            Param(
                "cylinders",
                "Equal cylinders of this stage.",
                symbol="z",
                required=False,
                default=1.0,
                default_reason="one cylinder",
                hard_min=1.0,
                whole=True,
                hard_max=20.0,
            ),
            Param("speed", "Speed of the crankshaft.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param("clearance", "Clearance volume over swept volume.", symbol="c", hard_min=0.0, hard_max=2.0),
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
                "expansion_exponent",
                "Exponent of the expansion of the gas left in the clearance.",
                symbol="n",
                required=False,
                hard_min=1.0,
                hard_max=1.7,
            ),
            Param(
                "other_losses",
                "Loss of capacity by leakage, heating and valves, as a share of the swept volume.",
                symbol="y_l",
                required=False,
                default=0.0,
                default_reason="only the clearance is counted",
                hard_min=0.0,
                hard_max=0.9,
            ),
            Param(
                "overall_efficiency",
                "Ideal power over shaft power.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("suction_flow", "Flow at suction pressure and temperature.", "m**3/h", "Q_1"),
            Output("volumetric_efficiency", "Suction flow over swept volume.", "1", "η_v"),
            Output("displacement", "Volume swept per hour.", "m**3/h", "V_h"),
            Output("normal_flow", "Flow at 0 °C and 101.325 kPa.", "m**3/h", "Q_n"),
            Output("ideal_power", "Power of the cycle with isentropic compression, without losses.", "kW", "P_i"),
            Output("shaft_power", "Power at the shaft.", "kW", "P"),
            Output("limit_ratio", "Pressure ratio at which the clearance alone stops the flow.", "1", "r_0"),
            Output("discharge_temperature", "Discharge temperature without losses.", "degC", "t_2"),
        ),
        formulas=(
            "V_h = 60·N·z·(π/4)·D²·s, double: 2·D² − d² for D²",
            "η_v = 1 + c − c·(p_2/p_1)^(1/n) − y_l",
            "Q_1 = η_v·V_h, Q_n = Q_1·(p_1/101.325)·(273.15/T_1)",
            "P_i = p_1·Q_1/3600·[k/(k − 1)]·[(p_2/p_1)^((k − 1)/k) − 1], P = P_i/η",
            "r_0 = [(1 + c)/c]^n",
            "T_2 = T_1·(p_2/p_1)^((k − 1)/k)",
        ),
        assumptions=(
            "Ideal gas. Both sides of a double acting cylinder have the same clearance share.",
            "The gas in the clearance gives back the work of its compression.",
        ),
        limitations=(
            "Valve losses, heating of the gas at the suction and leakage lower the flow; give them with other_losses from a test or the maker.",
            "For real gas the compressibility at both ends changes flow and power.",
        ),
        sources=(
            IDEAL_GAS,
            KINEMATICS,
        ),
        related=(
            "mechanical/Q-7009",
            "mechanical/Q-7008",
            "mechanical/Q-8006",
        ),
        formula=_formula,
    )
)
