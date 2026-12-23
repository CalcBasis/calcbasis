"""mechanical/S-2305 — steam drum of a boiler: steam space, hold-up and separators."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STEAM_DRUM, liquid_heavier, positive, segment_area

CALC_ID = "mechanical/S-2305"

FOOT = 0.3048


def _formula(v, ctx):
    rl, rg = v["water_density"], v["steam_density"]
    liquid_heavier(CALC_ID, rl, rg)
    d, level, low = v["diameter"] / 1000.0, v["normal_level"] / 1000.0, v["low_level"] / 1000.0
    if not low < level < d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the levels must rise from the low trip to the normal level and stay below the top.",
            hint="Heights count from the bottom of the drum.",
        )
    steam = v["steam_flow"] / 3600.0 / rg
    space = math.pi * d**2 / 4.0 - segment_area(d, level)
    ratio = math.sqrt((rl - rg) / rg)
    velocity = steam / (2.0 * v["outlets"] * space)
    feed = v["steam_flow"] if v["feedwater_flow"] is None else v["feedwater_flow"]
    volume = (segment_area(d, level) - segment_area(d, low)) * v["length"]
    unit = 1080.0 * FOOT / 3600.0 * ratio
    out = {
        "steam_space_area": space,
        "steam_velocity": velocity,
        "allowed_velocity": 0.65 * FOOT * ratio,
        "velocity_use": velocity / (0.65 * FOOT * ratio),
        "holdup_volume": volume,
        "holdup_time": volume * rl / (feed / 60.0),
        "scrubber_area": steam / unit,
    }
    if v["circulation_ratio"] is not None:
        water = v["steam_flow"] * (v["circulation_ratio"] - 1.0) / 3600.0 / rl
        out["cyclones"] = float(math.ceil((steam + water) / (unit * FOOT**2) - 1e-9))
    if out["velocity_use"] > 1.0 + 1e-9:
        ctx.warn("steam_too_fast", "The steam above the water is faster than allowed and carries water along.")
    if out["holdup_time"] < 2.0 * (1.0 - 1e-9):
        ctx.warn("short_holdup", "The water lasts for less than two minutes when the feed fails.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steam drum of a boiler: steam velocity and water reserve",
        version="1.0.0",
        summary=(
            "Checks a horizontal steam drum: velocity of the steam above the water against its limit, minutes of "
            "water between normal level and low trip, area of the chevron scrubber and number of 12-inch cyclone "
            "separators."
        ),
        keywords=(
            "steam drum sizing",
            "boiler drum",
            "HRSG steam drum",
            "steam drum hold-up time",
            "steam space load",
            "chevron scrubber area",
            "汽包",
            "锅筒",
            "汽包尺寸",
            "蒸汽空间负荷",
            "汽包水容积",
            "旋风分离器数量",
        ),
        inputs=(
            positive("steam_flow", "Steam that the drum gives.", "kg/h", "W"),
            positive("steam_density", "Density of the saturated steam.", "kg/m**3", "ρ_g"),
            positive("water_density", "Density of the saturated water.", "kg/m**3", "ρ_l"),
            positive("diameter", "Inside diameter of the drum.", "mm", "D"),
            positive("length", "Length between the seams.", "m", "L"),
            positive("normal_level", "Normal water level above the bottom.", "mm", "h_n"),
            positive("low_level", "Level of the low trip above the bottom.", "mm", "h_1"),
            positive(
                "outlets",
                "Number of steam outlets along the drum.",
                "1",
                "n",
                required=False,
                default=2,
                default_reason="least number in the source",
                whole=True,
                hard_max=50,
            ),
            positive(
                "feedwater_flow",
                "Feed water flow, if it differs from the steam flow, for example by the blowdown.",
                "kg/h",
                "W_f",
                required=False,
            ),
            Param(
                "circulation_ratio",
                "Water that goes round over the steam made, for the number of cyclones.",
                unit="1",
                symbol="C_r",
                required=False,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("steam_space_area", "Cross-section above the normal level.", "m**2", "A_g"),
            Output("steam_velocity", "Velocity of the steam along the drum.", "m/s", "v"),
            Output("allowed_velocity", "Allowed velocity.", "m/s", "v_a"),
            Output("velocity_use", "Velocity over the allowed one.", "1", "x_v"),
            Output("holdup_volume", "Water between normal level and low trip.", "m**3", "V_h"),
            Output("holdup_time", "Time that this water lasts when the feed fails.", "min", "t_h"),
            Output("scrubber_area", "Least face area of a chevron scrubber.", "m**2", "A_s"),
            Output("cyclones", "Number of 12-inch cyclone separators.", "1", "n_c"),
        ),
        formulas=(
            "A_g = π·D²/4 − S(h_n), S(h): segment below the level h",
            "v = W/(2·n·ρ_g·A_g)",
            "v_a = 0.198·[(ρ_l − ρ_g)/ρ_g]^0.5 (m/s)",
            "V_h = [S(h_n) − S(h_1)]·L, t_h = V_h·ρ_l/W_f",
            "A_s = W/{ρ_g·0.0914·[(ρ_l − ρ_g)/ρ_g]^0.5}",
            "n_c = [W/ρ_g + W·(C_r − 1)/ρ_l]/{0.00850·[(ρ_l − ρ_g)/ρ_g]^0.5}, rounded up",
        ),
        assumptions=(
            ("The steam rises evenly along the drum, and each outlet draws from both sides."),
            ("The water in the heads is a reserve."),
        ),
        limitations=(
            (
                "The rules come from an open tutorial on heat recovery boilers. The internals of the drum are the "
                "business of their maker."
            ),
            (
                "Room for the swelling of the water at a load step comes on top; the source asks for at least 20 "
                "per cent load change a minute if nothing is known."
            ),
            ("Internals that block the steam space are not subtracted."),
        ),
        sources=(STEAM_DRUM,),
        related=(
            "mechanical/S-7006",
            "mechanical/S-2304",
            "mechanical/S-2102",
        ),
        formula=_formula,
    )
)
