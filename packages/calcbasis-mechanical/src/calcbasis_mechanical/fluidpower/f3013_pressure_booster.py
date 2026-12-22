"""mechanical/F-3013 — pressure booster (intensifier) with two pistons on one rod."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, register

from ._common import MECHANICS, efficiency, pressure
from ._companion import ESPOSITO_POWER
from ._oil import positive

CALC_ID = "mechanical/F-3013"


def _formula(v, ctx):
    ratio = (v["drive_diameter"] / v["plunger_diameter"]) ** 2
    high = v["drive_pressure"] * ratio * v["efficiency"]
    out = {"area_ratio": ratio, "output_pressure": high}
    if v["drive_flow"] is not None:
        out["output_flow"] = v["drive_flow"] / ratio
    if v["stroke"] is not None:
        out["output_volume"] = math.pi * v["plunger_diameter"] ** 2 / 4.0 * v["stroke"] / 1000.0
        out["drive_volume"] = out["output_volume"] * ratio
    if v["load_piston_diameter"] is not None:
        out["load_force"] = high * math.pi * v["load_piston_diameter"] ** 2 / 4.0 / 1e4
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure booster (intensifier): output pressure, flow and volume",
        version="1.0.0",
        summary=(
            "Output pressure of a booster in which a large piston drives a small plunger, for hydraulic or air-to-oil "
            "boosters, with the smaller flow and volume that come out and the force of the cylinder behind it."
        ),
        keywords=(
            "pressure booster",
            "intensifier",
            "pressure intensifier",
            "air over oil",
            "air-hydraulic booster",
            "boost ratio",
            "增压缸",
            "增压器",
            "增压比",
            "气液增压",
            "高压输出",
        ),
        inputs=(
            pressure("drive_pressure", "Pressure on the large piston, oil or air.", "p_1"),
            positive("drive_diameter", "Diameter of the large piston.", "mm", "D_1"),
            positive("plunger_diameter", "Diameter of the small plunger.", "mm", "D_2"),
            efficiency(
                "efficiency",
                "Efficiency of the seals.",
                "η",
                required=False,
                default=1.0,
                default_reason="friction left out",
            ),
            positive("drive_flow", "Flow to the large piston, at the drive pressure.", "L/min", "Q_1", required=False),
            positive("stroke", "Stroke of the booster.", "mm", "s", required=False),
            positive(
                "load_piston_diameter",
                "Piston diameter of the cylinder on the high-pressure side.",
                "mm",
                "D_3",
                required=False,
            ),
        ),
        checks=(
            Check(
                "plunger_smaller_than_piston",
                "hard",
                "The plunger must be smaller than the driving piston.",
                lambda v: v["plunger_diameter"] < v["drive_diameter"],
                hint="Check that the two diameters were not swapped.",
            ),
        ),
        outputs=(
            Output("output_pressure", "Pressure on the high-pressure side.", "bar", "p_2"),
            Output("area_ratio", "Ratio of the two piston areas.", "1", "i"),
            Output("output_flow", "Flow on the high-pressure side.", "L/min", "Q_2"),
            Output("output_volume", "Volume pushed out in one stroke.", "cm**3", "V_2"),
            Output("drive_volume", "Volume taken in by the large piston in one stroke.", "cm**3", "V_1"),
            Output("load_force", "Force of the cylinder behind the booster.", "kN", "F"),
        ),
        formulas=(
            "i = (D_1/D_2)²",
            "p_2 = p_1·i·η",
            "Q_2 = Q_1/i",
            "V_2 = π·D_2²/4·s, V_1 = i·V_2",
            "F = p_2·π·D_3²/4",
        ),
        assumptions=("The side of the large piston that faces the plunger is open to the tank or to the air.",),
        limitations=(
            "Part of the output volume is used up by the compression of the oil, see mechanical/F-1203; at high "
            "pressure this can be a large share of the stroke.",
            "All parts behind the booster must be rated for the output pressure.",
        ),
        sources=(ESPOSITO_POWER, MECHANICS),
        related=("mechanical/F-4110", "mechanical/F-1203", "mechanical/F-3002", "mechanical/F-9101"),
        formula=_formula,
    )
)
