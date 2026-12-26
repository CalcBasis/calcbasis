"""mechanical/H-5008 — thickness that delays freezing to GB 50264."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._gb50264 import LAMBDA, SURFACE, gb50264, outer_diameter_line, rounded

CALC_ID = "mechanical/H-5008"


DELAY = gb50264(
    "Clause 5.3.13 and its notes, clause 5.8.2",
    "Read for the equation of the thickness that delays freezing, the factor of 1.1 to 1.2 for hangers and the ambient "
    "temperature to be used. The notes derive it from the balance of heat of liquid and pipe.",
)


def _formula(v, ctx):
    outside, bore, air = v["pipe_diameter"] / 1000.0, v["bore"] / 1000.0, v["ambient_temperature"]
    if bore >= outside:
        raise scope_error(CALC_ID, "the bore is not smaller than the pipe.", "Check the diameters.")
    start, end = v["start_temperature"], v["freezing_temperature"]
    if end <= air:
        raise scope_error(CALC_ID, "the air is not colder than the freezing temperature.", "Nothing can freeze.")
    if start <= end:
        raise scope_error(CALC_ID, "the liquid starts at or below its freezing temperature.", "Check the temperatures.")
    liquid = math.pi / 4.0 * bore**2 * v["liquid_density"] * v["liquid_heat"]
    held = liquid + math.pi / 4.0 * (outside**2 - bore**2) * v["pipe_density"] * v["pipe_heat"]
    k, critical = v["conductivity"], 2.0 * v["conductivity"] / v["surface_coefficient"]
    scale = held * math.log((start - air) / (end - air)) / (7200.0 * math.pi * k * v["hanger_factor"])

    def lasting(thickness):
        outer = outside + 2.0 * thickness / 1000.0
        return scale * (math.log(outer / outside) + critical / outer)

    out = {"heat_capacity": held / 1000.0, "bare_time": lasting(0.0)}
    if out["bare_time"] >= v["time"]:
        thickness = 0.0
        ctx.warn("none_needed", "The bare pipe already lasts for this time.")
    else:
        outer = outer_diameter_line(outside, v["time"] / scale, critical)
        if outer > 150.0 * outside:
            raise scope_error(
                CALC_ID,
                "the insulation would be more than 70 times as thick as the pipe.",
                "Use heat tracing or circulation, or shorten the time.",
            )
        thickness = (outer - outside) / 2.0 * 1000.0
    out["thickness"], out["rounded_thickness"] = thickness, rounded(thickness)
    out["rounded_time"] = lasting(rounded(thickness))
    if v["chosen_thickness"] is not None:
        out["chosen_time"] = lasting(v["chosen_thickness"])
        if out["chosen_time"] < v["time"] * (1.0 - 1e-9):
            ctx.warn("too_short", "The chosen thickness does not last for the time.")
    if thickness > 200.0:
        ctx.warn("thick", "More than 200 mm: heat tracing or circulation is usually cheaper.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thickness of insulation that delays freezing or solidifying in a pipe (GB 50264)",
        version="1.0.0",
        summary=(
            "Thickness of insulation that keeps the liquid in a pipe without flow above its freezing, solidifying "
            "or crystallising temperature for a given time, from the heat held by liquid and pipe, after GB "
            "50264-2013, and the time a chosen thickness gives."
        ),
        keywords=(
            "GB 50264 freeze delay thickness",
            "prevent solidification stagnant pipe insulation",
            "time to freeze insulated pipe",
            "延迟冻结保温厚度",
            "防冻保温厚度",
            "介质凝固 停留时间",
            "管道防凝保温",
            "GB 50264 5.3.13",
            "停输时间 保温",
            "结晶 保温厚度",
        ),
        inputs=(
            positive("pipe_diameter", "Outer diameter of the pipe.", "mm", "D_0"),
            positive("bore", "Inner diameter of the pipe.", "mm", "D"),
            temperature("start_temperature", "Temperature of the liquid when the flow stops.", "T_0"),
            temperature(
                "freezing_temperature", "Temperature at which the liquid freezes, solidifies or crystallises.", "T_fr"
            ),
            temperature(
                "ambient_temperature", "Lowest temperature of the air: the mean of the yearly minima in winter.", "T_a"
            ),
            positive("time", "Time without flow that has to pass without freezing.", "h", "t_fr"),
            LAMBDA,
            SURFACE,
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ"),
            positive("liquid_heat", "Specific heat of the liquid.", "J/(kg*K)", "C"),
            positive(
                "pipe_density",
                "Density of the pipe wall.",
                "kg/m**3",
                "ρ_p",
                default=7850.0,
                default_reason="carbon steel",
            ),
            positive(
                "pipe_heat",
                "Specific heat of the pipe wall.",
                "J/(kg*K)",
                "C_p",
                default=480.0,
                default_reason="carbon steel",
            ),
            Param(
                "hanger_factor",
                "Factor for the heat lost at hangers: 1.1 for large to 1.2 for small pipes.",
                unit="1",
                symbol="K_r",
                hard_min=1.0,
                hard_max=1.5,
                default=1.2,
                default_reason="small pipes, on the safe side",
            ),
            positive("chosen_thickness", "Thickness to be checked.", "mm", "δ_c", required=False),
        ),
        outputs=(
            Output("heat_capacity", "Heat capacity of liquid and pipe per length.", "kJ/(m*K)", "C_l"),
            Output("bare_time", "Time without insulation.", "h", "t_b"),
            Output("thickness", "Thickness needed.", "mm", "δ"),
            Output("rounded_thickness", "Next step of 10 mm.", "mm", "δ_r"),
            Output("rounded_time", "Time that the rounded thickness gives.", "h", "t_r"),
            Output("chosen_time", "Time that the chosen thickness gives.", "h", "t_c"),
        ),
        formulas=(
            "V = π·D²/4, V_p = π·(D_0² − D²)/4, C_l = V·ρ·C + V_p·ρ_p·C_p",
            "ln(D_1/D_0) = 7200·K_r·π·λ·t_fr/{C_l·ln[(T_0 − T_a)/(T_fr − T_a)]} − 2·λ/(D_1·α_s)",
            "δ = (D_1 − D_0)/2, δ_r = 10 mm·⌈δ/10 mm⌉",
            "t(D_1) = C_l·ln[(T_0 − T_a)/(T_fr − T_a)]·[ln(D_1/D_0) + 2·λ/(D_1·α_s)]/(7200·π·λ·K_r)",
            "t_r = t(D_0 + 2·δ_r), t_c = t(D_0 + 2·δ_c), t_b = t(D_0)",
        ),
        assumptions=(
            (
                "Liquid and pipe wall have one temperature at any time; the heat held by the insulation is left out, "
                "on the safe side."
            ),
            "The heat of freezing is not used: the time ends when the liquid reaches the freezing temperature.",
            "The surface coefficient is that of the wind in winter, convection and radiation together.",
        ),
        limitations=(
            "Valves, instrument lines and dead ends cool faster than the pipe and freeze first.",
            (
                "Very small pipes hold little heat; when the thickness grows beyond reason, use heat tracing, "
                "mechanical/P-810, or circulation, mechanical/H-6105."
            ),
            (
                "On a thin pipe a little poor insulation can lose more than the bare pipe; the thickness found lies "
                "on the side where it helps."
            ),
            "Water can cool below 0 °C without freezing and then block the pipe at once.",
        ),
        sources=(DELAY,),
        related=(
            "mechanical/P-809",
            "mechanical/P-810",
            "mechanical/H-6105",
            "mechanical/H-5009",
            "mechanical/H-5013",
        ),
        formula=_formula,
    )
)
