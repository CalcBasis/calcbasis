"""mechanical/X-3303 — layout of the valves on a tray."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import one_of, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-3303"


LAYOUT = own(
    "Area per valve in a staggered pattern",
    "Each valve takes a parallelogram with the pitch as base and the distance between rows as height.",
)


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "row_distance", "valves")
    area, pitch, hole = v["active_area"], v["pitch"] / 1000.0, v["hole_diameter"] / 1000.0
    if name == "row_distance":
        row = v["row_distance"] / 1000.0
        count = math.floor(area / (pitch * row) + 1e-9)
    else:
        count = math.ceil(v["valves"] - 1e-9)
        row = area / (count * pitch)
    if count < 1:
        raise scope_error(CALC_ID, "not even one valve fits.", "Check area and distances.")
    near = math.hypot(pitch / 2.0, row)
    if min(near, pitch) <= hole:
        raise scope_error(CALC_ID, "the holes would touch.", "Choose larger distances or fewer valves.")
    holes = count * math.pi / 4.0 * hole**2
    out = {
        "valve_count": count,
        "row_distance_used": 1000.0 * row,
        "nearest_distance": 1000.0 * near,
        "active_open_share": holes / area,
    }
    if v["column_area"] is not None:
        if v["column_area"] < area:
            raise value_error(CALC_ID, "the active area is larger than the column.", "Check both areas.")
        out["column_open_share"] = holes / v["column_area"]
    if v["vapor_flow"] is not None:
        out["hole_velocity"] = v["vapor_flow"] / 3600.0 / holes
        if v["vapor_density"] is not None:
            out["hole_factor"] = out["hole_velocity"] * math.sqrt(v["vapor_density"])
    if min(near, pitch) < 1.5 * hole:
        ctx.warn("tight", "The valves stand closer than 1.5 hole diameters: they may hinder each other.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Valve tray: pitch, number of valves and open area",
        version="1.0.0",
        summary=(
            "Number of valves that fit on the active area for a pitch in a row and a distance between rows, the "
            "open area, the velocity in the holes, and the distance between rows for a wanted number."
        ),
        keywords=(
            "valve tray layout",
            "valve pitch",
            "number of valves active area",
            "open area valve tray",
            "valve hole velocity factor",
            "浮阀 排列",
            "阀孔 间距",
            "浮阀塔板 开孔率",
            "阀孔动能因子",
            "排间距 浮阀数",
        ),
        inputs=(
            positive("active_area", "Area of the tray on which valves can stand.", "m**2", "A_a"),
            positive("column_area", "Cross section of the column.", "m**2", "A_T", required=False),
            positive(
                "hole_diameter",
                "Diameter of the hole under a valve.",
                "mm",
                "d_0",
                default=39.0,
                default_reason="common size of round valves",
            ),
            positive(
                "pitch",
                "Distance of the valves in a row, from centre to centre.",
                "mm",
                "t",
                default=75.0,
                default_reason="a value to start with",
            ),
            positive(
                "row_distance",
                "Distance between two rows; give this or the number of valves.",
                "mm",
                "t_r",
                required=False,
            ),
            positive(
                "valves", "Number of valves wanted; give this or the distance between rows.", "1", "n_w", required=False
            ),
            positive("vapor_flow", "Vapour flow through the tray.", "m**3/h", "Q_V", required=False),
            positive("vapor_density", "Density of the vapour.", "kg/m**3", "ρ_V", required=False),
        ),
        outputs=(
            Output("valve_count", "Number of valves.", "1", "n"),
            Output("row_distance_used", "Distance between two rows.", "mm", "t_u"),
            Output("nearest_distance", "Distance to the nearest valve of the next row, staggered.", "mm", "t_n"),
            Output("active_open_share", "Hole area over active area.", "1", "r_a"),
            Output("column_open_share", "Hole area over the cross section of the column.", "1", "r_T"),
            Output("hole_velocity", "Vapour velocity in the holes, all valves open.", "m/s", "u_0"),
            Output(
                "hole_factor", "Velocity in the holes times the square root of the vapour density.", "Pa**0.5", "F_0"
            ),
        ),
        formulas=(
            "n = A_a/(t·t_r), rounded down",
            "t_u = t_r, or A_a/(n_w·t)",
            "t_n = √(t²/4 + t_u²)",
            "r_a = n·π·d_0²/(4·A_a), r_T = n·π·d_0²/(4·A_T)",
            "u_0 = 4·Q_V/(n·π·d_0²)",
            "F_0 = u_0·√ρ_V",
        ),
        assumptions=(
            "Rows with an equal pitch, each shifted by half a pitch against the next.",
            "The edge of the active area is not counted out: the real tray holds a few valves less.",
        ),
        limitations=(
            "The legs and rims of the valves need room: ask the maker for the least distance.",
            "The factor at which all valves are open belongs to the valve; mechanical/S-4008 works with it.",
        ),
        sources=(LAYOUT,),
        related=(
            "mechanical/S-4008",
            "mechanical/X-3301",
            "mechanical/X-3302",
        ),
        formula=_formula,
    )
)
