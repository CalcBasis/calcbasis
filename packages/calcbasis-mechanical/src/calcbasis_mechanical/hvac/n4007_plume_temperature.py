"""mechanical/N-4007 — temperature and width of a smoke plume."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, NISTIR_5516, ZERO, scope_error
from ._smoke import AIR_GAS, AMBIENT, CONVECTIVE, FIRE, PRESSURE

CALC_ID = "mechanical/N-4007"


def _formula(v, ctx):
    convective, ambient = v["convective_fraction"] * v["heat_release"], v["ambient_temperature"] + ZERO
    rise = v["height"] - v["virtual_origin"]
    if rise <= 0.0:
        raise scope_error(CALC_ID, "the height lies below the virtual origin.", "Take a point higher up.")
    flames = 0.166 * convective**0.4
    if v["height"] <= flames:
        ctx.warn("in_the_flames", "This height is within the flames, where the equations do not hold.")
    pressure, heat = 1000.0 * v["atmospheric_pressure"], v["specific_heat"]
    density = pressure / (AIR_GAS * ambient)
    mass = 0.071 * convective ** (1 / 3) * rise ** (5 / 3) + 0.071 * 0.026 * convective
    axis = 9.1 * (ambient / (GRAVITY * (heat * density) ** 2)) ** (1 / 3) * convective ** (2 / 3) / rise ** (5 / 3)
    mean = convective / (mass * heat)
    if axis > 1500.0:
        raise scope_error(CALC_ID, "the plume would be hotter than any flame.", "Take a point above the flames.")
    if mean < 2.0:
        ctx.warn("weak_plume", "The plume is less than 2 K warmer than the air, too little for these equations.")
    if v["space_width"] is not None and v["height"] / 2.0 > v["space_width"]:
        ctx.warn("plume_meets_walls", "The plume is wider than the space, so smoke fills the whole section.")
    return {
        "axis_temperature": v["ambient_temperature"] + axis,
        "mean_temperature": v["ambient_temperature"] + mean,
        "plume_diameter": v["height"] / 2.0,
        "mass_flow": mass,
        "volume_flow": mass * AIR_GAS * (ambient + mean) / pressure,
        "flame_height": flames,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Temperature, width and flow of a smoke plume at a height (NISTIR 5516)",
        version="1.0.0",
        summary=(
            "Temperature on the axis of a fire plume and its mean temperature at a height above the fuel, with "
            "the width of the visible smoke, the mass flow and the volume flow, after the equations of Heskestad."
        ),
        keywords=(
            "plume centerline temperature",
            "plume diameter",
            "plume mass flow",
            "virtual origin",
            "smoke temperature above a fire",
            "atrium fire test",
            "羽流中心温度",
            "羽流直径",
            "羽流平均温度",
            "烟羽流宽度",
        ),
        inputs=(
            FIRE,
            Param(
                "height",
                "Height above the top of the fuel.",
                unit="m",
                symbol="z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "virtual_origin",
                "Virtual origin of the plume above the fuel, from mechanical/N-4006; negative below it.",
                unit="m",
                symbol="z_0",
                default=0.0,
                default_reason="no correction, as in the simple equation",
            ),
            CONVECTIVE,
            AMBIENT,
            PRESSURE,
            Param(
                "specific_heat",
                "Specific heat of the smoke.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.9,
                hard_max=1.3,
                default=1.0,
                default_reason="value of the report",
            ),
            Param(
                "space_width",
                "Least width of the space, to check whether the plume meets the walls.",
                unit="m",
                symbol="w_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("axis_temperature", "Temperature on the axis of the plume.", "degC", "t_c"),
            Output("mean_temperature", "Mean temperature of the plume.", "degC", "t_p"),
            Output("plume_diameter", "Width of the visible plume.", "m", "D_p"),
            Output("mass_flow", "Mass flow of the plume.", "kg/s", "M"),
            Output("volume_flow", "Volume flow of the plume.", "m**3/s", "V"),
            Output("flame_height", "Height of the flames by the simple equation.", "m", "z_s"),
        ),
        formulas=(
            "Q_c = χ_c·Q",
            "M = 0.071·Q_c^(1/3)·(z − z_0)^(5/3)·[1 + 0.026·Q_c^(2/3)·(z − z_0)^(−5/3)]",
            "t_c = t_0 + 9.1·(T_0/(g·c_p²·ρ_0²))^(1/3)·Q_c^(2/3)/(z − z_0)^(5/3), T_0 = t_0 + 273.15",
            "t_p = t_0 + Q_c/(M·c_p)",
            "ρ_0 = p_a/(R·T_0), V = M·R·(t_p + 273.15)/p_a, R = 287 J/(kg·K)",
            "D_p = z/2",
            "z_s = 0.166·Q_c^(2/5)",
        ),
        assumptions=(
            "The plume rises freely, away from walls, above the flames.",
            "The air around it has one temperature.",
        ),
        limitations=(
            "The width is uncertain by +5 to −40 %.",
            "Below the top of the flames the equations do not hold; a warning appears.",
            (
                "When the plume fills the space from wall to wall, which happens above twice its width, smoke fills "
                "the whole section."
            ),
            (
                "The report gives the equations of NFPA 92B of 1991. The current NFPA 92 has to be bought and was not "
                "compared."
            ),
        ),
        sources=(NISTIR_5516,),
        related=(
            "mechanical/N-4006",
            "mechanical/N-4111",
            "mechanical/N-4112",
        ),
        formula=_formula,
    )
)
