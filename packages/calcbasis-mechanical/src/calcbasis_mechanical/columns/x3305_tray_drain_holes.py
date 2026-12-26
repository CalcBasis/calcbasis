"""mechanical/X-3305 — drain holes of a tray."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import one_of, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-3305"


DRAIN = own(
    "Outflow under a falling level",
    "Speed after Torricelli with a discharge coefficient, integrated over the falling level.",
)
G = 9.80665


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "holes", "wanted_time")
    first, last = v["level"] / 1000.0, v["last_level"] / 1000.0
    if last >= first:
        raise value_error(CALC_ID, "the last depth must be below the first.", "Check both depths.")
    single = math.pi / 4.0 * (v["hole_diameter"] / 1000.0) ** 2
    speed = v["discharge_coefficient"] * math.sqrt(2.0 * G)
    whole = 2.0 * v["area"] * (math.sqrt(first) - math.sqrt(last)) / (speed * single)
    if name == "holes":
        count = v["holes"]
        if abs(count - round(count)) > 1e-9:
            raise value_error(CALC_ID, "the number of holes must be whole.", "Round it.")
    else:
        count = math.ceil(whole / (60.0 * v["wanted_time"]) - 1e-9)
    holes = count * single
    if holes > 0.1 * v["area"]:
        raise scope_error(CALC_ID, "the drain holes take more than 10 % of the tray.", "Allow more time.")
    leak = 3600.0 * speed * holes * math.sqrt(first)
    out = {
        "hole_count": count,
        "drain_time": whole / count / 60.0,
        "hole_area": holes * 1e4,
        "hole_share": holes / v["area"],
        "volume": v["area"] * (first - last) * 1000.0,
        "leak": leak,
    }
    if v["liquid_flow"] is not None:
        out["leak_share"] = leak / v["liquid_flow"]
        if out["leak_share"] > 0.05:
            ctx.warn("leak", "More than 5 % of the liquid can leak through the drain holes and bypasses the tray.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tray drain holes: time to empty a tray and leak in operation",
        version="1.0.0",
        summary=(
            "Time in which the liquid on a tray runs out through its drain holes after a shutdown, the number of "
            "holes for a wanted time, and how much leaks through them in operation."
        ),
        keywords=(
            "tray weep holes drainage time",
            "drain holes tray",
            "tray draining after shutdown",
            "leak through drain holes",
            "塔盘 泪孔",
            "泄液孔 数量",
            "塔板 排液时间",
            "停车 塔板 积液",
        ),
        inputs=(
            positive("area", "Area on which the liquid stands.", "m**2", "A"),
            positive("level", "Depth of the liquid at the start.", "mm", "h_0"),
            positive(
                "last_level",
                "Depth at which the tray counts as empty.",
                "mm",
                "h_1",
                default=2.0,
                default_reason="a film that stays, estimated",
            ),
            positive("hole_diameter", "Diameter of a drain hole.", "mm", "d_h"),
            positive("holes", "Number of drain holes; give this or the wanted time.", "1", "n", required=False),
            positive("wanted_time", "Time wanted; give this or the number of holes.", "min", "t_w", required=False),
            positive(
                "discharge_coefficient",
                "Discharge coefficient.",
                "1",
                "C_d",
                default=0.62,
                default_reason="sharp-edged holes",
                hard_max=1.0,
            ),
            positive("liquid_flow", "Liquid flow over the tray in operation.", "m**3/h", "Q_L", required=False),
        ),
        outputs=(
            Output("hole_count", "Number of holes.", "1", "n_h"),
            Output("drain_time", "Time to empty the tray.", "min", "t_D"),
            Output("hole_area", "Area of all holes.", "cm**2", "A_h"),
            Output("hole_share", "Area of the holes over that of the tray.", "1", "r_A"),
            Output("volume", "Liquid that runs out.", "L", "V_L"),
            Output("leak", "Leak at the full depth.", "m**3/h", "Q_l"),
            Output("leak_share", "Leak over the liquid flow.", "1", "r_Q"),
        ),
        formulas=(
            "A_h = n_h·π·d_h²/4, r_A = A_h/A",
            "t_D = 2·A·(√h_0 − √h_1)/(C_d·A_h·√(2·g))",
            "n_h = n, or the next whole number for t_w",
            "V_L = A·(h_0 − h_1)",
            "Q_l = C_d·A_h·√(2·g·h_0)",
            "r_Q = Q_l/Q_L",
        ),
        assumptions=(
            "The same pressure above and below the tray, no liquid from above, holes at the lowest point.",
            "Discharge coefficient constant down to the last level.",
        ),
        limitations=(
            "Trays that drain into each other take longer: the lowest one gets the liquid of all.",
            (
                "In operation the pressure loss of the vapour holds part of the leak back, so the leak given is the "
                "largest."
            ),
            "Small holes get blocked by dirt.",
            "Viscous liquids run slower.",
        ),
        sources=(DRAIN,),
        related=(
            "mechanical/S-4005",
            "mechanical/X-3304",
            "mechanical/X-3303",
        ),
        formula=_formula,
    )
)
