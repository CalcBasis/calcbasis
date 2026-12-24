"""mechanical/M-3506 — life, driving torque and limits of a planetary roller screw."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-3506"
SKF = Source(
    title="SKF roller screws, publication 4351 EN",
    publisher="SKF",
    license_status="method_cited",
    section="Recommendations for selection, pages 10 to 21, and calculation formulas, pages 84 and 85",
    url="https://www.skf.com/skf/campaign/mechatronicsin/media/4351_EN.pdf",
    note="Read on 2026-12-23: life, mean load, reliability, speed limits, buckling, efficiency, torque and stiffness.",
)
RELIABILITY = {"90": 1.0, "95": 0.62, "96": 0.53, "97": 0.44, "98": 0.33, "99": 0.21}
SPEED_ENDS = {"fixed_free": 0.9, "fixed_supported": 3.8, "fixed_fixed": 5.6}
BUCKLING_ENDS = {"fixed_free": 0.25, "supported_supported": 1.0, "fixed_supported": 2.0, "fixed_fixed": 4.0}


def _formula(v, ctx):
    lead, nominal, core = v["lead"], v["nominal_diameter"], v["core_diameter"]
    if core is None:
        core = nominal
    elif core > nominal:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: core_diameter is larger than nominal_diameter.",
            hint="The core is the bottom of the thread of the screw shaft.",
        )
    high, low = v["load"], v["smallest_load"]
    if low is not None and low > high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: smallest_load is larger than load.",
            hint="Give the largest load of the cycle as load.",
        )
    mean = high if low is None else (low + 2.0 * high) / 3.0
    rating, speed = v["dynamic_load_rating"], v["speed"]
    life = (rating / mean) ** 3
    chosen = life * RELIABILITY[v["reliability"]]
    slope = lead / (math.pi * nominal)
    helix = math.degrees(math.atan(slope))
    friction = 0.010 if helix <= 7.0 else 0.007 * helix - 0.04
    ideal = 1.0 / (1.0 + friction / slope)
    practical = 0.9 * ideal
    back = 2.0 - 1.0 / ideal
    turn = lead / (2.0 * math.pi)  # N·m per kN
    drive = high * turn / practical
    preload = 2.0 * v["preload"] * turn * (1.0 / practical - 1.0)
    torque = drive + preload
    out = {
        "life": chosen,
        "basic_life": life,
        "life_hours": chosen * 1e6 / (60.0 * speed),
        "life_distance": chosen * lead,
        "mean_load": mean,
        "helix_angle": helix,
        "friction_coefficient": friction,
        "theoretical_efficiency": ideal,
        "efficiency": practical,
        "indirect_efficiency": max(back, 0.0),
        "holding_torque": max(high * turn * back, 0.0),
        "drive_torque": drive,
        "preload_torque": preload,
        "torque": torque,
        "power": torque * speed * math.pi / 30000.0,
        "travel_speed": lead * speed / 60.0,
        "speed_value": speed * nominal,
    }
    if mean > 0.8 * rating * (1.0 + 1e-12):
        ctx.warn(
            "mean_load_high", "The mean load is above 80 % of the load rating; the life formula does not hold there."
        )
    if v["preload"] > 0.0 and high > 2.83 * v["preload"]:
        ctx.warn("preload_lost", "The load is above 2.83 times the preload: one half of a split nut becomes loose.")
    if v["screw_type"] == "planetary":
        limit = 160000.0
    else:
        limit = 30000.0 if nominal <= 25.0 else 20000.0
    out["speed_limit"] = limit / nominal
    if speed > out["speed_limit"] * (1.0 + 1e-12):
        ctx.warn("nut_speed", f"The nut may turn at {out['speed_limit']:.4g} rpm for a short time at most.")
    if v["static_load_rating"] is not None:
        out["static_safety"] = v["static_load_rating"] / high
        if out["static_safety"] < 1.0:
            ctx.warn(
                "static_overload", "The load is above the static load rating; the rollers leave marks in the thread."
            )
    span = v["bearing_span"]
    if span is not None:
        out["critical_speed"] = 490e5 * SPEED_ENDS[v["speed_ends"]] * core / span**2
        out["permissible_speed"] = 0.8 * out["critical_speed"]
        if speed > out["permissible_speed"] * (1.0 + 1e-12):
            ctx.warn("critical_speed", "The speed is above 80 % of the critical speed of the screw shaft.")
    column = v["compressed_length"]
    if column is not None:
        out["buckling_load"] = 34.0 * BUCKLING_ENDS[v["buckling_ends"]] * core**4 / column**2  # kN
        out["shaft_stiffness"] = 165.0 * core**2 / column  # N/µm
        if high > out["buckling_load"] * (1.0 + 1e-12):
            ctx.warn("buckling", "The load is above the buckling load with its safety factor of 3.")
    return out


def _share(name: str, text: str, symbol: str) -> Output:
    return Output(name, text, "1", symbol, True)


register(
    Calculation(
        id=CALC_ID,
        name="Planetary roller screw: life, torque and limits",
        version="1.0.0",
        summary="Life of a roller screw from its load rating, the torque and power that drive it, the torque that holds it, and its "
        "limits from nut speed, critical speed and buckling.",
        keywords=(
            "planetary roller screw",
            "roller screw life",
            "roller screw torque",
            "roller screw efficiency",
            "roller screw critical speed",
            "recirculating roller screw",
            "roller screw buckling",
            "行星滚柱丝杠",
            "滚柱丝杠寿命",
            "滚柱丝杠扭矩",
            "丝杠效率",
            "丝杠临界转速",
            "丝杠压杆稳定",
        ),
        inputs=(
            positive("dynamic_load_rating", "Basic dynamic load rating of the nut from the catalogue.", "kN", "C_a"),
            positive("load", "Axial load, the largest one if it changes.", "kN", "F"),
            optional("smallest_load", "Smallest load, if the load swings between two values.", "kN", "F_min"),
            positive("lead", "Lead: travel in one turn.", "mm", "P_h"),
            positive("nominal_diameter", "Nominal diameter of the screw shaft.", "mm", "d_0"),
            optional(
                "core_diameter",
                "Core diameter of the shaft. The nominal diameter is used if it is missing.",
                "mm",
                "d_2",
            ),
            positive("speed", "Speed of the screw.", "rpm", "n"),
            Param(
                "screw_type",
                "Kind of the roller screw.",
                kind="choice",
                choices=("planetary", "recirculating"),
                default="planetary",
                default_reason="the usual kind",
            ),
            Param(
                "reliability",
                "Share of the screws in percent that reach the life.",
                kind="choice",
                choices=tuple(RELIABILITY),
                default="90",
                default_reason="basis of the load rating",
            ),
            optional("static_load_rating", "Basic static load rating from the catalogue.", "kN", "C_0a"),
            Param(
                "preload",
                "Preload between the two halves of the nut.",
                unit="kN",
                symbol="F_pr",
                default=0.0,
                default_reason="nut with axial play",
                hard_min=0.0,
            ),
            optional(
                "bearing_span", "Free length of the shaft between its bearings, for the critical speed.", "mm", "l_1"
            ),
            Param(
                "speed_ends",
                "Ends of the shaft for the critical speed.",
                kind="choice",
                choices=tuple(SPEED_ENDS),
                default="fixed_supported",
                default_reason="the usual arrangement",
            ),
            optional("compressed_length", "Loaded length of the shaft, for buckling and stiffness.", "mm", "l_2"),
            Param(
                "buckling_ends",
                "Ends of the loaded length for buckling.",
                kind="choice",
                choices=tuple(BUCKLING_ENDS),
                default="fixed_supported",
                default_reason="the usual arrangement",
            ),
        ),
        outputs=(
            Output("life", "Life in million revolutions (1 = 10⁶ revolutions).", "1", "L"),
            Output("life_hours", "Life in hours at this speed.", "h", "L_h"),
            Output("life_distance", "Life as travel of the nut.", "km", "L_s"),
            Output("torque", "Torque at the screw at a steady speed.", "N*m", "T"),
            Output("power", "Power at the screw.", "kW", "P"),
            Output("efficiency", "Efficiency from turning to pushing, for the design.", "1", "η_p"),
            Output("holding_torque", "Torque that keeps the loaded screw from turning back.", "N*m", "T_B"),
            Output("travel_speed", "Speed of the nut along the shaft.", "mm/s", "v"),
            Output("speed_limit", "Highest speed of this nut, for a short time.", "rpm", "n_max"),
            Output("static_safety", "Static load rating over the largest load.", "1", "s_0"),
            Output("permissible_speed", "80 % of the critical speed of the shaft.", "rpm", "n_p"),
            Output("buckling_load", "Buckling load with a safety factor of 3.", "kN", "F_c"),
            Output("shaft_stiffness", "Axial stiffness of the loaded length, held at one end.", "N/um", "R_s"),
            Output("mean_load", "Mean load for the life.", "kN", "F_m", True),
            _share("basic_life", "Life at 90 % reliability in million revolutions.", "L_10"),
            Output("helix_angle", "Helix angle of the thread.", "deg", "α", True),
            _share("friction_coefficient", "Friction coefficient of the screw.", "μ"),
            _share("theoretical_efficiency", "Theoretical efficiency from turning to pushing.", "η"),
            _share("indirect_efficiency", "Theoretical efficiency from pushing to turning.", "η_i"),
            Output("drive_torque", "Part of the torque from the load.", "N*m", "T_F", True),
            Output("preload_torque", "Part of the torque from the preload.", "N*m", "T_pr", True),
            Output("critical_speed", "Critical speed of the shaft.", "rpm", "n_cr", True),
            Output("speed_value", "Speed times nominal diameter, in rpm·mm.", "1", "n·d_0", True),
        ),
        formulas=(
            "L_10 = (C_a/F_m)³ in 10⁶ revolutions, F_m = (F_min + 2·F)/3 or F; times 0.62, 0.53, 0.44, 0.33, 0.21 for 95 to 99 %",
            "η = 1/(1 + π·d_0·μ/P_h), η_p = 0.9·η; μ = 0.010 up to α = 7°, then 0.007·α − 0.04",
            "T = F·P_h/(2000·π·η_p) + F_pr·P_h/(1000·π)·(1/η_p − 1), P = π·n·T/30000",
            "T_B = F·P_h·(2 − 1/η)/(2000·π)",
            "n_cr = 490·10⁵·f_1·d_2/l_1², f_1 = 0.9, 3.8 or 5.6; use 0.8·n_cr",
            "F_c = 34000·f_3·d_2⁴/l_2², f_3 = 0.25, 1, 2 or 4; R_s = 165·d_2²/l_2",
        ),
        assumptions=(
            "Steady speed. The load acts along the axis and in the centre.",
            "The load swings in a straight line between the two values, if two are given.",
            "Steel shaft, hardened thread of 654 HV or more, lubricated with a clean oil or grease.",
        ),
        limitations=(
            "Side forces and tilting shorten the life and are not in the formula.",
            "Speeding up the masses needs more torque. Add the inertia times the angular acceleration.",
            "The torque of seals, support bearings and guides is not included.",
            "Efficiency, speed limits and friction come from one maker. Use the values of your maker where they differ.",
        ),
        sources=(SKF,),
        related=("mechanical/M-3501", "mechanical/M-7302"),
        formula=_formula,
    )
)
