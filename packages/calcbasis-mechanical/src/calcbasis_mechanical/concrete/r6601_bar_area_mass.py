"""mechanical/R-6601 — Area and mass of reinforcing bars."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive
from ._beam import (
    gb50010,
    statics,
)

CALC_ID = "mechanical/R-6601"
DENSITY = 7850.0


def _formula(v, ctx):
    d = v["bar_diameter"]
    one = math.pi * d**2 / 4.0
    mass = one * 1e-6 * DENSITY
    result = {"bar_area": one, "bar_mass": mass, "perimeter": math.pi * d}
    if v["count"] is not None:
        result.update({"area": v["count"] * one, "group_mass": v["count"] * mass})
    if v["spacing"] is not None:
        if v["spacing"] <= d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the spacing must be above the diameter.",
                hint="It is measured from centre to centre.",
            )
        result.update({"area_per_metre": 1000.0 * one / v["spacing"], "mass_per_area": 1000.0 * mass / v["spacing"]})
    if v["needed_area"] is not None:
        result["needed_count"] = float(math.ceil(v["needed_area"] / one * (1.0 - 1e-9)))
    if v["needed_per_metre"] is not None:
        result["needed_spacing"] = 1000.0 * one / v["needed_per_metre"]
    if v["length"] is not None:
        result["total_mass"] = (v["count"] if v["count"] is not None else 1.0) * mass * v["length"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Area and mass of reinforcing bars",
        version="1.0.0",
        summary="Area, perimeter and mass of reinforcing bars by number or by spacing, and the number or spacing of bars that gives a wanted area.",
        keywords=(
            "rebar area",
            "rebar weight",
            "bar spacing",
            "steel area per metre",
            "reinforcement table",
            "钢筋截面面积",
            "钢筋理论重量",
            "每米宽钢筋面积",
            "钢筋面积表",
            "钢筋根数",
        ),
        inputs=(
            positive("bar_diameter", "Nominal diameter of the bar.", "mm", "d"),
            positive("count", "Number of bars.", "1", "n", False),
            positive("spacing", "Spacing of bars in a slab or a wall, from centre to centre.", "mm", "s", False),
            positive("needed_area", "Area that is needed, for the number of bars.", "mm**2", "A_r", False),
            positive(
                "needed_per_metre",
                "Area that is needed for each metre of width, for the spacing.",
                "mm**2/m",
                "a_r",
                False,
            ),
            positive("length", "Length of each bar, for the mass of all bars.", "m", "L", False),
        ),
        outputs=(
            Output("bar_area", "Area of one bar.", "mm**2", "A_1"),
            Output("bar_mass", "Mass of one bar for each metre.", "kg/m", "m_1"),
            Output("perimeter", "Perimeter of one bar.", "mm", "u"),
            Output("area", "Area of all bars. Only with count.", "mm**2", "A_s"),
            Output("group_mass", "Mass of all bars for each metre. Only with count.", "kg/m", "m_n"),
            Output("area_per_metre", "Area for each metre of width. Only with spacing.", "mm**2/m", "a_s"),
            Output("mass_per_area", "Mass for each square metre. Only with spacing.", "kg/m**2", "m_a"),
            Output("needed_count", "Number of bars for the needed area.", "1", "n_r"),
            Output("needed_spacing", "Spacing for the needed area for each metre.", "mm", "s_r"),
            Output("total_mass", "Mass of all bars over their length. One bar if count is left out.", "kg", "m_t"),
        ),
        formulas=(
            "A_1 = π·d²/4, u = π·d",
            "m_1 = 7850 kg/m³·A_1",
            "A_s = n·A_1, m_n = n·m_1",
            "a_s = A_1/s, m_a = m_1/s",
            "n_r = A_r/A_1, rounded up; s_r = A_1/a_r",
            "m_t = n·m_1·L",
        ),
        assumptions=(
            "Steel has a mass of 7850 kg/m³.",
            "The nominal diameter gives the area. Ribs are in it.",
        ),
        limitations=(
            "Real bars may be a little lighter or heavier than this.",
            "Laps, hooks and waste are not in the mass.",
            "Round a needed spacing down to a practical value.",
        ),
        sources=(
            statics,
            gb50010("4.2.10, Appendix A", "Nominal area and mass of bars."),
        ),
        related=(
            "mechanical/R-6603",
            "mechanical/C-9509",
            "mechanical/R-2004",
        ),
        formula=_formula,
    )
)
