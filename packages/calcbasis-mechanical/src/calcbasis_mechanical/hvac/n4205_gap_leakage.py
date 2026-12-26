"""mechanical/N-4205 — air leakage through doors, gaps and walls."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NBS_141, missing, scope_error
from ._smoke import AIR, COEFFICIENT, gap_flow

CALC_ID = "mechanical/N-4205"


def _formula(v, ctx):
    area = 0.0
    for row in v["gaps"]:
        area += row["count"] * row["ratio"] * row["area"]
    pressure, supply = v["pressure"], v["supply_flow"]
    if (pressure is None) == (supply is None):
        raise missing(CALC_ID, "give either the pressure or the supply.", "One of them follows from the other.")
    if pressure is None:
        flow = supply
        pressure = v["air_density"] / 2.0 * (supply / 3600.0 / (v["flow_coefficient"] * area)) ** 2
        if pressure > 1000.0:
            raise scope_error(
                CALC_ID,
                f"the supply would raise the pressure to {pressure:.0f} Pa.",
                "No door or wall of a building stands that: check the gaps and the supply.",
            )
    else:
        flow = 3600.0 * gap_flow(v["flow_coefficient"], area, pressure, v["air_density"])
    return {
        "leakage": flow,
        "leakage_area": area,
        "held_pressure": pressure,
        "air_speed": flow / 3600.0 / area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Air leakage of a pressurised space through doors, gaps and walls (NBS Handbook 141)",
        version="1.0.0",
        summary=(
            "Air that leaks out of a pressurised space through the gaps of closed doors and through walls and "
            "floors, from the list of its gaps and the pressure, or the pressure that a given supply can hold."
        ),
        keywords=(
            "smoke barrier leakage",
            "door gap leakage",
            "leakage area",
            "pressurization air flow",
            "wall leakage ratio",
            "crack flow",
            "门缝漏风量",
            "围护结构漏风",
            "加压漏风量",
            "缝隙面积",
            "漏风面积",
        ),
        inputs=(
            Param(
                "gaps",
                "Gaps that lie side by side. Enter the area of a gap with the ratio 1, or the area of a wall or floor with its leakage ratio.",
                kind="table",
                min_rows=1,
                max_rows=100,
                fields=(
                    Param(
                        "area",
                        "Area of the gap or of the wall.",
                        unit="m**2",
                        symbol="A_j",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "ratio",
                        "1 when the area is that of a gap. For a wall or floor its gap area over its area, for example 0.00011 for an average stair wall.",
                        symbol="r_j",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=1.0,
                    ),
                    Param("count", "Number of these.", symbol="n_j", hard_min=1.0, hard_max=10000.0, whole=True),
                ),
            ),
            Param(
                "pressure",
                "Pressure in the space above that around it; leave out to get it from the supply.",
                unit="Pa",
                symbol="Δp",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "supply_flow",
                "Air supplied to the space, instead of the pressure.",
                unit="m**3/h",
                symbol="L_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            COEFFICIENT,
            AIR,
        ),
        outputs=(
            Output("leakage", "Air that leaks out.", "m**3/h", "L"),
            Output("leakage_area", "Area of all gaps together.", "m**2", "A_e"),
            Output("held_pressure", "Pressure in the space.", "Pa", "Δp_h"),
            Output("air_speed", "Mean speed in the gaps.", "m/s", "v"),
        ),
        formulas=(
            "A_e = Σ n_j·r_j·A_j",
            "L = 3600·C·A_e·√(2·Δp/ρ)",
            "Δp_h = Δp, or (ρ/2)·[L_s/(3600·C·A_e)]²",
            "v = L/(3600·A_e)",
        ),
        assumptions=(
            (
                "All gaps lie between the space and the same surroundings. For gaps one behind the other use "
                "mechanical/N-4206 first."
            ),
            "The flow grows with the square root of the pressure, which holds for all but very narrow cracks.",
        ),
        limitations=(
            "An open door needs a different check: the speed that holds back smoke, see mechanical/N-4113.",
            (
                "The real gaps of walls are hard to know and to control. The handbook advises a fan that can be "
                "adjusted on site."
            ),
            "The handbook is from 1983. The current NFPA 92 has to be bought and was not compared.",
        ),
        sources=(NBS_141,),
        related=(
            "mechanical/N-4206",
            "mechanical/N-4209",
            "mechanical/N-4113",
        ),
        formula=_formula,
    )
)
