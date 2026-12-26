"""mechanical/N-7004 — heat of a radiant floor, ceiling or wall."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_142, bisect, degrees, one_of, scope_error

CALC_ID = "mechanical/N-7004"


HEATING = {"floor_heating": True, "ceiling_heating": True, "floor_cooling": False, "ceiling_cooling": False}


def _parts(surface: str, t: float, air: float, others: float) -> tuple[float, float]:
    d = t - air
    radiation = 5e-8 * ((t + 273.0) ** 4 - (others + 273.0) ** 4)
    if surface == "ceiling_heating":
        return radiation, math.copysign(0.134 * abs(d) ** 1.25, d)
    if surface == "floor_cooling":
        return radiation, math.copysign(0.87 * abs(d) ** 1.25, d)
    if surface == "wall":
        return radiation, 1.78 * abs(d) ** 0.32 * d
    return radiation, 2.13 * abs(d) ** 0.31 * d


def _formula(v, ctx):
    surface, air = v["surface"], v["room_temperature"]
    others = air if v["other_surfaces"] is None else v["other_surfaces"]
    known = one_of(CALC_ID, v, ("surface_temperature", "heat_flux"))
    heating = HEATING.get(surface)
    if known == "heat_flux":
        if heating is None:
            heating = v["wall_use"] == "heating"
        wanted = v["heat_flux"] if heating else -v["heat_flux"]
        low = -270.0
        if sum(_parts(surface, low, air, others)) > wanted:
            raise scope_error(CALC_ID, "no surface can take up so much heat.", "Check the heat per area.")
        t = bisect(lambda x: sum(_parts(surface, x, air, others)) - wanted, low, 300.0)
        if t < 0.0:
            raise scope_error(CALC_ID, "the surface would be below 0 °C.", "Take a larger surface.")
        if t > 120.0:
            raise scope_error(CALC_ID, "the surface would be above 120 °C.", "Take a larger surface.")
    else:
        t = v["surface_temperature"]
    if heating is not None and (t < air if heating else t > air):
        raise scope_error(
            CALC_ID,
            "the temperatures do not fit the use of the surface.",
            "A heated surface is warmer and a cooled one colder than the air.",
        )
    radiation, convection = _parts(surface, t, air, others)
    out = {
        "flux": radiation + convection,
        "radiation": radiation,
        "convection": convection,
        "mean_surface_temperature": t,
    }
    if abs(t - air) > 1e-6:
        out["coefficient"] = (radiation + convection) / (t - air)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Radiant floor, ceiling or wall: heat per area",
        version="1.0.0",
        summary=(
            "Heat that a heated or cooled floor, ceiling or wall gives to a room by radiation and by convection, "
            "from its mean surface temperature, or the surface temperature needed for a heat per area, after JGJ "
            "142."
        ),
        keywords=(
            "radiant heating heat flux",
            "underfloor heating output",
            "chilled ceiling capacity",
            "radiant floor surface temperature",
            "radiant cooling",
            "辐射供暖",
            "地暖散热量",
            "辐射供冷",
            "顶棚供冷量",
            "地面辐射供暖单位面积散热量",
        ),
        inputs=(
            Param(
                "surface",
                "What is heated or cooled.",
                kind="choice",
                choices=("floor_heating", "floor_cooling", "ceiling_heating", "ceiling_cooling", "wall"),
            ),
            Param(
                "surface_temperature",
                "Mean temperature of the surface. Give this or the heat per area.",
                unit="degC",
                symbol="t_ps",
                hard_min=0.0,
                hard_max=120.0,
                required=False,
            ),
            Param(
                "heat_flux",
                "Heat per area, as a positive number for heating and for cooling.",
                unit="W/m**2",
                symbol="q_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
                required=False,
            ),
            Param(
                "wall_use",
                "For a wall with a given heat per area: whether it heats or cools.",
                kind="choice",
                choices=("heating", "cooling"),
                default="heating",
                default_reason="the usual case",
            ),
            degrees("room_temperature", "Temperature of the air in the room.", "t_n", 0.0, 50.0),
            Param(
                "other_surfaces",
                "Mean temperature of the other surfaces, weighted by area; that of the air if left out.",
                unit="degC",
                symbol="t_fj",
                hard_min=-10.0,
                hard_max=60.0,
                required=False,
            ),
        ),
        outputs=(
            Output("flux", "Heat per area given to the room; negative when it cools.", "W/m**2", "q"),
            Output("radiation", "Part by radiation.", "W/m**2", "q_f"),
            Output("convection", "Part by convection.", "W/m**2", "q_d"),
            Output("mean_surface_temperature", "Mean temperature of the surface.", "degC", "t_pj"),
            Output("coefficient", "Heat per area over the difference to the air.", "W/(m**2*K)", "α_t"),
        ),
        formulas=(
            "q = q_f + q_d",
            "q_f = 5·10⁻⁸·[(t_pj + 273)⁴ − (t_fj + 273)⁴]",
            "q_d = 0.134·(t_pj − t_n)^1.25 (heated ceiling)",
            "q_d = 2.13·|t_pj − t_n|^0.31·(t_pj − t_n) (heated floor, cooled ceiling)",
            "q_d = 1.78·|t_pj − t_n|^0.32·(t_pj − t_n) (wall)",
            "q_d = −0.87·(t_n − t_pj)^1.25 (cooled floor)",
            "α_t = q/(t_pj − t_n)",
        ),
        assumptions=(
            "The whole ceiling, floor or wall has the mean temperature.",
            "Air moves by natural convection only.",
            ("The equation for the cooled floor is used with the amount of the difference and the sign of cooling."),
        ),
        limitations=(
            "Sun on a cooled floor and lamps add much more heat; that is not covered.",
            (
                "Whether the pipes can bring the heat to the surface depends on the build-up, see annex B of JGJ 142 "
                "or the data of the maker."
            ),
            (
                "The short formula of the standard in mechanical/N-7006 gives a floor about 0.6 K colder at 60 W/m² "
                "than these equations with all surfaces at the temperature of the air."
            ),
            "For the limits of floor temperatures see mechanical/N-7006 and N-1109, for condensation N-7011.",
        ),
        sources=(JGJ_142,),
        related=(
            "mechanical/N-7006",
            "mechanical/N-7011",
            "mechanical/N-1109",
            "mechanical/H-4004",
        ),
        formula=_formula,
    )
)
