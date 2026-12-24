"""mechanical/Q-8003 — cylinder diameter of a reciprocating compressor stage."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ATMOSPHERE, IDEAL_GAS, KELVIN, KINEMATICS, ordered, scope_error

CALC_ID = "mechanical/Q-8003"


def _formula(v, ctx):
    low, high = v["suction_pressure"], v["discharge_pressure"]
    ordered(CALC_ID, low, high)
    double, rod = v["acting"] == "double", v["rod_diameter"] / 1000.0
    if rod > 0.0 and not double:
        ctx.warn("rod_not_used", "The rod has no effect on a single acting cylinder.")
    c = v["clearance"]
    volumetric = 1.0 + c - c * (high / low) ** (1.0 / v["expansion_exponent"]) - v["other_losses"]
    if volumetric <= 0.0:
        raise scope_error(
            CALC_ID,
            "the gas left in the clearance expands over the whole stroke, so nothing is drawn in.",
            "Use a smaller clearance or more stages.",
        )
    suction = v["normal_flow"] * ATMOSPHERE / low * (v["suction_temperature"] + KELVIN) / KELVIN
    swept = suction / volumetric
    per_area = 60.0 * v["speed"] * v["cylinders"] * v["stroke"] / 1000.0 * math.pi / 4.0  # m³/h for each m² of D²
    square = swept / per_area
    if double:
        square = 0.5 * (square + rod * rod)
    bore = math.sqrt(square)
    if double and bore <= rod:
        raise scope_error(
            CALC_ID, "the cylinder would be thinner than its rod.", "Use a shorter stroke or lower speed."
        )
    out = {
        "bore": 1000.0 * bore,
        "volumetric_efficiency": volumetric,
        "suction_flow": suction,
        "displacement": swept,
        "piston_speed": 2.0 * v["stroke"] / 1000.0 * v["speed"] / 60.0,
        "stroke_ratio": v["stroke"] / 1000.0 / bore,
    }
    if v["chosen_bore"] is not None:
        chosen = v["chosen_bore"] / 1000.0
        if double and chosen <= rod:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the chosen bore must exceed the rod.", hint="Check the units."
            )
        effective = 2.0 * chosen**2 - rod**2 if double else chosen**2
        out["chosen_flow"] = v["normal_flow"] * per_area * effective / swept
        if chosen < bore * (1.0 - 1e-9):
            ctx.warn("bore_too_small", "The chosen bore gives less than the wanted flow.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cylinder diameter of a reciprocating compressor stage",
        version="1.0.0",
        summary="Cylinder diameter of a reciprocating compressor stage for a flow at normal conditions, from stroke, speed, clearance and pressures, with the piston speed and the flow that a rounded diameter gives.",
        keywords=(
            "compressor cylinder sizing",
            "bore for capacity",
            "reciprocating compressor stage",
            "piston speed",
            "normal flow compressor",
            "气缸直径",
            "压缩机气缸",
            "活塞平均速度",
            "各级气缸直径",
            "排气量",
        ),
        inputs=(
            Param(
                "normal_flow",
                "Flow at 0 °C and 101.325 kPa.",
                unit="m**3/h",
                symbol="Q_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_pressure",
                "Absolute pressure at the suction side.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Absolute pressure at the discharge side.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_temperature",
                "Temperature of the gas at the suction side.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param("stroke", "Stroke.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Speed of the crankshaft.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rod_diameter",
                "Diameter of the piston rod, for a double acting cylinder.",
                unit="mm",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="no rod in the cylinder",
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
            Param("clearance", "Clearance volume over swept volume.", symbol="c", hard_min=0.0, hard_max=2.0),
            Param(
                "expansion_exponent",
                "Exponent of the expansion of the gas left in the clearance.",
                symbol="n",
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
                "chosen_bore",
                "Rounded diameter, for the flow it gives.",
                unit="mm",
                symbol="D_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("bore", "Least diameter of the cylinder.", "mm", "D"),
            Output("volumetric_efficiency", "Suction flow over swept volume.", "1", "η_v"),
            Output("suction_flow", "Flow at suction pressure and temperature.", "m**3/h", "Q_1"),
            Output("displacement", "Swept volume per hour that is needed.", "m**3/h", "V_h"),
            Output("piston_speed", "Mean speed of the piston.", "m/s", "u_m"),
            Output("stroke_ratio", "Stroke over diameter.", "1", "r_s"),
            Output("chosen_flow", "Flow at normal conditions with the rounded diameter.", "m**3/h", "Q_c"),
        ),
        formulas=(
            "Q_1 = Q_n·(101.325/p_1)·(T_1/273.15)",
            "η_v = 1 + c − c·(p_2/p_1)^(1/n) − y_l, V_h = Q_1/η_v",
            "single: D² = V_h/(60·N·z·s·π/4), double: D² = [V_h/(60·N·z·s·π/4) + d²]/2",
            "u_m = 2·s·N/60, r_s = s/D",
        ),
        assumptions=(
            "Ideal gas.",
            "A double acting cylinder has its rod on one side only.",
        ),
        limitations=(
            "Water that condenses between the stages lowers the flow of the later ones; see mechanical/Q-7010.",
            "A rounded cylinder shifts the pressures between the stages.",
            "Check the rod load with mechanical/Q-8006.",
        ),
        sources=(
            IDEAL_GAS,
            KINEMATICS,
        ),
        related=(
            "mechanical/Q-8002",
            "mechanical/Q-8006",
            "mechanical/Q-7009",
        ),
        formula=_formula,
    )
)
