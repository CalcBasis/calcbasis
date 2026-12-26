"""mechanical/H-3303 — heat transfer of a rotating shaft, roll or drum."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import positive, scope_error, temperature
from ._convection import GRAVITY, US_ATMOSPHERE, air, need_range, prandtl

CALC_ID = "mechanical/H-3303"


BECKER = Source(
    title=("AE-107, Measurements of convective heat transfer from a horizontal cylinder rotating in a pool of water"),
    publisher="K. M. Becker, AB Atomenergi, Stockholm",
    year=1963,
    license_status="method_cited",
    section="Sections 2 and 4, equations 4 to 8 and 12",
    url="https://www.osti.gov/etdeweb/biblio/20930974",
    note=(
        "Read for the tests in water and for the equations of Anderson and Saunders, Etemad, and Dropkin and "
        "Carmi for air that the report reviews, with their ranges."
    ),
)


def _formula(v, ctx):
    d, turns = v["diameter"] / 1000.0, v["speed"] / 60.0
    warm, cool = v["surface_temperature"], v["fluid_temperature"]
    velocity, out = math.pi * d * turns, {}
    if v["fluid"] == "air":
        mean = (warm + cool) / 2.0 + 273.15
        need_range(CALC_ID, "the mean temperature in °C", mean - 273.15, -100.0, 500.0)
        gas = air(mean, v["pressure"] * 1000.0)
        nu_, pr, k = gas["kinematic"], gas["prandtl"], gas["conductivity"]
        re = velocity * d / nu_
        gr = GRAVITY / mean * abs(warm - cool) * d**3 / nu_**2
        need_range(CALC_ID, "the Reynolds number", re, 0.0, 433000.0)
        if re <= 8000.0:
            if re == 0.0 and gr == 0.0:
                raise scope_error(CALC_ID, "nothing moves the air.", "Give a speed or a temperature difference.")
            nusselt = 0.11 * ((0.5 * re**2 + gr) * pr) ** 0.35
        else:
            nusselt = (0.076 if re <= 65400.0 else 0.073) * re**0.7
        critical = 1.09 * math.sqrt(gr)
        out = {"grashof": gr, "ruling_speed": critical * nu_ / (math.pi * d**2) * 60.0}
        if re < critical:
            ctx.warn("natural_rules", "Natural convection rules at this speed: see also mechanical/H-3201.")
    else:
        missing = [n for n in ("density", "dynamic_viscosity", "specific_heat", "conductivity") if v[n] is None]
        if missing:
            raise CalcError("missing_input", f"{CALC_ID}: a liquid needs {', '.join(missing)}.", hint="Give them.")
        nu_, pr, k = v["dynamic_viscosity"] / 1000.0 / v["density"], prandtl(v), v["conductivity"]
        re = velocity * d / nu_
        need_range(CALC_ID, "the Reynolds number", re, 1000.0, 46000.0)
        need_range(CALC_ID, "the Prandtl number", pr, 0.7, 20.0)
        if not 2.2 <= pr <= 6.4:
            ctx.warn("prandtl", "The tests covered Prandtl numbers of 2.2 to 6.4.")
        nusselt = 0.11 * re**0.68 * pr**0.4
    h = nusselt * k / d
    return {
        "coefficient": h,
        "heat_flow": h * math.pi * d * v["length"] * (warm - cool),
        "surface_velocity": velocity,
        "reynolds": re,
        "prandtl": pr,
        "nusselt": nusselt,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rotating shaft, roll or drum: surface coefficient and heat flow",
        version="1.0.0",
        summary=(
            "Surface coefficient and heat flow of a level cylinder that turns in still air or in a pool of "
            "liquid, such as a shaft, a cooling or drying roll or a drum, with the speed above which the rotation "
            "rules over natural convection."
        ),
        keywords=(
            "rotating cylinder heat transfer",
            "rotating shaft cooling",
            "drum dryer heat loss",
            "roll cooling coefficient",
            "spinning cylinder convection",
            "旋转圆柱换热",
            "转轴散热",
            "滚筒 散热",
            "轧辊 换热系数",
            "转鼓 对流换热",
        ),
        inputs=(
            positive("diameter", "Diameter of the cylinder.", "mm", "D"),
            positive("length", "Length of the cylinder.", "m", "L"),
            Param("speed", "Speed of rotation.", unit="1/min", symbol="n", hard_min=0.0),
            temperature("surface_temperature", "Temperature of the surface.", "t_s"),
            temperature("fluid_temperature", "Temperature of the air or liquid.", "t_f"),
            Param(
                "fluid",
                "air: dry air; liquid: water or another liquid with the properties given below.",
                kind="choice",
                choices=("air", "liquid"),
                required=False,
                default="air",
                default_reason="shafts and rolls usually turn in air",
            ),
            positive(
                "pressure",
                "Pressure of the air.",
                "kPa",
                "p",
                required=False,
                default=101.325,
                default_reason="sea level",
            ),
            positive("density", "Density of the liquid.", "kg/m**3", "ρ", required=False),
            positive("dynamic_viscosity", "Dynamic viscosity of the liquid.", "mPa*s", "μ", required=False),
            positive("specific_heat", "Specific heat of the liquid.", "J/(kg*K)", "c", required=False),
            positive("conductivity", "Thermal conductivity of the liquid.", "W/(m*K)", "k", required=False),
        ),
        outputs=(
            Output("coefficient", "Mean surface coefficient.", "W/(m**2*K)", "h"),
            Output("heat_flow", "Heat flow from the curved surface; negative when it takes up heat.", "W", "Q"),
            Output("surface_velocity", "Velocity of the surface.", "m/s", "u"),
            Output("reynolds", "Reynolds number with the surface velocity and the diameter.", "1", "Re"),
            Output("grashof", "Grashof number with the diameter; air only.", "1", "Gr"),
            Output("prandtl", "Prandtl number.", "1", "Pr"),
            Output("nusselt", "Nusselt number.", "1", "Nu"),
            Output(
                "ruling_speed", "Speed above which rotation rules over natural convection; air only.", "1/min", "n_c"
            ),
        ),
        formulas=(
            "u = π·D·n, Re = u·D/ν, Gr = g·β·|t_s − t_f|·D³/ν², β = 1/T_m",
            "air, Re ≤ 8000: Nu = 0.11·[(0.5·Re² + Gr)·Pr]^0.35",
            "air, 8000 < Re ≤ 65400: Nu = 0.076·Re^0.7; to 433000: Nu = 0.073·Re^0.7",
            "liquid, 1000 ≤ Re ≤ 46000: Nu = 0.11·Re^0.68·Pr^0.4",
            "h = Nu·k/D, Q = h·π·D·L·(t_s − t_f)",
            "Re_c = 1.09·√Gr, n_c = Re_c·ν/(π·D²)",
        ),
        assumptions=(
            "The cylinder is level, long and smooth, and turns in fluid that is otherwise at rest.",
            "The properties belong to the mean of the surface and fluid temperatures; those of air are computed.",
            "The liquid is so little buoyant that rotation rules, as in the tests.",
        ),
        limitations=(
            (
                "The ends, wind or a stream across the cylinder and radiation come on top: see mechanical/H-3003 and "
                "H-4001."
            ),
            (
                "The tests in water covered Prandtl numbers of 2.2 to 6.4 and stayed within 5 % of the equation; the "
                "source found that it also meets the data for air."
            ),
            (
                "Between 8000 and 65400 the source gives two equations for air that differ by 4 %; the change at "
                "65400 is a small step."
            ),
            "A rotating disc or the face of a drum is not covered.",
        ),
        sources=(
            BECKER,
            US_ATMOSPHERE,
        ),
        related=(
            "mechanical/H-3003",
            "mechanical/H-3201",
            "mechanical/H-3305",
        ),
        formula=_formula,
    )
)
