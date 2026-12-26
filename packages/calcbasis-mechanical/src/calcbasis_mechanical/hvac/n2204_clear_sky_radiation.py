"""mechanical/N-2204 — clear sky solar radiation on a surface."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_SOLAR

CALC_ID = "mechanical/N-2204"


def _formula(v, ctx):
    beta = math.radians(v["altitude_angle"])
    tilt = math.radians(v["tilt"])
    normal = v["apparent_irradiation"] * math.exp(-v["extinction"] / math.sin(beta))
    sky = (1.0 + math.cos(tilt)) / 2.0
    ground = (1.0 - math.cos(tilt)) / 2.0
    direct = normal * math.cos(math.radians(v["incidence_angle"])) if v["incidence_angle"] < 90.0 else 0.0
    diffuse = v["diffuse_factor"] * normal * sky
    reflected = (normal + diffuse) * v["ground_reflectivity"] * ground
    if v["altitude_angle"] < 5.0:
        ctx.warn("low_sun", "The sun is below 5°. The air mass is long and the model is no longer accurate.")
    if v["incidence_angle"] >= 90.0:
        ctx.warn("shaded", "The sun is behind the surface. Only diffuse and reflected radiation reach it.")
    return {
        "direct_normal": normal,
        "direct": direct,
        "diffuse": diffuse,
        "reflected": reflected,
        "total": direct + diffuse + reflected,
        "sky_view": sky,
        "ground_view": ground,
        "air_mass": 1.0 / math.sin(beta),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Solar radiation on a surface under a cloudless sky (ASHRAE clear sky model)",
        version="1.0.0",
        summary=(
            "Direct, diffuse, reflected and total solar radiation on a surface of any tilt under a cloudless sky, "
            "from the height of the sun and the three constants A, B and C of the ASHRAE model."
        ),
        keywords=(
            "ASHRAE clear sky model",
            "apparent solar irradiation",
            "atmospheric extinction coefficient",
            "direct normal radiation",
            "diffuse sky radiation",
            "ground reflected radiation",
            "晴天太阳辐射",
            "大气透明度",
            "太阳直射辐射",
            "散射辐射",
            "地面反射辐射",
            "ASHRAE 晴空模型",
        ),
        inputs=(
            Param(
                "altitude_angle",
                "Height of the sun over the horizon. Work it out with mechanical/H-4301.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=90.0,
                hard_min_exclusive=True,
            ),
            Param(
                "incidence_angle",
                "Angle between the sun and the normal of the surface. Work it out with mechanical/H-4302. Above 90° the sun is behind the surface and no direct radiation reaches it.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=180.0,
            ),
            Param(
                "tilt",
                "Tilt of the surface from the horizontal: 0° a roof, 90° a wall.",
                unit="deg",
                symbol="Σ",
                hard_min=0.0,
                hard_max=180.0,
                default=90.0,
                default_reason="a vertical wall",
            ),
            Param(
                "apparent_irradiation",
                "Apparent solar irradiation A outside the atmosphere in the model: about 1230 W/m² in December and January, 1080 W/m² in midsummer.",
                unit="W/m**2",
                symbol="A",
                hard_min=800.0,
                hard_max=1400.0,
            ),
            Param(
                "extinction",
                "Atmospheric extinction coefficient B of the model: about 0.14 in winter and 0.21 in summer.",
                symbol="B",
                hard_min=0.05,
                hard_max=0.45,
            ),
            Param(
                "diffuse_factor",
                "Diffuse factor C of the model, the diffuse radiation of a cloudless sky over the direct normal radiation: about 0.058 in winter and 0.135 in midsummer.",
                symbol="C",
                hard_min=0.0,
                hard_max=0.30,
            ),
            Param(
                "ground_reflectivity",
                "Reflectivity of the ground in front of the surface: about 0.2 for grass or dark ground, 0.6 for light concrete, 0.8 for fresh snow.",
                symbol="ρ_g",
                hard_min=0.0,
                hard_max=1.0,
                default=0.2,
                default_reason="ground without snow",
            ),
        ),
        outputs=(
            Output("direct_normal", "Direct radiation on a surface that faces the sun.", "W/m**2", "I_DN"),
            Output("direct", "Direct radiation on this surface.", "W/m**2", "I_D"),
            Output("diffuse", "Diffuse radiation from the sky on this surface.", "W/m**2", "I_d"),
            Output("reflected", "Radiation the ground reflects on this surface.", "W/m**2", "I_r"),
            Output("total", "Radiation on this surface in all.", "W/m**2", "I_t"),
            Output("sky_view", "View factor of the surface to the sky.", "1", "F_WS"),
            Output("ground_view", "View factor of the surface to the ground.", "1", "F_WG"),
            Output("air_mass", "Air mass, the path of the sun through the atmosphere over the shortest one.", "1", "m"),
        ),
        formulas=(
            "m = 1/sin β",
            "I_DN = A·exp(−B/sin β)",
            "I_D = I_DN·cos θ, and 0 when θ ≥ 90°",
            "F_WS = (1 + cos Σ)/2, I_d = C·I_DN·F_WS",
            "F_WG = (1 − cos Σ)/2, I_r = (I_DN + I_d)·ρ_g·F_WG",
            "I_t = I_D + I_d + I_r",
        ),
        assumptions=(
            "The sky is cloudless, and its diffuse radiation falls evenly on the surface.",
            "The ground is an even surface of one reflectivity that fills the lower half of the view.",
            (
                "The constants A, B and C hold for the day and the place; the lecture gives values for midwinter and "
                "midsummer, and tables for the 21st of each month are in the ASHRAE handbooks."
            ),
        ),
        limitations=(
            (
                "At a low sun the air mass grows quickly and the model loses its accuracy. Below about 5° it should "
                "not be used."
            ),
            (
                "Clouds are not in the model. On a cloudy day the direct radiation falls and the diffuse radiation "
                "rises."
            ),
            (
                "Newer models of ASHRAE use the clear sky optical depths τ_b and τ_d instead of A, B and C. This is "
                "the older model, as the lecture prints it."
            ),
            "The reflection of the ground is diffuse and even. A bright wall opposite is not covered.",
        ),
        sources=(NPTEL_SOLAR,),
        related=(
            "mechanical/H-4301",
            "mechanical/H-4302",
            "mechanical/N-2201",
            "mechanical/N-2202",
            "mechanical/H-4305",
        ),
        formula=_formula,
    )
)
