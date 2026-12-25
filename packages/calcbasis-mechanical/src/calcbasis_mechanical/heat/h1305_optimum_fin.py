"""mechanical/H-1305 — fin with the most heat for its material."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, positive
from ._fins import TAPER, best_parameter, profile

CALC_ID = "mechanical/H-1305"


def _formula(v, ctx):
    shape, h, k, rise = v["profile"], v["coefficient"], v["conductivity"], v["temperature_difference"]
    pin = shape == "pin"
    size, other = ("volume", "section_area") if pin else ("section_area", "volume")
    if v[other] is not None or (v[size] is None) == (v["wanted_heat_flow"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a {shape} fin needs either {size} or wanted_heat_flow.",
            hint="Give one of them.",
        )
    x = best_parameter(shape)
    efficiency = profile(shape, x)[0]
    pull = efficiency * x
    if v["wanted_heat_flow"] is not None:
        q = v["wanted_heat_flow"] / (rise * pull)
        t0 = (2.0 * q / (math.pi * math.sqrt(h * k))) ** (2.0 / 3.0) if pin else q**2 / (2.0 * h * k)
    elif pin:
        t0 = (8.0 * v["volume"] * 1e-9 * math.sqrt(h / k) / (math.pi * x)) ** 0.4
    else:
        t0 = ((2.0 if shape == "triangular" else 1.0) * v["section_area"] * 1e-6 * math.sqrt(2.0 * h / k) / x) ** (
            2.0 / 3.0
        )
    length = x / math.sqrt((4.0 if pin else 2.0) * h / (k * t0))
    area = math.pi * t0 * length if pin else 2.0 * length
    base = math.pi * t0**2 / 4.0 if pin else t0
    flow = efficiency * h * area * rise
    out = {
        "thickness": t0 * 1000.0,
        "length": length * 1000.0,
        "fin_parameter": x,
        "efficiency": efficiency,
        "heat_flow": flow,
        "effectiveness": flow / (h * base * rise),
    }
    if pin:
        out["needed_volume"] = base * length * 1e9
    else:
        out["needed_area"] = t0 * length * (0.5 if shape == "triangular" else 1.0) * 1e6
    if length < 2.0 * t0:
        ctx.warn("stubby_fin", "The best fin is shorter than twice its thickness, so a fin gains little here.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Best thickness and length of a fin for a given amount of material",
        version="1.0.0",
        summary=(
            "Thickness and length of a straight, triangular or pin fin that gives off the most heat for a given "
            "volume, or that gives off a wanted heat flow with the least material."
        ),
        keywords=(
            "optimum fin dimensions",
            "least material fin",
            "optimal pin fin",
            "best fin thickness",
            "fin weight optimisation",
            "最佳肋片尺寸",
            "最优肋厚",
            "肋片优化",
            "最省材料肋片",
            "针肋优化",
        ),
        inputs=(
            Param(
                "profile",
                "Straight fin of constant thickness, straight fin with a triangular section, or round pin.",
                kind="choice",
                choices=("straight", "triangular", "pin"),
            ),
            positive(
                "section_area",
                "Area of the section of a straight or triangular fin, thickness times length or half of it.",
                "mm**2",
                "A_p",
                required=False,
            ),
            positive("volume", "Volume of a pin.", "mm**3", "V_p", required=False),
            positive(
                "wanted_heat_flow",
                "Heat flow wanted from one metre of straight fin or from one pin, in place of the material.",
                "W",
                "Q_d",
                required=False,
            ),
            coefficient("coefficient", "Surface coefficient on the fin.", "h"),
            positive("conductivity", "Thermal conductivity of the fin.", "W/(m*K)", "k"),
            positive("temperature_difference", "Base above or below the fluid.", "delta_degC", "Δt"),
        ),
        outputs=(
            Output("thickness", "Best thickness at the base, or diameter of the pin.", "mm", "t_0"),
            Output("length", "Best length.", "mm", "L"),
            Output("fin_parameter", "Fin parameter m·L at the optimum.", "1", "x_m"),
            Output("efficiency", "Efficiency at the optimum.", "1", "η_f"),
            Output("heat_flow", "Heat flow of one metre of straight fin or of one pin.", "W", "Q"),
            Output("effectiveness", "Heat flow over that of the bare base.", "1", "ε_f"),
            Output("needed_area", "Section of the best straight or triangular fin.", "mm**2", "A_n"),
            Output("needed_volume", "Volume of the best pin.", "mm**3", "V_n"),
        ),
        formulas=(
            "x_m = L·√(2·h/(k·t_0)) (straight, triangular), L·√(4·h/(k·t_0)) (pin)",
            "straight: tanh x_m = 3·x_m/cosh² x_m, x_m = 1.4192",
            "pin: tanh x_m = (5/3)·x_m/cosh² x_m, x_m = 0.9193",
            "triangular: greatest I_1(2·x_m)/(I_0(2·x_m)·x_m^(1/3)), x_m = 1.3094",
            (
                "material given: t_0 = (A_n·√(2·h/k)/x_m)^(2/3) (straight), (2·A_n·√(2·h/k)/x_m)^(2/3) (triangular), "
                "(8·V_n·√(h/k)/(π·x_m))^(2/5) (pin)"
            ),
            (
                "heat given: t_0 = (Q_d/(Δt·f))²/(2·h·k) (straight, triangular), (2·Q_d/(π·Δt·f·√(h·k)))^(2/3) (pin), "
                "f = η_f·x_m"
            ),
            "A_n = t_0·L (straight), t_0·L/2 (triangular), V_n = π·t_0²·L/4 (pin)",
            "Q = η_f·h·A_f·Δt, A_f = 2·L per metre (straight, triangular), π·t_0·L (pin), ε_f = Q/(h·A_0·Δt)",
        ),
        assumptions=(
            "The tip gives off no heat, the temperature is even across the section.",
            "Coefficient and conductivity stay the same whatever the size.",
        ),
        limitations=(
            "The best fin is often too thin or too long to make: the heat flow changes little near the optimum.",
            "The spacing of several fins is a question of its own.",
        ),
        sources=(TAPER,),
        related=(
            "mechanical/H-1301",
            "mechanical/H-1304",
            "mechanical/H-1302",
        ),
        formula=_formula,
    )
)
