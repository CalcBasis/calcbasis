"""mechanical/N-2207 — load of a cooling coil with bypass."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_LOADS, missing, scope_error

CALC_ID = "mechanical/N-2207"


def _formula(v, ctx):
    ti, wi, to, wo = (v[k] for k in ("room_temperature", "room_humidity", "outdoor_temperature", "outdoor_humidity"))
    warm = wet = 0.0
    if v["fresh_air"] > 0.0:
        if None in (ti, wi, to, wo):
            raise missing(
                CALC_ID, "fresh air needs both states.", "Give temperature and humidity indoors and outdoors."
            )
        mass = v["density"] * v["fresh_air"] / 3600.0
        warm = mass * (1.006 + 1.86 * wo) * (to - ti)
        wet = mass * 2501.0 * (wo - wi)
    x = v["bypass"]
    room = (v["room_sensible"], v["room_latent"])
    effective = (room[0] + x * warm, room[1] + x * wet)
    coil = (effective[0] + (1.0 - x) * warm + v["duct_sensible"], effective[1] + (1.0 - x) * wet + v["duct_latent"])
    total = sum(coil)
    if total <= 0.0:
        raise scope_error(CALC_ID, "the coil has no cooling load.", "The fresh air cools more than the room needs.")
    if coil[1] < 0.0:
        ctx.warn("dry_fresh_air", "The fresh air is so dry that no water condenses: the sensible part sizes the coil.")
        total = coil[0]
    out = {
        "capacity": v["safety"] * total,
        "coil_load": total,
        "coil_sensible": coil[0],
        "coil_latent": coil[1],
        "effective_sensible": effective[0],
        "effective_latent": effective[1],
        "fresh_sensible": warm,
        "fresh_latent": wet,
    }
    for name, pair in (("room_factor", room), ("effective_factor", effective), ("coil_factor", coil)):
        if min(pair) >= 0.0 and sum(pair) > 0.0:
            out[name] = pair[0] / sum(pair)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling capacity from room load and fresh air with the bypass of the coil",
        version="1.0.0",
        summary=(
            "Adds the load of the room, the fresh air that passes the coil and the part that slips through "
            "untouched, duct and fan heat, and gives the capacity of the coil with the sensible heat factors of "
            "room and coil."
        ),
        keywords=(
            "cooling capacity required",
            "coil load with bypass factor",
            "room sensible heat factor",
            "effective room load",
            "grand sensible heat factor",
            "盘管冷负荷",
            "旁通系数",
            "房间显热比",
            "制冷量",
            "新风旁通",
        ),
        inputs=(
            Param(
                "room_sensible", "Sensible load of the room, without fresh air.", unit="kW", symbol="Q_sr", hard_min=0.0
            ),
            Param("room_latent", "Latent load of the room, without fresh air.", unit="kW", symbol="Q_lr", hard_min=0.0),
            Param(
                "fresh_air",
                "Fresh air through the coil.",
                unit="m**3/h",
                symbol="L_f",
                hard_min=0.0,
                default=0.0,
                default_reason="no fresh air",
            ),
            Param(
                "bypass",
                "Bypass factor of the coil.",
                symbol="X",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="all air touches the coil",
            ),
            Param(
                "room_temperature",
                "Temperature of the room, for the fresh air.",
                unit="degC",
                symbol="t_i",
                hard_min=0.0,
                hard_max=45.0,
                required=False,
            ),
            Param(
                "room_humidity",
                "Water in the air of the room, kg per kg of dry air.",
                symbol="W_i",
                hard_min=0.0,
                hard_max=0.1,
                required=False,
            ),
            Param(
                "outdoor_temperature",
                "Temperature outdoors.",
                unit="degC",
                symbol="t_o",
                hard_min=-40.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "outdoor_humidity",
                "Water in the outdoor air, kg per kg of dry air.",
                symbol="W_o",
                hard_min=0.0,
                hard_max=0.1,
                required=False,
            ),
            Param(
                "density",
                "Mass of dry air per volume of fresh air.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "duct_sensible",
                "Heat of return duct and return fan.",
                unit="kW",
                symbol="Q_sd",
                hard_min=0.0,
                default=0.0,
                default_reason="ducts inside the building",
            ),
            Param(
                "duct_latent",
                "Latent load by leaks of the return duct.",
                unit="kW",
                symbol="Q_ld",
                hard_min=0.0,
                default=0.0,
                default_reason="tight ducts",
            ),
            Param(
                "safety",
                "Safety factor on the capacity.",
                symbol="s_f",
                hard_min=1.0,
                hard_max=2.0,
                default=1.0,
                default_reason="none",
            ),
        ),
        outputs=(
            Output("capacity", "Cooling capacity needed.", "kW", "Q_0"),
            Output("coil_load", "Load of the coil.", "kW", "Q_c"),
            Output("coil_sensible", "Sensible part.", "kW", "Q_sc"),
            Output("coil_latent", "Latent part.", "kW", "Q_lc"),
            Output(
                "effective_sensible", "Sensible load of the room with the fresh air that slips through.", "kW", "Q_se"
            ),
            Output("effective_latent", "Latent load of the room with that air.", "kW", "Q_le"),
            Output("fresh_sensible", "Sensible load of all fresh air.", "kW", "Q_sf"),
            Output("fresh_latent", "Latent load of all fresh air.", "kW", "Q_lf"),
            Output("room_factor", "Sensible heat factor of the room alone.", "1", "x_r"),
            Output("effective_factor", "Sensible heat factor with the bypassed air.", "1", "x_e"),
            Output("coil_factor", "Sensible heat factor of the coil.", "1", "x_c"),
        ),
        formulas=(
            "Q_sf = ρ·L_f/3600·(1.006 + 1.86·W_o)·(t_o − t_i)",
            "Q_lf = ρ·L_f/3600·2501·(W_o − W_i)",
            "Q_se = Q_sr + X·Q_sf, Q_le = Q_lr + X·Q_lf",
            "Q_sc = Q_se + (1 − X)·Q_sf + Q_sd",
            "Q_lc = Q_le + (1 − X)·Q_lf + Q_ld",
            "Q_c = Q_sc + Q_lc, Q_0 = s_f·Q_c",
            "x_r = Q_sr/(Q_sr + Q_lr), x_e = Q_se/(Q_se + Q_le), x_c = Q_sc/Q_c",
        ),
        assumptions=(
            "The bypassed part of the fresh air reaches the room in its outdoor state.",
            "The bypass moves load from the coil to the room; the sum stays the same.",
        ),
        limitations=(
            (
                "Choose the dew point of the coil by the effective factor, not by that of the room: see "
                "mechanical/N-5003."
            ),
            "Reheat is not included: see mechanical/N-5004.",
        ),
        sources=(NPTEL_LOADS,),
        related=(
            "mechanical/N-5003",
            "mechanical/N-5004",
            "mechanical/N-2110",
        ),
        formula=_formula,
    )
)
