"""mechanical/Q-8004 — indicated power and mechanical efficiency of a piston compressor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import INDICATED, scope_error

CALC_ID = "mechanical/Q-8004"


def _formula(v, ctx):
    turns = v["speed"] / 60.0
    volumes = [r["area"] * 1e-4 * r["stroke"] / 1000.0 for r in v["cylinder_ends"]]
    powers = [turns * r["mean_effective_pressure"] * x for r, x in zip(v["cylinder_ends"], volumes, strict=True)]
    indicated, shaft, ideal = sum(powers), v["shaft_power"], v["ideal_power"]
    if indicated > shaft:
        raise scope_error(
            CALC_ID,
            "the gas gets more power than the shaft gives.",
            "Check the units, the areas and the scale of the indicator diagram.",
        )
    out = {
        "indicated_power": indicated,
        "friction_power": shaft - indicated,
        "mechanical_efficiency": indicated / shaft,
        "friction_pressure": (shaft - indicated) / (turns * sum(volumes)),
        "largest_share": max(powers) / indicated,
    }
    if ideal is not None:
        out["indicated_efficiency"] = ideal / indicated
        out["overall_efficiency"] = ideal / shaft
        if ideal > indicated:
            ctx.warn(
                "ideal_too_large",
                "The ideal power is above the indicated power: check the flow or the kind of ideal work.",
            )
    if indicated < 0.7 * shaft:
        ctx.warn(
            "much_friction", "More than 30 % is lost to friction: check the measurement, the rings and the packing."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Indicated power and mechanical efficiency of a piston compressor",
        version="1.0.0",
        summary="Indicated power of a piston compressor from the mean effective pressure of each cylinder end, compared with the measured shaft power and the ideal power to give friction, mechanical and overall efficiency.",
        keywords=(
            "indicated power",
            "mean effective pressure",
            "mechanical efficiency compressor",
            "indicator diagram power",
            "friction power",
            "指示功率",
            "轴功率",
            "机械效率",
            "平均有效压力",
            "示功图",
        ),
        inputs=(
            Param(
                "cylinder_ends",
                "One row for each working end of a cylinder.",
                kind="table",
                fields=(
                    Param(
                        "area",
                        "Piston area of this end, on the rod side without the rod.",
                        unit="cm**2",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "mean_effective_pressure",
                        "Mean effective pressure: area of the indicator diagram over its length.",
                        unit="kPa",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("stroke", "Stroke.", unit="mm", hard_min=0.0, hard_min_exclusive=True),
                ),
                min_rows=1,
                max_rows=40,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shaft_power",
                "Measured or expected power at the shaft.",
                unit="kW",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ideal_power",
                "Ideal power for the same flow, isentropic or isothermal.",
                unit="kW",
                symbol="P_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("indicated_power", "Power that the pistons give to the gas.", "kW", "P_i"),
            Output("friction_power", "Shaft power less indicated power.", "kW", "P_f"),
            Output("mechanical_efficiency", "Indicated power over shaft power.", "1", "η_m"),
            Output("indicated_efficiency", "Ideal power over indicated power.", "1", "η_i"),
            Output("overall_efficiency", "Ideal power over shaft power.", "1", "η"),
            Output("friction_pressure", "Friction as a mean pressure on all piston areas.", "kPa", "p_f"),
            Output("largest_share", "Share of the end with the most power.", "1", "s_x"),
        ),
        formulas=(
            "P_i = N·Σ p_mi·A_j·s_j",
            "P_f = P − P_i, η_m = P_i/P",
            "η_i = P_t/P_i, η = P_t/P = η_i·η_m",
            "p_f = P_f/(N·Σ A_j·s_j)",
        ),
        assumptions=("The mean effective pressure is taken at the same speed and pressures as the shaft power.",),
        limitations=(
            "Losses of a belt or gear between motor and shaft are not split off.",
            "The mean effective pressure itself is an input; it comes from an indicator or a simulation.",
        ),
        sources=(INDICATED,),
        related=(
            "mechanical/Q-8002",
            "mechanical/Q-8006",
            "mechanical/Q-7001",
        ),
        formula=_formula,
    )
)
