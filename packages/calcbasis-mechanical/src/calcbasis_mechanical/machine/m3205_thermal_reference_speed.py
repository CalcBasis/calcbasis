"""mechanical/M-3205 — thermal reference speed of a radial rolling bearing."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._bearing_heat import (
    AXOMEK,
    NSK_THERMAL,
    PARKER_PERMISSIBLE,
    PARKER_REFERENCE,
    REFERENCE_RISE,
    REFERENCE_VISCOSITY,
    balance_speed,
    heat_flow_density,
    load_factor,
    seat_area,
    torques,
)
from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-3205"


def _formula(v, ctx):
    area = seat_area(CALC_ID, v)
    mean = (v["bore"] + v["outside_diameter"]) / 2.0
    load = 0.05 * v["static_load_rating"] * 1e3
    factor = load_factor(CALC_ID, v, load)
    density = heat_flow_density(area)
    heat = density * area
    speed = balance_speed(heat, REFERENCE_VISCOSITY, mean, v["base_factor"], factor, load)
    free, loaded = torques(speed, REFERENCE_VISCOSITY, mean, v["base_factor"], factor, load)
    return {
        "reference_speed": speed,
        "reference_heat_flow": heat,
        "seat_area_used": area,
        "heat_flow_density": density,
        "cooling_factor": heat / REFERENCE_RISE,
        "reference_load": load,
        "load_factor_used": factor,
        "torque_without_load": free / 1e3,
        "torque_from_load": loaded / 1e3,
        "speed_factor": speed * mean / 1e6,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thermal reference speed of a radial bearing",
        version="1.0.0",
        summary="Speed at which a radial rolling bearing reaches 70 °C under the reference conditions of ISO 15312: 5 % of the static "
        "load rating, thin mineral oil in an oil bath and 20 °C around it.",
        keywords=(
            "thermal reference speed",
            "thermal speed rating",
            "reference speed bearing",
            "ISO 15312",
            "bearing heat balance",
            "n theta r",
            "speed rating",
            "热参考转速",
            "热额定转速",
            "参考转速",
            "轴承热平衡转速",
        ),
        inputs=(
            positive("bore", "Bore of the bearing.", "mm", "d"),
            positive("outside_diameter", "Outside diameter of the bearing.", "mm", "D"),
            positive("width", "Width of the bearing.", "mm", "B"),
            positive("static_load_rating", "Basic static radial load rating.", "kN", "C_0r"),
            positive(
                "base_factor",
                "Factor f_0r for the friction without load in an oil bath, from the catalogue or ISO 15312.",
                None,
                "f_0r",
                required=False,
                default=2.0,
                default_reason="deep groove ball bearings 62 in both published examples",
            ),
            optional(
                "load_factor",
                "Factor f_1r for the friction from the load. Left out, the formula for deep groove ball bearings is used.",
                None,
                "f_1r",
            ),
            optional("seat_area", "Area of both seats, if it is known. Left out, π·B·(D + d).", "mm**2", "A_r"),
        ),
        outputs=(
            Output("reference_speed", "Thermal reference speed.", "rpm", "n_θr"),
            Output(
                "reference_heat_flow", "Heat that leaves through the seats, equal to the friction power.", "W", "Φ_r"
            ),
            Output("seat_area_used", "Area of the seats used.", "mm**2", "A"),
            Output("heat_flow_density", "Reference heat flow density.", "W/mm**2", "q_r"),
            Output("cooling_factor", "Heat flow for each kelvin above the surroundings.", "W/K", "K_r"),
            Output("reference_load", "Reference load, 5 % of the static rating.", "N", "P_1r"),
            Output("load_factor_used", "Factor f_1r used.", "1", "f_1"),
            Output("torque_without_load", "Friction torque of oil and speed.", "N*m", "M_0"),
            Output("torque_from_load", "Friction torque of the load.", "N*m", "M_1"),
            Output("speed_factor", "Reference speed times mean diameter, in millions of mm/min.", "1", "n·d_m/10⁶"),
        ),
        formulas=(
            "π·n_θr/30000·(M_0 + M_1) = q_r·A_r",
            "M_0 = 10⁻⁷·f_0r·(ν_r·n_θr)^⅔·d_m³, ν_r = 12 mm²/s, d_m = (D + d)/2",
            "M_1 = f_1r·P_1r·d_m, P_1r = 0.05·C_0r",
            "A_r = π·B·(D + d)",
            "A_r ≤ 50000 mm²: q_r = 0.016 W/mm²",
            "A_r > 50000 mm²: q_r = 0.016·(A_r/50000)^−0.34",
            "f_1r = 0.0009·(P_1r/C_0r)^0.5 (deep groove ball bearings)",
        ),
        assumptions=(
            "The bearing is at 70 °C and the surroundings are at 20 °C. All heat leaves through the two seats.",
            "Oil bath up to the middle of the lowest ball or roller, mineral oil without EP additives.",
            "Normal clearance, no rubbing seals, horizontal shaft, inner ring turns. Lengths in mm and torques in N·mm in the formulas.",
        ),
        limitations=(
            "This speed compares bearings. It is not a limit for your machine: use mechanical/M-3206 for the real load, oil and cooling "
            "and mechanical/M-3207 for the limiting speed.",
            "Thrust bearings have other reference conditions and are not covered.",
            "ISO 15312 was not read itself. The formulas come from a bearing maker and from a paper that prints them.",
            "Some makers publish a reference speed after their own friction model, which can be twice as high.",
        ),
        sources=(NSK_THERMAL, PARKER_REFERENCE, PARKER_PERMISSIBLE, AXOMEK),
        related=("mechanical/M-3206", "mechanical/M-3207", "mechanical/M-3203", "mechanical/M-3201"),
        formula=_formula,
    )
)
