"""mechanical/D-2404 — liquid head that keeps the tubes of a forced circulation evaporator from boiling."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, EQUILIBRIUM, G, positive, scope_error, share, vapor_pressure

CALC_ID = "mechanical/D-2404"


def _formula(v, ctx):
    pressure, t1 = v["absolute_pressure"], v["boiling_temperature"]
    activity = pressure / vapor_pressure(t1)
    if activity > 1.0 + 1e-3:
        raise scope_error(
            CALC_ID,
            "at this temperature even pure water does not boil at the pressure of the vessel.",
            "A solution boils at a higher temperature than water: check the pressure and the temperature.",
        )
    t2 = t1 + v["pass_temperature_rise"]
    needed = pressure * vapor_pressure(t2) / vapor_pressure(t1)
    rho = v["liquid_density"]
    static = 1000.0 * (needed - pressure) / (rho * G)
    velocity_head = v["tube_velocity"] ** 2 / (2.0 * G)
    friction = v["friction_factor"] * v["tube_length"] / (v["tube_diameter"] / 1000.0) * velocity_head
    head = friction + v["loss_coefficients"] * velocity_head
    power = rho * G * v["circulation_flow"] / 3600.0 * head / 1000.0 / v["pump_efficiency"]
    return {
        "submergence": static + v["margin"],
        "static_height": static,
        "outlet_temperature": t2,
        "boiling_pressure": needed,
        "pump_head": head,
        "tube_friction_head": friction,
        "pump_power": power,
        "water_activity": min(activity, 1.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Submergence and pump head of a forced circulation evaporator",
        version="1.0.0",
        summary=(
            "Liquid height above the top of the heater that keeps the liquor from boiling in the tubes, from the "
            "temperature rise per pass, with the head and the power of the circulation pump."
        ),
        keywords=(
            "submergence",
            "forced circulation evaporator",
            "boiling suppression",
            "circulation pump head",
            "axial flow pump evaporator",
            "淹没高度",
            "强制循环蒸发器",
            "防止管内沸腾",
            "循环泵扬程",
            "静液柱",
        ),
        inputs=(
            positive(
                "absolute_pressure", "Absolute pressure of the vapour in the vessel.", "kPa", "p", hard_max=1000.0
            ),
            Param(
                "boiling_temperature",
                "Temperature at which the liquor boils in the vessel.",
                unit="degC",
                symbol="t_1",
                hard_min=0.0,
                hard_max=180.0,
            ),
            Param(
                "pass_temperature_rise",
                "Temperature rise in the heater per pass.",
                unit="delta_degC",
                symbol="Δt_p",
                hard_min=0.0,
                hard_max=20.0,
            ),
            positive("liquid_density", "Density of the liquor.", "kg/m**3", "ρ"),
            positive("circulation_flow", "Circulation flow.", "m**3/h", "Q_c"),
            positive("tube_velocity", "Velocity in the tubes.", "m/s", "u"),
            positive("tube_length", "Length of the tubes, over all tube passes.", "m", "L_t"),
            positive("tube_diameter", "Inner diameter of the tubes.", "mm", "d_i"),
            Param("friction_factor", "Friction factor (Darcy) of the tubes.", unit="1", symbol="λ", hard_min=0.0),
            Param(
                "loss_coefficients",
                "Sum of the loss coefficients of the loop: tube ends, bends, pipes and vessel, related to the velocity in the tubes.",
                unit="1",
                symbol="ζ",
                hard_min=0.0,
            ),
            share("pump_efficiency", "Efficiency of the pump.", "η_p", hard_min_exclusive=True),
            Param(
                "margin",
                "Extra height against swings of the level.",
                unit="m",
                symbol="h_m",
                required=False,
                default=0.0,
                default_reason="result is the least height",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("submergence", "Height of the liquid level above the top of the tubes.", "m", "H"),
            Output("static_height", "Height without the margin.", "m", "H_s"),
            Output("outlet_temperature", "Temperature at the outlet of the heater.", "degC", "t_2"),
            Output("boiling_pressure", "Pressure at which the liquor boils at this temperature.", "kPa", "p_2"),
            Output("pump_head", "Head of the circulation pump.", "m", "h_p"),
            Output("tube_friction_head", "Part of the head for friction in the tubes.", "m", "h_f"),
            Output("pump_power", "Shaft power of the pump.", "kW", "P_p"),
            Output("water_activity", "Water activity of the liquor.", "1", "a_w"),
        ),
        formulas=(
            "a_w = p/p_s(t_1)",
            "t_2 = t_1 + Δt_p, p_2 = a_w·p_s(t_2)",
            "H_s = 1000·(p_2 − p)/(ρ·9.80665), H = H_s + h_m",
            "h_f = λ·L_t/(d_i/1000)·u²/(2·9.80665)",
            "h_p = h_f + ζ·u²/(2·9.80665)",
            "P_p = ρ·9.80665·Q_c·h_p/(3600·1000·η_p)",
        ),
        assumptions=(
            ("The water activity of the liquor does not change over the small temperature rise."),
            ("The pressure loss between the heater and the vessel, which helps against boiling, is not counted."),
        ),
        limitations=(
            (
                "The wall of the tubes is hotter than the liquor, so vapour bubbles may still form at the wall at "
                "a high heat flux."
            ),
            ("The net positive suction head of the pump must be checked as well."),
        ),
        sources=(
            EQUILIBRIUM,
            BALANCE,
        ),
        related=(
            "mechanical/D-2403",
            "mechanical/D-1205",
            "mechanical/D-1204",
        ),
        formula=_formula,
    )
)
