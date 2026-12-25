"""mechanical/H-1304 — fins with a tapering section."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import coefficient, positive, scope_error, temperature
from ._fins import AHTT_TAPER, TAPER, profile

CALC_ID = "mechanical/H-1304"


def _formula(v, ctx):
    t0, length, width = v["base_thickness"] / 1000.0, v["length"] / 1000.0, v["width"] / 1000.0
    h, k, rise = v["coefficient"], v["conductivity"], v["base_temperature"] - v["fluid_temperature"]
    if rise == 0.0:
        raise scope_error(CALC_ID, "base and fluid have the same temperature.", "Give two temperatures.")
    cone = v["profile"] == "cone"
    x = length * math.sqrt((4.0 if cone else 2.0) * h / (k * t0))
    if x > 100.0:
        raise scope_error(CALC_ID, f"the fin parameter {x:.4g} is above 100.", "Only the root of such a fin works.")
    efficiency, tip = profile(v["profile"], x)
    area = math.pi * t0 * length / 2.0 if cone else 2.0 * width * length
    base = math.pi * t0**2 / 4.0 if cone else width * t0
    volume = base * length * {"triangular": 1.0 / 2.0, "parabolic": 1.0 / 3.0, "cone": 1.0 / 3.0}[v["profile"]]
    straight = (2.0 if cone else 1.0) * area * h * rise * math.tanh(x) / x
    flow = efficiency * h * area * rise
    out = {
        "fin_parameter": x,
        "efficiency": efficiency,
        "heat_flow": flow,
        "effectiveness": flow / (h * base * rise),
        "tip_temperature": v["fluid_temperature"] + tip * rise,
        "volume": volume * 1e6,
        "straight_heat_flow": straight,
    }
    if v["density"] is not None:
        out["mass"] = v["density"] * volume
    if t0 > length / 2.0:
        ctx.warn("thick_fin", "The base is thicker than half the length, so the fin is not slender.")
    if h * t0 / (2.0 * k) > 0.1:
        ctx.warn("uneven_section", "h·t_0/(2·k) is above 0.1: the temperature varies across the fin.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tapered fins and spines: efficiency and heat flow",
        version="1.0.0",
        summary=(
            "Efficiency, heat flow and tip temperature of straight fins with a triangular or concave parabolic "
            "section and of conical spines, and their weight against a straight fin of the same base and length."
        ),
        keywords=(
            "triangular fin efficiency",
            "parabolic fin efficiency",
            "conical spine fin",
            "tapered fin heat transfer",
            "fin of variable cross section",
            "三角形肋效率",
            "抛物线肋",
            "锥形针肋",
            "变截面肋片",
            "渐缩肋片",
        ),
        inputs=(
            Param(
                "profile",
                "Straight fin with a triangular or a concave parabolic section, or a conical spine.",
                kind="choice",
                choices=("triangular", "parabolic", "cone"),
            ),
            positive(
                "base_thickness", "Thickness of the fin at its base, or diameter of the spine there.", "mm", "t_0"
            ),
            positive("length", "Length of the fin from base to tip.", "mm", "L"),
            positive(
                "width",
                "Width of a straight fin along the wall; 1 m when left out.",
                "mm",
                "w",
                default=1000.0,
                default_reason="results per metre of fin",
            ),
            coefficient("coefficient", "Surface coefficient on the fin.", "h"),
            positive("conductivity", "Thermal conductivity of the fin.", "W/(m*K)", "k"),
            temperature("base_temperature", "Temperature of the base.", "t_b"),
            temperature("fluid_temperature", "Temperature of the fluid.", "t_f"),
            positive("density", "Density of the fin, for its mass.", "kg/m**3", "ρ", required=False),
        ),
        outputs=(
            Output("fin_parameter", "Fin parameter m·L.", "1", "x_m"),
            Output("efficiency", "Efficiency of the fin.", "1", "η_f"),
            Output("heat_flow", "Heat flow of the fin.", "W", "Q"),
            Output("effectiveness", "Heat flow over that of the bare base.", "1", "ε_f"),
            Output("tip_temperature", "Temperature at the tip.", "degC", "t_t"),
            Output("volume", "Volume of the fin.", "cm**3", "V"),
            Output("mass", "Mass of the fin.", "kg", "m"),
            Output(
                "straight_heat_flow",
                "Heat flow of a fin or pin of constant section with the same base and length and an insulated tip.",
                "W",
                "Q_r",
            ),
        ),
        formulas=(
            "x_m = L·√(2·h/(k·t_0)) (straight fins), L·√(4·h/(k·t_0)) (cone)",
            "triangular: η_f = I_1(2·x_m)/(x_m·I_0(2·x_m)), t_t = t_f + (t_b − t_f)/I_0(2·x_m)",
            "parabolic: η_f = 2/(1 + √(1 + 4·x_m²)), t_t = t_f",
            "cone: η_f = 2·I_2(2·x_m)/(x_m·I_1(2·x_m)), t_t = t_f + (t_b − t_f)·x_m/I_1(2·x_m)",
            "Q = η_f·h·A_f·(t_b − t_f), A_f = 2·w·L (straight), π·t_0·L/2 (cone), ε_f = Q/(h·A_0·(t_b − t_f))",
            "V = w·t_0·L/2 (triangular), w·t_0·L/3 (parabolic), π·t_0²·L/12 (cone), m = ρ·V",
            "Q_r = h·A_r·(t_b − t_f)·tanh(x_m)/x_m, A_r = 2·w·L or π·t_0·L",
        ),
        assumptions=(
            "The temperature is even across the section, and the fin tapers to nothing at its tip.",
            "Coefficient and conductivity are the same everywhere.",
        ),
        limitations=(
            "The fin has to be slender: the taper may add little to its surface.",
            "Annular fins are in mechanical/V-9402, fins of constant section in mechanical/H-1301.",
        ),
        sources=(
            AHTT_TAPER,
            TAPER,
        ),
        related=(
            "mechanical/H-1301",
            "mechanical/H-1305",
            "mechanical/H-1303",
            "mechanical/V-9402",
        ),
        formula=_formula,
    )
)
