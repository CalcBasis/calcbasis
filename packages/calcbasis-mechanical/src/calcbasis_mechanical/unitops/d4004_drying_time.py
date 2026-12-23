"""mechanical/D-4004 — drying time in the constant and falling rate periods."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import COMPANION_DRYING, INFLIBNET, positive

CALC_ID = "mechanical/D-4004"


def _formula(v, ctx):
    start, end = v["initial_moisture"], v["final_moisture"]
    critical, rest = v["critical_moisture"], v["equilibrium_moisture"]
    if not rest < end < start:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the final moisture must lie between the equilibrium moisture and the initial one.",
            hint="Drier than in equilibrium with the air is not possible; use drier or hotter air.",
        )
    if critical <= rest:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the critical moisture must lie above the equilibrium moisture.",
            hint="The critical moisture is where the rate begins to fall.",
        )
    load, rate = v["dry_solid"] / v["area"], v["constant_rate"]
    constant = load * (start - max(end, critical)) / rate if start > critical else 0.0
    falling = 0.0
    if end < critical:
        falling = load * (critical - rest) / rate * math.log((min(start, critical) - rest) / (end - rest))
    total = constant + falling
    if start <= critical:
        ctx.warn(
            "no_constant_period", "The material starts below its critical moisture: the rate falls from the start."
        )
    return {
        "total_time": total,
        "constant_time": constant,
        "falling_time": falling,
        "final_rate": rate * min(1.0, (end - rest) / (critical - rest)),
        "solid_load": load,
        "water_removed": v["dry_solid"] * (start - end),
        "mean_rate": load * (start - end) / total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Drying time: constant and falling rate",
        version="1.0.0",
        summary=(
            "Time to dry a material in constant air: first at a constant rate down to the critical moisture, then "
            "at a rate that falls in a straight line to zero at the equilibrium moisture."
        ),
        keywords=(
            "drying time",
            "falling rate period",
            "critical moisture content",
            "equilibrium moisture",
            "batch drying time",
            "tray dryer time",
            "drying curve",
            "干燥时间",
            "降速段",
            "恒速段",
            "临界含水率",
            "平衡含水率",
            "干燥曲线",
        ),
        inputs=(
            positive("dry_solid", "Mass of the dry solid.", "kg", "m_s"),
            positive("area", "Surface that dries.", "m**2", "A"),
            positive(
                "constant_rate",
                "Drying rate of the constant rate period, measured or from mechanical/D-4001.",
                "kg/(m**2*h)",
                "R_c",
            ),
            Param(
                "initial_moisture", "Moisture at the start, water per dry solid.", unit="1", symbol="X_1", hard_min=0.0
            ),
            Param("final_moisture", "Moisture at the end, water per dry solid.", unit="1", symbol="X_2", hard_min=0.0),
            Param(
                "critical_moisture",
                "Moisture at which the rate begins to fall, water per dry solid.",
                unit="1",
                symbol="X_c",
                hard_min=0.0,
            ),
            Param(
                "equilibrium_moisture",
                "Moisture the material keeps in this air, water per dry solid.",
                unit="1",
                symbol="X_e",
                required=False,
                default=0.0,
                default_reason="a material that holds no water in dry air",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("total_time", "Drying time.", "h", "t"),
            Output("constant_time", "Time at the constant rate.", "h", "t_c"),
            Output("falling_time", "Time at the falling rate.", "h", "t_f"),
            Output("final_rate", "Drying rate at the end.", "kg/(m**2*h)", "R_2"),
            Output("mean_rate", "Mean drying rate.", "kg/(m**2*h)", "R_m"),
            Output("solid_load", "Dry solid per area.", "kg/m**2", "q_s"),
            Output("water_removed", "Water removed.", "kg", "m_v"),
        ),
        formulas=(
            "q_s = m_s/A",
            "t_c = q_s·(X_1 − X_c)/R_c, with X_2 for X_c if X_2 > X_c",
            "t_f = q_s·(X_c − X_e)/R_c·ln[(X_c − X_e)/(X_2 − X_e)], with X_1 in the first bracket of the logarithm if X_1 < X_c",
            "t = t_c + t_f",
            "R_2 = R_c·(X_2 − X_e)/(X_c − X_e), at most R_c",
            "R_m = q_s·(X_1 − X_2)/t, m_v = m_s·(X_1 − X_2)",
        ),
        assumptions=(
            ("Air of constant temperature, humidity and velocity over the whole surface."),
            (
                "The rate falls in a straight line with the moisture. Many porous solids come close; a second "
                "falling period is slower."
            ),
        ),
        limitations=(
            (
                "The critical moisture depends on the material, the layer and the drying rate: measure it at the "
                "layer thickness you will use."
            ),
            ("Where diffusion inside the material sets the pace use mechanical/D-4006."),
        ),
        sources=(
            INFLIBNET,
            COMPANION_DRYING,
        ),
        related=(
            "mechanical/D-4001",
            "mechanical/D-4006",
            "mechanical/D-1101",
        ),
        formula=_formula,
    )
)
