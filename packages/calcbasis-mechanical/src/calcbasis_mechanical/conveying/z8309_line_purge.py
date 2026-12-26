"""mechanical/Z-8309 — emptying a pneumatic conveying line: purge time and air."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import PURGE, scope_error

CALC_ID = "mechanical/Z-8309"


def _formula(v, ctx):
    first, last = v["first_pressure"], v["last_pressure"]
    if last > first * (1.0 + 1e-9):
        raise CalcError("invalid_value", f"{CALC_ID}: the pressure rises along the pipe.", hint="Check both pressures.")
    stream = v["first_speed"] * first  # speed times pressure stays the same
    travel = (
        2.0
        * v["length"]
        * (first**2 + first * last + last**2)
        / (3.0 * v["solids_speed_ratio"] * stream * (first + last))
    )
    purge = v["time_factor"] * travel
    air = purge * stream / 1.013 * math.pi * (v["pipe_diameter"] / 1000.0) ** 2 / 4.0
    out = {
        "mean_air_speed": v["length"] / (v["solids_speed_ratio"] * travel),
        "travel_time": travel,
        "held_mass": v["solids_flow"] * travel / 3600.0,
        "purge_time": purge,
        "purge_air": air,
    }
    if v["changes"] is not None:
        lost = v["changes"] * (purge + v["valve_time"])
        if lost >= 3600.0:
            raise scope_error(CALC_ID, "the changes take the whole hour.", "Fewer changes or a shorter pipe.")
        out["lost_time"] = lost / 60.0
        out["mean_flow"] = v["solids_flow"] * (1.0 - lost / 3600.0)
        out["hourly_air"] = v["changes"] * air
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Emptying a pneumatic conveying line: purge time and air",
        version="1.0.0",
        summary="Material that hangs in a conveying pipe when the feed stops, the time and the air to blow it empty before a diverter valve turns, and the running time that is lost with several changes per hour.",
        keywords=(
            "purge",
            "line clearing",
            "diverter valve",
            "air consumption",
            "batch change",
            "清管",
            "吹扫",
            "换向阀",
            "清吹时间",
            "耗气量",
            "换料",
        ),
        inputs=(
            Param(
                "length",
                "Length of the pipe to be emptied.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("pipe_diameter", "Inner diameter.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "first_speed",
                "Air speed at the feeder.",
                unit="m/s",
                symbol="v_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_pressure",
                "Absolute pressure at the feeder while conveying.",
                unit="bar",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "last_pressure",
                "Absolute pressure at the end of the pipe.",
                unit="bar",
                symbol="p_2",
                required=False,
                default=1.013,
                default_reason="ends in the open air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "solids_speed_ratio",
                "Speed of the solids over that of the air.",
                symbol="k_S",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "solids_flow",
                "Mass flow of the solids while conveying.",
                unit="kg/h",
                symbol="M_S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "time_factor",
                "Purge time over the time that a grain needs.",
                symbol="k_t",
                required=False,
                default=2.0,
                default_reason="assumed reserve for slow grains",
                hard_min=1.0,
            ),
            Param(
                "valve_time",
                "Time to turn the valve and refill the line.",
                unit="s",
                symbol="t_v",
                required=False,
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
            ),
            Param("changes", "Changes per hour.", unit="1/h", symbol="n_h", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("mean_air_speed", "Speed that gives the travel time through the pipe.", "m/s", "v_m"),
            Output("travel_time", "Time of a grain through the pipe.", "s", "t_g"),
            Output("held_mass", "Material that hangs in the pipe.", "kg", "m_h"),
            Output("purge_time", "Time to blow the pipe empty.", "s", "t_p"),
            Output("purge_air", "Free air for one purge, at 1.013 bar.", "m**3", "V_p"),
            Output("lost_time", "Running time lost per hour.", "min/h", "t_h"),
            Output("mean_flow", "Flow over the whole hour.", "kg/h", "M_m"),
            Output("hourly_air", "Free air for all purges per hour.", "m**3/h", "V_h"),
        ),
        formulas=(
            "v(x) = v_1·p_1/p(x), p(x)² = p_1² − (p_1² − p_2²)·x/L",
            "t_g = 2·L·(p_1² + p_1·p_2 + p_2²)/(3·k_S·v_1·p_1·(p_1 + p_2))",
            "m_h = M_S·t_g/3600, t_p = k_t·t_g, v_m = L/(k_S·t_g)",
            "V_p = t_p·v_1·p_1/1.013·π·D²/(4·10⁶)",
            "M_m = M_S·(1 − n_h·(t_p + t_v)/3600)",
        ),
        assumptions=(
            "The air flow at the feeder stays the same during the purge, and the pressure falls as in steady flow of a gas.",
            "The solids move at a fixed share of the air speed.",
        ),
        limitations=(
            "When the pipe empties, the pressure falls and the blower gives more air at the end: the true time is a little different.",
            "Material that lies on the bottom of the pipe or sticks in bends needs a higher air speed, not only more time.",
        ),
        sources=(PURGE,),
        related=(
            "mechanical/Z-8001",
            "mechanical/Z-8004",
            "mechanical/Z-8206",
            "mechanical/Z-8303",
        ),
        formula=_formula,
    )
)
