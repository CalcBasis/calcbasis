"""mechanical/F-2205 — starting torque of a hydraulic motor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import MECHANICS, displacement, efficiency
from ._oil import positive

CALC_ID = "mechanical/F-2205"


def _formula(v, ctx):
    specific = v["displacement"] / (20.0 * math.pi)
    ideal = specific * v["pressure_difference"]
    start = v["starting_efficiency"] * ideal
    out = {"specific_torque": specific, "ideal_torque": ideal, "starting_torque": start}
    run = v["running_efficiency"]
    if run is not None:
        out["running_torque"] = run * ideal
        if run < v["starting_efficiency"]:
            ctx.warn("efficiencies_swapped", "A motor gives more torque when it runs; check the two efficiencies.")
    load = v["load_torque"]
    if load is not None:
        steady = load / (v["gear_ratio"] * v["gear_efficiency"])
        need = steady * v["breakaway_factor"]
        out["motor_load_torque"] = need
        out["starting_reserve"] = start / need
        out["starting_pressure"] = need / (specific * v["starting_efficiency"])
        out["needed_displacement"] = v["displacement"] * need / start
        if run is not None:
            out["running_pressure"] = steady / (specific * run)
        if need > start * (1.0 + 1e-9):
            ctx.warn("does_not_start", "The motor does not get this load moving at the pressure difference given.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic motor starting torque, specific torque and pressure to start a load",
        version="1.0.0",
        summary=(
            "Torque a hydraulic motor gives from standstill, which is lower than when it runs, its torque for "
            "each bar, and the pressure difference and displacement needed to get a load moving through a gear, "
            "with extra torque to break it away."
        ),
        keywords=(
            "hydraulic motor starting torque",
            "breakaway torque hydraulic motor",
            "starting efficiency of a motor",
            "specific torque Nm per bar",
            "low speed high torque motor start",
            "液压马达 起动扭矩",
            "马达启动效率",
            "比扭矩",
            "马达带载起动",
            "低速大扭矩马达 起动",
        ),
        inputs=(
            displacement("motor"),
            positive(
                "pressure_difference",
                "Pressure difference between the ports of the motor.",
                "bar",
                "Δp",
                soft_max=700.0,
                range_reason="common hydraulic systems work below about 700 bar",
            ),
            efficiency(
                "starting_efficiency", "Torque at standstill over the ideal torque, from the data sheet.", "η_0"
            ),
            efficiency(
                "running_efficiency",
                "Mechanical efficiency when the motor runs, from the data sheet.",
                "η_m",
                required=False,
            ),
            positive(
                "load_torque", "Torque the load needs while it runs, at the slow shaft.", "N*m", "T_L", required=False
            ),
            positive(
                "breakaway_factor",
                "Torque to get the load moving over the torque to keep it moving.",
                "1",
                "k_0",
                required=False,
                default=1.0,
                default_reason="load torque holds from standstill",
            ),
            positive(
                "gear_ratio",
                "Speed of the motor over the speed of the load.",
                "1",
                "i",
                required=False,
                default=1.0,
                default_reason="direct drive",
            ),
            efficiency(
                "gear_efficiency",
                "Efficiency of the gear.",
                "η_G",
                required=False,
                default=1.0,
                default_reason="direct drive",
            ),
        ),
        outputs=(
            Output("specific_torque", "Ideal torque for each bar.", "N*m/bar", "T_1"),
            Output("ideal_torque", "Torque without losses.", "N*m", "T_i"),
            Output("starting_torque", "Torque from standstill.", "N*m", "T_0"),
            Output("running_torque", "Torque when the motor runs.", "N*m", "T_r"),
            Output("motor_load_torque", "Torque the motor must give to start the load.", "N*m", "T_M"),
            Output("starting_reserve", "Starting torque over the torque needed.", "1", "S_0"),
            Output("starting_pressure", "Pressure difference that starts the load.", "bar", "Δp_0"),
            Output("running_pressure", "Pressure difference once the load runs.", "bar", "Δp_r"),
            Output(
                "needed_displacement",
                "Displacement that just starts the load at the pressure difference given.",
                "cm**3/rev",
                "V_n",
            ),
        ),
        formulas=(
            "T_1 = V_g/(2π)",
            "T_i = T_1·Δp, T_0 = η_0·T_i, T_r = η_m·T_i",
            "T_M = k_0·T_L/(i·η_G)",
            "S_0 = T_0/T_M",
            "Δp_0 = T_M/(η_0·T_1), Δp_r = T_L/(i·η_G·η_m·T_1)",
            "V_n = V_g·T_M/T_0",
        ),
        assumptions=(("The starting efficiency is that of the worst position of the shaft."),),
        limitations=(
            (
                "The starting efficiency depends on the type of motor, the pressure and the time at rest: only "
                "the data sheet or a test gives it."
            ),
            ("Acceleration needs more torque, see mechanical/F-8002."),
            ("At a very low speed the motor may turn unevenly; the lowest steady speed is also in the data sheet."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/F-2202",
            "mechanical/F-2203",
            "mechanical/F-8002",
            "mechanical/F-2211",
        ),
        formula=_formula,
    )
)
