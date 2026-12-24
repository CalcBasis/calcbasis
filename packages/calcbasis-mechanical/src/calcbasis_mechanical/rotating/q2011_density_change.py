"""mechanical/Q-2011 — pump with a liquid of another density."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SIMILARITY, G

CALC_ID = "mechanical/Q-2011"


def _formula(v, ctx):
    old, new = v["design_density"], v["density"]
    column = G * v["head"] / 1000.0
    work = column * v["flow"] / 3600.0 / v["efficiency"]
    out = {
        "pressure_rise": new * column,
        "design_pressure_rise": old * column,
        "discharge_pressure": v["suction_pressure"] + new * column,
        "shaft_power": new * work,
        "design_shaft_power": old * work,
        "mass_flow": new * v["flow"],
        "head_for_design_pressure": v["head"] * old / new,
        "speed_ratio_for_design_pressure": math.sqrt(old / new),
    }
    if v["motor_rating"] is not None:
        out["motor_load"] = new * work / v["motor_rating"]
        out["largest_density"] = v["motor_rating"] / work
        if out["motor_load"] > 1.0 + 1e-9:
            ctx.warn("motor_overloaded", f"The motor would run at {100.0 * out['motor_load']:.4g} % of its rating.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pump with a liquid of another density",
        version="1.0.0",
        summary="Discharge pressure, pressure rise, shaft power and motor load when a centrifugal pump that was chosen for one liquid pumps another of a different density, and the head and speed that would give the old pressure.",
        keywords=(
            "pump density change",
            "specific gravity effect on pump",
            "pump head same pressure different",
            "motor power heavy liquid",
            "密度换算",
            "比重",
            "泵压力",
            "不同介质",
            "泵功率",
        ),
        inputs=(
            Param("flow", "Flow at the duty point.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "head",
                "Head at that flow; it is the same for both liquids.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency at that flow.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "design_density",
                "Density that the pump was chosen for.",
                unit="kg/m**3",
                symbol="ρ_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the liquid pumped now.",
                unit="kg/m**3",
                symbol="ρ_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_pressure",
                "Gauge pressure at the inlet of the pump.",
                unit="kPa",
                symbol="p_s",
                required=False,
                default=0.0,
                default_reason="atmospheric pressure",
            ),
            Param(
                "motor_rating",
                "Rated output of the motor.",
                unit="kW",
                symbol="P_N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pressure_rise", "Pressure rise with the liquid pumped now.", "kPa", "Δp_2"),
            Output("design_pressure_rise", "Pressure rise with the design liquid.", "kPa", "Δp_1"),
            Output("discharge_pressure", "Gauge pressure at the outlet now.", "kPa", "p_d"),
            Output("shaft_power", "Shaft power now.", "kW", "P_2"),
            Output("design_shaft_power", "Shaft power with the design liquid.", "kW", "P_1"),
            Output("mass_flow", "Mass flow now.", "kg/hour", "m"),
            Output(
                "head_for_design_pressure", "Head that would give the old pressure rise with the new liquid.", "m", "H'"
            ),
            Output(
                "speed_ratio_for_design_pressure",
                "Speed over the present one for the old pressure rise, at a flow that changes with the speed.",
                "1",
                "r_N",
            ),
            Output("motor_load", "Shaft power now over the rating of the motor.", "1", "r_m"),
            Output("largest_density", "Largest density for the motor at this flow.", "kg/m**3", "ρ_max"),
        ),
        formulas=(
            "Δp = ρ·g·H, P = ρ·g·Q·H/η",
            "p_d = p_s + Δp_2, m = ρ_2·Q",
            "H' = H·ρ_1/ρ_2, r_N = √(ρ_1/ρ_2)",
            "ρ_max = ρ_2·P_N/P_2",
        ),
        assumptions=(
            "A centrifugal pump gives the same head, in metres of the liquid pumped, whatever the density.",
            "The viscosity stays low, so head and efficiency do not change.",
        ),
        limitations=(
            "For thick liquids the head and the efficiency drop as well.",
            "A positive displacement pump gives the pressure of the system instead of a head.",
        ),
        sources=(SIMILARITY,),
        related=(
            "mechanical/P-338",
            "mechanical/Q-2010",
            "mechanical/P-339",
        ),
        formula=_formula,
    )
)
