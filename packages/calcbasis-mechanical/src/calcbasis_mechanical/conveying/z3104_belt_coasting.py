"""mechanical/Z-3104 — coasting time of a belt conveyor and the material it discharges."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MOTION, belt_code, scope_error

CALC_ID = "mechanical/Z-3104"


def _formula(v, ctx):
    force, mass, speed = v["retarding_force"], v["moving_mass"], v["speed"]
    if force <= 0.0:
        raise scope_error(CALC_ID, "this belt does not stop by itself.", "Size a brake with mechanical/Z-3106.")
    rate = 1000.0 * force / mass
    time = speed / rate
    distance = speed * time / 2.0
    out = {
        "coasting_time": time,
        "deceleration": rate,
        "coasting_distance": distance,
        "discharged_mass": v["line_load"] * distance,
    }
    if v["bulk_density"] is not None:
        out["discharged_volume"] = out["discharged_mass"] / v["bulk_density"]
    if v["free_mass"] is not None and v["line_load"] > 0.0:
        longest = 2.0 * v["free_mass"] / (v["line_load"] * speed)
        out["longest_time"] = longest
        out["braking_force_needed"] = max(0.0, mass * speed / longest / 1000.0 - force)
        if time > longest:
            ctx.warn("overfills", "The belt runs out longer than the chute can take: fit a brake or a larger chute.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Coasting time of a belt conveyor and the material it discharges",
        version="1.0.0",
        summary="Time and distance until a belt conveyor stops without a brake, the material that runs off its head, and the longest run-out that a chute or hopper can take.",
        keywords=(
            "coasting time",
            "run-out of a conveyor",
            "stopping without brake",
            "chute overfill at stop",
            "discharge during stopping",
            "自由停机时间",
            "滑行距离",
            "停机滑料量",
            "溜槽堵料",
            "惯性停机",
        ),
        inputs=(
            Param(
                "moving_mass",
                "All moving masses reduced to the belt, from mechanical/Z-3101.",
                unit="kg",
                symbol="m_eq",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed of the belt.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "retarding_force",
                "Force that slows the belt: the drive force for steady running with the load at the moment of the stop.",
                unit="kN",
                symbol="T_E",
            ),
            Param("line_load", "Material per metre at the head.", unit="kg/m", symbol="m_G", hard_min=0.0),
            Param(
                "bulk_density",
                "Bulk density, for the volume.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "free_mass",
                "Material that the chute, hopper or stopped next conveyor can still take.",
                unit="kg",
                symbol="M_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("coasting_time", "Time to standstill.", "s", "t_d"),
            Output("deceleration", "Deceleration.", "m/s**2", "b"),
            Output("coasting_distance", "Belt travel to standstill.", "m", "s_d"),
            Output("discharged_mass", "Material that runs off the head.", "kg", "M_d"),
            Output("discharged_volume", "The same as volume.", "m**3", "V_d"),
            Output("longest_time", "Longest run-out for the free room.", "s", "t_max"),
            Output("braking_force_needed", "Extra braking force to stop within this time.", "kN", "F_ad"),
        ),
        formulas=(
            "b = T_E/m_eq, t_d = V/b, s_d = V·t_d/2",
            "M_d = m_G·s_d, V_d = M_d/ρ",
            "t_max = 2·M_f/(m_G·V), F_ad = m_eq·V/t_max − T_E",
        ),
        assumptions=(
            "The retarding force stays constant until the belt stops, and the belt is loaded up to its head.",
            "Losses of the drive, which stop the belt a little sooner, are left out.",
        ),
        limitations=(
            "An uphill belt gets lighter while it runs out, so it runs somewhat longer than shown.",
            "If the lift is larger than the friction the belt runs back after the stop: see mechanical/Z-3107.",
        ),
        sources=(
            belt_code(
                "Clauses 8.11.1 and 8.11.4, equations 48 and 55 to 57",
                "Read for the time, the material discharged and the extra braking force.",
            ),
            MOTION,
        ),
        related=(
            "mechanical/Z-3101",
            "mechanical/Z-3106",
            "mechanical/Z-3107",
            "mechanical/Z-2101",
        ),
        formula=_formula,
    )
)
