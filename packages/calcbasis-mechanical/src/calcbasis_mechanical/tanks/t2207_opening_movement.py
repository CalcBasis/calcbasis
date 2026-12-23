"""mechanical/T-2207 — movement and stiffness of a shell opening for the piping (API 650, P.2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, GRAVITY_INPUT, OTHER_EDITIONS, api650, positive

CALC_ID = "mechanical/T-2207"
WEIGHT = 9.8e-6  # N/mm³, water, as printed in P.2.5


def _any(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, default=0.0, default_reason="no load from the pipe")


def _coefficient(name: str, text: str, symbol: str) -> Param:
    return positive(name, text, None, symbol, required=False, hard_max=1.0)


def _formula(v, ctx):
    r, t, h, low = v["diameter"] * 500.0, v["shell_thickness"], v["liquid_level"] * 1000.0, v["opening_height"]
    e = v["elastic_modulus"]
    if low >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the opening lies above the liquid.",
            hint="opening_height is measured from the tank bottom to the centre of the opening, in mm.",
        )
    beta = 1.285 / math.sqrt(r * t)
    fade = math.exp(-beta * low)
    free = WEIGHT * v["specific_gravity"] * h * r**2 / (e * t)
    pressure = free * (1.0 - fade * math.cos(beta * low) - low / h)
    heat = v["expansion_coefficient"] * r * v["temperature_rise"]
    turn = free * (1.0 / h - beta * fade * (math.cos(beta * low) + math.sin(beta * low)))
    growth = pressure + heat
    result = {
        "radial_growth": growth,
        "rotation": math.degrees(turn),
        "pressure_growth": pressure,
        "thermal_growth": heat,
    }
    size = v["opening_diameter"]
    names = ("radial_coefficient", "longitudinal_coefficient", "circumferential_coefficient")
    loads = (v["radial_force"], v["longitudinal_moment"], v["circumferential_moment"])
    if any(v[n] is not None for n in names) and size is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the stiffness needs the outside diameter of the opening.",
            hint="Give opening_diameter together with the coefficients of Figures P-2A to P-2L.",
        )
    if any(load != 0.0 and v[n] is None for load, n in zip(loads, names, strict=True)):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a pipe load needs the stiffness coefficient of its direction.",
            hint="Read the coefficients from Figures P-2A to P-2L of API 650.",
        )
    stiff = [None if v[n] is None else v[n] * e * size ** (1 if i == 0 else 3) for i, n in enumerate(names)]
    if stiff[0] is not None:
        result["radial_stiffness"] = stiff[0] / 1e3
    if stiff[1] is not None:
        result["longitudinal_stiffness"] = stiff[1] / 1e6
    if stiff[2] is not None:
        result["circumferential_stiffness"] = stiff[2] / 1e6
        result["loaded_circumferential_rotation"] = math.degrees(loads[2] * 1e6 / stiff[2])
    if stiff[0] is not None and stiff[1] is not None:
        push, bend = loads[0] * 1e3 / stiff[0], loads[1] * 1e6 / stiff[1]
        result["loaded_deflection"] = push - low * math.tan(bend) + growth
        result["loaded_rotation"] = math.degrees(bend - math.atan(push / low) + turn)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 Appendix P movement of a shell opening",
        version="1.0.0",
        summary="How far the full tank pushes a low nozzle outwards and turns it, and the stiffness of the shell at the nozzle, as end conditions for the pipe stress analysis, by API 650, P.2.",
        keywords=(
            "API 650 Appendix P",
            "tank nozzle radial deflection rotation",
            "shell stiffness coefficient nozzle",
            "tank bulging pipe stress",
            "nozzle movement storage tank",
            "储罐管口位移转角",
            "罐壁鼓胀管道应力",
            "附录 P 接管刚度",
        ),
        inputs=(
            DIAMETER,
            positive("shell_thickness", "Shell thickness at the opening.", "mm", "t"),
            positive("liquid_level", "Largest filling height.", "m", "H"),
            GRAVITY_INPUT,
            positive("opening_height", "Height of the opening centre above the tank bottom.", "mm", "L"),
            Param(
                "temperature_rise",
                "Design temperature less installation temperature.",
                unit="delta_degC",
                symbol="ΔT",
                default=0.0,
                default_reason="no heating counted",
                hard_min=-100.0,
                hard_max=300.0,
            ),
            Param(
                "expansion_coefficient",
                "Mean thermal expansion coefficient.",
                unit="1/K",
                symbol="α",
                default=12.0e-6,
                default_reason="API 650, Table P-1a, up to 93 °C",
                hard_min=0.0,
                hard_max=3.0e-5,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity at the design temperature.",
                unit="MPa",
                symbol="E",
                default=203000.0,
                default_reason="API 650, Table P-1a at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("opening_diameter", "Outside diameter of the opening connection.", "mm", "d", required=False),
            _coefficient("radial_coefficient", "K_R/(E·d) from Figures P-2A to P-2L.", "c_R"),
            _coefficient("longitudinal_coefficient", "K_L/(E·d³) from Figures P-2A to P-2L.", "c_L"),
            _coefficient("circumferential_coefficient", "K_C/(E·d³) from Figures P-2A to P-2L.", "c_C"),
            _any("radial_force", "Radial force of the pipe, outward positive.", "kN", "F_R"),
            _any("longitudinal_moment", "Moment of the pipe in the vertical plane.", "kN*m", "M_L"),
            _any("circumferential_moment", "Moment of the pipe in the horizontal plane.", "kN*m", "M_C"),
        ),
        outputs=(
            Output("radial_growth", "Outward movement of the free shell.", "mm", "W"),
            Output("rotation", "Rotation of the free shell in the vertical plane.", "deg", "θ"),
            Output("pressure_growth", "Part of the movement from the liquid.", "mm", "W_p"),
            Output("thermal_growth", "Part of the movement from heating.", "mm", "W_T"),
            Output("radial_stiffness", "Stiffness against the radial force.", "kN/mm", "K_R"),
            Output("longitudinal_stiffness", "Stiffness against the vertical moment, for each radian.", "kN*m", "K_L"),
            Output(
                "circumferential_stiffness", "Stiffness against the horizontal moment, for each radian.", "kN*m", "K_C"
            ),
            Output("loaded_deflection", "Outward movement with the pipe loads.", "mm", "W_R"),
            Output("loaded_rotation", "Rotation in the vertical plane with the pipe loads.", "deg", "θ_L"),
            Output("loaded_circumferential_rotation", "Rotation in the horizontal plane.", "deg", "θ_C"),
        ),
        formulas=(
            "β = 1.285/√(R·t), R = D/2, w_0 = 9.8·10⁻⁶·G·H·R²/(E·t), N and mm",
            "W = W_p + W_T, W_p = w_0·[1 − e^(−β·L)·cos(β·L) − L/H], W_T = α·R·ΔT",
            "θ = w_0·{1/H − β·e^(−β·L)·[cos(β·L) + sin(β·L)]}",
            "K_R = c_R·E·d, K_L = c_L·E·d³, K_C = c_C·E·d³",
            "W_R = F_R/K_R − L·tan(M_L/K_L) + W, θ_L = M_L/K_L − arctan(F_R/(L·K_R)) + θ, θ_C = M_C/K_C",
        ),
        assumptions=(
            "The bottom holds the foot of the shell in place, and the shell is free to turn there.",
            "A negative rotation means that the upper side of the opening moves outwards more than the lower side.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "For openings in the lower half of the bottom course, with the sizes and heights of API 650, Tables 5-6a and 5-6b.",
            "The bottom is taken as cold. If it warms up with the shell, the opening moves less against the ground.",
            "Appendix P asks for this check above 36 m diameter, and below that where the purchaser specifies it.",
            "The allowable pipe loads (P.2.7) are not checked here. Settlement of the tank comes on top.",
        ),
        sources=(
            api650(
                "P.2.3 to P.2.6 and P.2.9", "Radial growth, rotation, stiffness and the sample problem of an 80 m tank."
            ),
        ),
        related=("mechanical/T-2001", "mechanical/T-2201", "mechanical/T-6011"),
        formula=_formula,
    )
)
