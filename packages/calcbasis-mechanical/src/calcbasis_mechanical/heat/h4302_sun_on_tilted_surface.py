"""mechanical/H-4302 — sunshine on a surface of any direction."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import fraction, own, scope_error

CALC_ID = "mechanical/H-4302"


SUN = own(
    "Geometry of sunshine on a tilted surface",
    "Derived from the angle between two directions and from the view factors of a tilted surface to an even sky and to "
    "an even ground, (1 + cos β)/2 and (1 − cos β)/2; no empirical constant is used.",
)


def _formula(v, ctx):
    if (v["direct_normal"] is None) == (v["global_horizontal"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: give either direct_normal or global_horizontal.", hint="Not both."
        )
    height, tilt = math.radians(v["solar_elevation"]), math.radians(v["tilt"])
    turn = math.radians(v["solar_azimuth"] - v["surface_azimuth"])
    diffuse, sine = v["diffuse_horizontal"], math.sin(height)
    if v["direct_normal"] is not None:
        beam = v["direct_normal"]
    else:
        if v["solar_elevation"] < 5.0:
            raise scope_error(
                CALC_ID,
                "below 5° the direct part cannot be found from the horizontal irradiance.",
                "Give direct_normal.",
            )
        beam = (v["global_horizontal"] - diffuse) / sine
        if not 0.0 <= beam <= 1400.0:
            raise scope_error(
                CALC_ID, f"the direct irradiance would be {beam:.4g} W/m².", "Check global and diffuse irradiance."
            )
    cosine = sine * math.cos(tilt) + math.cos(height) * math.sin(tilt) * math.cos(turn)
    level = beam * sine + diffuse
    direct = beam * max(cosine, 0.0)
    sky = diffuse * (1.0 + math.cos(tilt)) / 2.0
    ground = v["ground_reflectance"] * level * (1.0 - math.cos(tilt)) / 2.0
    return {
        "irradiance": direct + sky + ground,
        "direct_part": direct,
        "diffuse_part": sky,
        "reflected_part": ground,
        "incidence_angle": math.degrees(math.acos(min(max(cosine, -1.0), 1.0))),
        "horizontal_irradiance": level,
        "direct_irradiance": beam,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Solar irradiance on a wall, roof or tilted panel",
        version="1.0.0",
        summary=(
            "Sunshine on a surface of any tilt and direction from the direct, diffuse and ground reflected parts, "
            "for a given height and direction of the sun: walls, windows, roofs, solar panels, tanks."
        ),
        keywords=(
            "solar irradiance tilted surface",
            "plane of array irradiance",
            "incidence angle sun",
            "solar radiation on vertical wall",
            "isotropic sky model",
            "倾斜面太阳辐射",
            "墙面太阳辐射强度",
            "太阳入射角",
            "光伏板辐照度",
            "朝向太阳辐射",
            "立面日照强度",
        ),
        inputs=(
            Param(
                "solar_elevation",
                "Height of the sun above the horizon.",
                unit="deg",
                symbol="γ_s",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "solar_azimuth",
                "Compass direction of the sun, clockwise from north (south is 180°).",
                unit="deg",
                symbol="a_s",
                hard_min=0.0,
                hard_max=360.0,
            ),
            Param(
                "tilt",
                "Tilt of the surface: 0 flat and facing up, 90° a wall, 180° facing down.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=180.0,
            ),
            Param(
                "surface_azimuth",
                "Compass direction the surface faces, clockwise from north.",
                unit="deg",
                symbol="a_w",
                hard_min=0.0,
                hard_max=360.0,
            ),
            Param(
                "direct_normal",
                "Direct irradiance on a surface square to the sun.",
                unit="W/m**2",
                symbol="G_n",
                hard_min=0.0,
                hard_max=1400.0,
                required=False,
            ),
            Param(
                "global_horizontal",
                "Global irradiance on the horizontal, if the direct one is not known.",
                unit="W/m**2",
                symbol="G_h",
                hard_min=0.0,
                hard_max=1800.0,
                required=False,
            ),
            Param(
                "diffuse_horizontal",
                "Diffuse irradiance of the sky on the horizontal.",
                unit="W/m**2",
                symbol="G_d",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            fraction("ground_reflectance", "Share of the sunshine that the ground reflects.", "ρ_g"),
        ),
        outputs=(
            Output("irradiance", "Irradiance on the surface.", "W/m**2", "G"),
            Output("direct_part", "Direct part of it.", "W/m**2", "G_1"),
            Output("diffuse_part", "Part from the sky.", "W/m**2", "G_2"),
            Output("reflected_part", "Part from the ground.", "W/m**2", "G_3"),
            Output("incidence_angle", "Angle between sun and normal of the surface.", "deg", "θ"),
            Output("horizontal_irradiance", "Global irradiance on the horizontal.", "W/m**2", "G_0"),
            Output("direct_irradiance", "Direct irradiance square to the sun.", "W/m**2", "G_b"),
        ),
        formulas=(
            "cos θ = sin γ_s·cos β + cos γ_s·sin β·cos(a_s − a_w)",
            "G_b = G_n or (G_h − G_d)/sin γ_s, G_0 = G_b·sin γ_s + G_d",
            "G_1 = G_b·max(cos θ, 0)",
            "G_2 = G_d·(1 + cos β)/2",
            "G_3 = ρ_g·G_0·(1 − cos β)/2",
            "G = G_1 + G_2 + G_3",
        ),
        assumptions=(
            "The sky is equally bright everywhere, and the ground is flat, wide and reflects diffusely.",
            "Nothing shades the surface.",
        ),
        limitations=(
            "On clear days the sky is brighter near the sun, so surfaces that face it get a little more.",
            "Irradiances and the position of the sun have to come from weather data or an almanac.",
            "What the surface then heats up to is in mechanical/H-4303.",
        ),
        sources=(SUN,),
        related=(
            "mechanical/H-4303",
            "mechanical/H-4304",
            "mechanical/H-7006",
        ),
        formula=_formula,
    )
)
