"""mechanical/N-2003 — cold air through gaps of windows."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_LOADS, air_density, scope_error

CALC_ID = "mechanical/N-2003"


def _formula(v, ctx):
    wind, high, b, cf = v["wind_speed"], v["window_height"], v["exponent"], v["wind_pressure_factor"]
    outdoor, shaft, gap = v["outdoor_temperature"], v["shaft_temperature"], v["room_temperature"]
    gap -= outdoor
    if gap <= 0.0:
        raise scope_error(CALC_ID, "the room is not warmer than outdoors.", "No heat is needed.")
    if high > v["building_height"]:
        raise scope_error(CALC_ID, "the window lies above the building.", "Check the heights.")
    if wind < 0.1:
        raise scope_error(CALC_ID, "the method needs wind.", "Use at least 0.1 m/s, or mechanical/N-3004.")
    density = v["density"] or air_density(outdoor, 101.325)
    single = v["leakage"] * (density * wind**2 / 2.0) ** b
    rise = 0.3 * high**0.4
    ratio = 70.0 * (v["building_height"] / 2.0 - high) / (cf * wind**2 * high**0.4)
    ratio *= (shaft - outdoor) / (273.0 + shaft)
    factor = v["stack_factor"] * cf * (v["direction_factor"] ** (1.0 / b) + ratio) * rise
    if factor <= 0.0:
        ctx.warn("no_inflow", "Warm air presses outwards here: no cold air enters through these gaps.")
        factor = 0.0
    flow = single * v["gap_length"] * factor**b
    return {
        "flow": flow,
        "heat": 0.28 * 1.01 * density * flow * gap,
        "unit_flow": single,
        "height_factor": rise,
        "stack_ratio": ratio,
        "pressure_factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cold air through the gaps of windows and doors: flow and heat (GB 50736)",
        version="1.0.0",
        summary=(
            "Cold air that wind and warm air rising in the building press through the gaps of windows and doors, "
            "by the height of the window and its direction, and the heat to warm it, after annex F of GB 50736."
        ),
        keywords=(
            "infiltration heat loss",
            "crack method",
            "window air leakage heating load",
            "wind and stack infiltration",
            "冷风渗透耗热量",
            "门窗缝隙",
            "缝隙法",
            "热压系数",
            "渗透冷空气量",
        ),
        inputs=(
            Param(
                "gap_length",
                "Length of the gaps of the outer windows and doors.",
                unit="m",
                symbol="l_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "leakage",
                "Leakage of one metre of gap at 1 Pa in m³/h: 0.1, 0.3, 0.5, 0.8 or 1.2 for window class I to V of table F.0.3-1.",
                symbol="α_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=5.0,
                range_reason="class V has 1.2",
            ),
            Param(
                "exponent",
                "Exponent of the leakage.",
                symbol="b",
                hard_min=0.5,
                hard_max=1.0,
                default=0.67,
                default_reason="value of the code without a test",
            ),
            Param(
                "wind_speed",
                "Mean wind speed in winter from the most frequent direction.",
                unit="m/s",
                symbol="v_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "direction_factor",
                "Factor of the direction of the window, annex G of the code; 1 for the worst direction.",
                symbol="n_f",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "stack_factor",
                "Factor for the inner walls and doors, table F.0.3-2: 1.0 open space, 1.0 to 0.6 with room doors, 0.6 to 0.2 with doors at the staircase as well.",
                symbol="C_r",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "wind_pressure_factor",
                "Difference of the wind pressure coefficients.",
                symbol="ΔC_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
                default=0.7,
                default_reason="value of the code",
            ),
            Param(
                "window_height",
                "Height of the middle of the window above ground.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "building_height",
                "Height of the building; the neutral level lies at half of it.",
                unit="m",
                symbol="H_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_temperature",
                "Temperature in the staircase or shaft that makes the air rise.",
                unit="degC",
                symbol="t_s",
                hard_min=-40.0,
                hard_max=40.0,
            ),
            Param(
                "room_temperature",
                "Design temperature of the room.",
                unit="degC",
                symbol="t_n",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "outdoor_temperature",
                "Design temperature outdoors for heating.",
                unit="degC",
                symbol="t_wn",
                hard_min=-60.0,
                hard_max=30.0,
            ),
            Param(
                "density",
                "Density of the outdoor air; that at sea level if left out.",
                unit="kg/m**3",
                symbol="ρ_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("flow", "Cold air that enters.", "m**3/h", "L"),
            Output("heat", "Heat to warm it to the temperature of the room.", "W", "Q_a"),
            Output("unit_flow", "Flow per metre of gap by the wind alone.", "m**3/(h*m)", "L_0"),
            Output("height_factor", "Factor for the height.", "1", "C_h"),
            Output(
                "stack_ratio", "Pressure by warm air against that by wind; negative above the neutral level.", "1", "C"
            ),
            Output("pressure_factor", "Factor for wind and warm air together.", "1", "m"),
        ),
        formulas=(
            "L_0 = α_1·(ρ_w·v_0²/2)^b",
            "C_h = 0.3·h^0.4",
            "C = 70·(H_b/2 − h)/(ΔC_f·v_0²·h^0.4)·(t_s − t_wn)/(273 + t_s)",
            "m = C_r·ΔC_f·(n_f^(1/b) + C)·C_h, not below 0",
            "L = L_0·l_1·m^b",
            "Q_a = 0.28·1.01·ρ_w·L·(t_n − t_wn)",
        ),
        assumptions=(
            "The neutral level lies at half the height of the building.",
            "The wind grows with the height to the power of 0.2.",
        ),
        limitations=(
            ("High up in a building warm air presses outwards. Then little or no cold air enters and the result is 0."),
            "Air through open doors is not included.",
            "Count the gaps of each direction by itself with its own factor.",
        ),
        sources=(GB_50736_LOADS,),
        related=(
            "mechanical/N-2001",
            "mechanical/N-3401",
            "mechanical/N-2206",
        ),
        formula=_formula,
    )
)
