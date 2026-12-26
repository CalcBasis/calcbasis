"""mechanical/N-7006 — needed heat per floor area and check of the surface temperature."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_142, degrees, scope_error

CALC_ID = "mechanical/N-7006"


LIMITS = {"regular": 29.0, "short": 32.0, "nobody": 42.0}  # °C


def _formula(v, ctx):
    room, area, beta = v["room_temperature"], v["area"], v["furniture_factor"]
    heating = v["use"] == "floor_heating"
    heat = v["load"] - v["heat_from_above"] if heating else v["load"]
    if not heating and v["heat_from_above"] > 0.0:
        raise scope_error(CALC_ID, "heat from above is for heating only.", "Add it to the cooling load instead.")
    if heat <= 0.0:
        raise scope_error(CALC_ID, "the heat from above covers the load.", "No pipes are needed for heat.")
    flux = beta * heat / area
    if heating:
        t = room + 9.82 * (flux / 100.0) ** 0.969
    elif v["use"] == "floor_cooling":
        t = room - 0.171 * flux**0.989
    else:
        t = room - 0.175 * flux**0.976
    if not 0.0 <= t <= 100.0:
        raise scope_error(CALC_ID, "the surface would be colder than 0 °C or hotter than 100 °C.", "Use more area.")
    out = {"heat_from_surface": heat, "needed_flux": flux, "surface_temperature": t}
    if heating:
        limit = LIMITS[v["stay"]]
        largest = 100.0 * (max(limit - room, 0.0) / 9.82) ** (1.0 / 0.969)
        out["temperature_limit"] = limit
        out["largest_flux"] = largest
        out["extra_heat"] = max(heat - largest * area / beta, 0.0)
        if t > limit + 1e-9:
            ctx.warn("floor_too_warm", "The floor would be warmer than the limit of JGJ 142.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Radiant floor or ceiling: needed heat per area and surface temperature check",
        version="1.0.0",
        summary=(
            "Heat per area that a radiant floor or ceiling must give for the load of a room, with an allowance "
            "for furniture and heat from the floor above, and the mean surface temperature with its limit after "
            "JGJ 142."
        ),
        keywords=(
            "floor heating design",
            "heat demand per floor area",
            "floor surface temperature limit",
            "underfloor heating check",
            "furniture allowance",
            "地面平均温度",
            "地暖设计",
            "单位地面面积供热量",
            "家具遮挡系数",
            "地表面温度校核",
        ),
        inputs=(
            Param(
                "use",
                "What is heated or cooled.",
                kind="choice",
                choices=("floor_heating", "floor_cooling", "ceiling_cooling"),
                default="floor_heating",
                default_reason="the usual case",
            ),
            Param(
                "load",
                "Heating or cooling load of the room.",
                unit="W",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_from_above",
                "Heat that the floor of the storey above gives downwards into the room.",
                unit="W",
                symbol="Q_2",
                hard_min=0.0,
                default=0.0,
                default_reason="none",
            ),
            Param(
                "area",
                "Floor or ceiling area with pipes.",
                unit="m**2",
                symbol="F_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "furniture_factor",
                "Allowance for furniture that covers the floor.",
                unit="1",
                symbol="β",
                hard_min=1.0,
                hard_max=3.0,
                default=1.0,
                default_reason="nothing covers the surface",
            ),
            degrees("room_temperature", "Temperature of the air in the room.", "t_n", 0.0, 40.0),
            Param(
                "stay",
                "How long people stay on a heated floor.",
                kind="choice",
                choices=("regular", "short", "nobody"),
                default="regular",
                default_reason="strictest limit",
            ),
        ),
        outputs=(
            Output("heat_from_surface", "Heat that the surface has to give.", "W", "Q_1"),
            Output("needed_flux", "Needed heat per area.", "W/m**2", "q_1"),
            Output("surface_temperature", "Mean temperature of the surface.", "degC", "t_pj"),
            Output("temperature_limit", "Highest mean temperature of the floor.", "degC", "t_lim"),
            Output("largest_flux", "Heat per area at this limit.", "W/m**2", "q_m"),
            Output("extra_heat", "Heat that other equipment has to give because of the limit.", "W", "Q_x"),
        ),
        formulas=(
            "Q_1 = Q − Q_2",
            "q_1 = β·Q_1/F_r",
            "t_pj = t_n + 9.82·(q_1/100)^0.969 (heated floor)",
            "t_pj = t_n − 0.171·q_1^0.989 (cooled floor)",
            "t_pj = t_n − 0.175·q_1^0.976 (cooled ceiling)",
            "t_lim = 29 °C (regular stay), 32 °C (short stay), 42 °C (nobody)",
            "q_m = 100·[(t_lim − t_n)/9.82]^(1/0.969)",
            "Q_x = max[Q_1 − q_m·F_r/β, 0]",
        ),
        assumptions=(
            (
                "The formulas for the surface temperature are fits of the standard to its full equations, see "
                "mechanical/N-7004."
            ),
        ),
        limitations=(
            "When the limit is passed, insulate the building better or add other heating, as the standard asks.",
            "A cooled surface must stay above the dew point of the room: check with mechanical/N-7011.",
            (
                "Heat that goes downwards from this floor is not included; it adds to the flow of water, see "
                "mechanical/N-7008."
            ),
        ),
        sources=(JGJ_142,),
        related=(
            "mechanical/N-7004",
            "mechanical/N-7008",
            "mechanical/N-7011",
            "mechanical/H-7408",
        ),
        formula=_formula,
    )
)
