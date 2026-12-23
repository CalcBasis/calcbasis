"""mechanical/M-3121 — track roller or cam follower: stud, track, contact pressure and life."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._contact import HERTZ
from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-3121"
NSK = Source(
    title="Needle Roller Bearings (catalogue)",
    publisher="NSK",
    license_status="cite_only",
    section="cam followers and roller followers, pages B180 to B193, table 7",
    url="https://www.nsk.com/content/dam/nsk/am/en_us/documents/bearings-americas/Needle-Roller-Bearings.pdf",
    note="Maximum permissible load, permissible track load at 40 HRC and its coefficient for other hardness.",
)
HARDNESS = (20.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0, 55.0, 58.0)
COEFFICIENT = (0.4, 0.5, 0.6, 0.8, 1.0, 1.4, 1.9, 2.6, 3.2)
REDUCED_MODULUS = 206000.0 / (2.0 * (1.0 - 0.3**2))  # N/mm², steel on steel


def _between(x: float, xs: tuple[float, ...], ys: tuple[float, ...]) -> float:
    for i in range(len(xs) - 1):
        if x <= xs[i + 1]:
            return ys[i] + (x - xs[i]) / (xs[i + 1] - xs[i]) * (ys[i + 1] - ys[i])
    return ys[-1]


def _formula(v, ctx):
    if v["speed"] is not None and v["travel_speed"] is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: speed and travel_speed are both given.",
            hint="Give the speed of the outer ring or the travel speed on the track, not both.",
        )
    hardness = v["track_hardness"]
    if hardness < HARDNESS[0]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a track of {hardness:g} HRC is softer than the table, which starts at 20 HRC.",
            hint="Use a harder track or ask the maker of the roller.",
        )
    load, diameter = v["load"] * 1e3 * v["shock_factor"], v["roller_diameter"]
    coefficient = _between(min(hardness, HARDNESS[-1]), HARDNESS, COEFFICIENT)
    track = v["track_load_rating"] * coefficient
    life = (v["dynamic_load_rating"] * 1e3 / load) ** (10.0 / 3.0)
    out = {
        "design_load": load,
        "roller_utilization": load / v["maximum_load"],
        "allowed_track_load": track,
        "track_utilization": load / track,
        "basic_life": life,
        "life_distance": life * math.pi * diameter,  # 10⁶ turns · mm = km
    }
    wanted = load / v["track_load_rating"]
    if wanted <= COEFFICIENT[-1]:
        out["required_hardness"] = HARDNESS[0] if wanted <= COEFFICIENT[0] else _between(wanted, COEFFICIENT, HARDNESS)
    speed = v["speed"]
    if v["travel_speed"] is not None:
        speed = v["travel_speed"] * 6e4 / (math.pi * diameter)
    if speed is not None:
        out["outer_ring_speed"] = speed
        out["life_hours"] = life * 1e6 / (60.0 * speed)
        if v["limiting_speed"] is not None and speed > v["limiting_speed"]:
            ctx.warn("over_speed", f"The outer ring turns at {speed:.0f} rpm, above the limiting speed of the roller.")
    if v["contact_length"] is not None:
        curvature = 2.0 / diameter
        if v["track_radius"] is not None:
            curvature += 1.0 / v["track_radius"]
        out["contact_pressure"] = math.sqrt(load / v["contact_length"] * REDUCED_MODULUS * curvature / math.pi)
    if load > v["maximum_load"]:
        ctx.warn("roller_overloaded", "The load is above the maximum permissible load of the roller and its stud.")
    if load > track:
        ctx.warn(
            "track_overloaded",
            "The load is above the permissible load of the track. Harden the track or use a larger roller.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Track roller and cam follower check",
        version="1.0.0",
        summary="Checks a cam follower or yoke type track roller with its catalogue values: strength of the roller and its stud, load on "
        "the track for its hardness, basic life in turns, hours and distance, and the pressure on the track.",
        keywords=(
            "cam follower",
            "track roller",
            "roller follower",
            "stud type track roller",
            "yoke type track roller",
            "track load capacity",
            "track hardness",
            "support roller",
            "凸轮从动件轴承",
            "凸轮随动器",
            "滚轮滚针轴承",
            "滚轮轴承选型",
            "支承滚轮",
            "轨道硬度",
        ),
        inputs=(
            positive("load", "Radial load on the roller.", "kN", "P"),
            positive(
                "shock_factor",
                "Factor for shock and uneven load.",
                None,
                "f_w",
                required=False,
                default=1.0,
                default_reason="smooth running",
            ),
            positive("roller_diameter", "Outside diameter of the outer ring.", "mm", "D"),
            positive("dynamic_load_rating", "Basic dynamic load rating from the catalogue.", "kN", "C_r"),
            positive("maximum_load", "Maximum permissible load of the roller from the catalogue.", "N", "P_max"),
            positive(
                "track_load_rating", "Permissible track load from the catalogue, for a track of 40 HRC.", "N", "F_40"
            ),
            Param(
                "track_hardness",
                "Rockwell hardness of the track.",
                unit="1",
                symbol="HRC",
                default=40.0,
                default_reason="hardness that the catalogue value is for",
                hard_min=0.0,
                hard_max=70.0,
            ),
            optional("speed", "Speed of the outer ring.", "rpm", "n"),
            optional("travel_speed", "Speed along the track, instead of speed.", "m/s", "v"),
            optional("limiting_speed", "Limiting speed from the catalogue.", "rpm", "N_max"),
            optional(
                "contact_length",
                "Width of the outer ring that touches the track, without the chamfers, for the pressure.",
                "mm",
                "L_w",
            ),
            optional("track_radius", "Radius of a cam or round track. Left out, the track is flat.", "mm", "R_t"),
        ),
        outputs=(
            Output("design_load", "Load with the shock factor.", "N", "F"),
            Output("roller_utilization", "Load over the maximum permissible load.", "1", "F/P_max"),
            Output("allowed_track_load", "Permissible load for the hardness of this track.", "N", "F_t"),
            Output("track_utilization", "Load over the permissible track load.", "1", "F/F_t"),
            Output(
                "required_hardness",
                "Least Rockwell hardness of the track for this load, 20 HRC or more.",
                "1",
                "HRC_req",
            ),
            Output("basic_life", "Basic rating life in millions of turns of the outer ring.", "1", "L_10"),
            Output("life_distance", "Distance on the track in this life.", "km", "s_10"),
            Output("life_hours", "Basic rating life in hours.", "h", "L_10h"),
            Output("outer_ring_speed", "Speed of the outer ring.", "rpm", "n_o"),
            Output("contact_pressure", "Highest pressure between the outer ring and the track.", "MPa", "p_0"),
        ),
        formulas=(
            "F = f_w·P, F ≤ P_max",
            "F ≤ F_t = f_H·F_40, f_H from the hardness of the track",
            "L_10 = (C_r/F)^(10/3) in 10⁶ turns, s_10 = π·D·L_10",
            "n = v/(π·D), L_10h = 10⁶·L_10/(60·n)",
            "p_0 = √[F·E_r·(2/D + 1/R_t)/(π·L_w)], E_r = E/[2·(1 − ν²)]",
        ),
        assumptions=(
            "The hardness coefficient is read between the lines of the table on a straight line; above 58 HRC it stays at 3.2.",
            "Steel on steel for the pressure: 206 GPa and 0.3. The outer ring is cylindrical and lies fully on the track.",
            "The outer ring turns. The load rating of the catalogue is for this use.",
        ),
        limitations=(
            "A stud without a tight seat or with a rounded hole edge bends more and carries less than the catalogue value.",
            "Tilt between ring and track and outer rings with a round face give a higher pressure at one spot.",
            "Side forces from skew running are not covered.",
            "The bending of the outer ring lowers the life at high load. Makers give a lower load rating for this case.",
        ),
        sources=(NSK, HERTZ),
        related=("mechanical/M-3101", "mechanical/M-1101", "mechanical/M-3111"),
        formula=_formula,
    )
)
