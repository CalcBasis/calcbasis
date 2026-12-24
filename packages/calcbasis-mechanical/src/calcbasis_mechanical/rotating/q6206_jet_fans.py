"""mechanical/Q-6206 — jet fans for the longitudinal ventilation of a tunnel."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, scope_error

CALC_ID = "mechanical/Q-6206"


def _formula(v, ctx):
    area, speed, rho = v["tunnel_area"], v["air_velocity"], v["density"]
    if v["perimeter"] < 2.0 * math.sqrt(math.pi * area) * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the perimeter is shorter than that of a circle of the same area.",
            hint="Check area and perimeter.",
        )
    if v["fan_velocity"] <= speed:
        raise scope_error(CALC_ID, "the jet is not faster than the air of the tunnel.", "Such a fan gives no thrust.")
    if v["fan_flow"] / v["fan_velocity"] >= area:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the fan outlet is wider than the tunnel.", hint="Check the units."
        )
    losses = v["portal_loss"] + v["friction_factor"] * v["length"] * v["perimeter"] / (4.0 * area)
    needed = losses * 0.5 * rho * speed * speed + v["adverse_pressure"]
    thrust = v["installation_efficiency"] * rho * v["fan_flow"] * (v["fan_velocity"] - speed)
    exact = max(0.0, needed) * area / thrust
    if needed <= 0.0:
        ctx.warn("no_fan_needed", "Wind and buoyancy alone move the air at the wanted velocity.")
    return {
        "fans": float(math.ceil(exact * (1.0 - 1e-12))),
        "needed_pressure": needed,
        "fan_pressure": thrust / area,
        "static_thrust": rho * v["fan_flow"] * v["fan_velocity"],
        "effective_thrust": thrust,
        "tunnel_flow": area * speed,
        "exact_fans": exact,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Jet fans for the longitudinal ventilation of a tunnel",
        version="1.0.0",
        summary="Pressure that the air in a tunnel needs at a wanted velocity, against wall friction, portals, wind and buoyancy, the thrust that one jet fan gives to the moving air and the number of fans.",
        keywords=(
            "jet fan thrust",
            "tunnel ventilation",
            "longitudinal ventilation",
            "number of jet fans",
            "impulse fan",
            "射流风机",
            "隧道通风",
            "纵向通风",
            "射流风机推力",
            "风机台数",
        ),
        inputs=(
            Param(
                "tunnel_area",
                "Free cross section of the tunnel.",
                unit="m**2",
                symbol="A_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "perimeter", "Perimeter of that section.", unit="m", symbol="U", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("length", "Length of the tunnel.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "air_velocity",
                "Wanted velocity of the air in the tunnel.",
                unit="m/s",
                symbol="v_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction_factor",
                "Darcy friction factor of the walls.",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "portal_loss",
                "Loss factor of inlet and outlet together; 1.5 for a sharp inlet and a free outlet.",
                symbol="ζ",
                hard_min=0.0,
            ),
            Param(
                "adverse_pressure",
                "Pressure of wind, buoyancy and traffic against the flow; negative if it helps.",
                unit="Pa",
                symbol="Δp_a",
                required=False,
                default=0.0,
                default_reason="none",
            ),
            Param(
                "fan_flow", "Flow of one jet fan.", unit="m**3/s", symbol="Q_j", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "fan_velocity",
                "Velocity at the outlet of the fan.",
                unit="m/s",
                symbol="v_j",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "installation_efficiency",
                "Share of the thrust that reaches the air, less near walls and in niches.",
                symbol="η_i",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1.2,
                default_reason="air at 20 °C near sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("fans", "Number of jet fans, rounded up.", "1", "n"),
            Output("needed_pressure", "Pressure that the fans must give.", "Pa", "Δp"),
            Output("fan_pressure", "Pressure rise in the tunnel by one fan.", "Pa", "Δp_j"),
            Output("static_thrust", "Thrust of one fan in still air.", "N", "T_0"),
            Output("effective_thrust", "Thrust that one fan gives to the moving air.", "N", "T"),
            Output("tunnel_flow", "Air flow in the tunnel.", "m**3/s", "Q_t"),
            Output("exact_fans", "Number of fans before rounding.", "1", "n'"),
        ),
        formulas=(
            "Δp = (ζ + f·L·U/(4·A_t))·ρ/2·v_t² + Δp_a",
            "T_0 = ρ·Q_j·v_j, T = η_i·ρ·Q_j·(v_j − v_t)",
            "Δp_j = T/A_t, n = Δp/Δp_j",
        ),
        assumptions=(
            "The jet mixes fully with the air before the next fan.",
            "The density is the same along the tunnel.",
        ),
        limitations=(
            "The air velocity against smoke in a fire comes from the rules for tunnels, not from here.",
            "Vehicles that stand or move against the flow add drag; put it into the adverse pressure.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/Q-6001",
            "mechanical/P-303",
        ),
        formula=_formula,
    )
)
