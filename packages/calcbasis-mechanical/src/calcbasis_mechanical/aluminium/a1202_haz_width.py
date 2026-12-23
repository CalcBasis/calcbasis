"""mechanical/A-1202 — width of the heat-affected zone (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb50429 import EPS, GB_NOTE, gb50429, outside, positive

CALC_ID = "mechanical/A-1202"


def _formula(v, ctx):
    one, two, heat = v["first_thickness"], v["second_thickness"], v["interpass_temperature"]
    if max(one, two) > 2.0 * min(one, two) * (1.0 + EPS):
        raise outside(
            CALC_ID, "one part is more than twice as thick as the other.", "Take the width from a hardness test."
        )
    mean = (one + two) / 2.0
    if mean > 16.0 * (1.0 + EPS):
        raise outside(CALC_ID, "the mean thickness is above 16 mm.", "Take the width from a hardness test.")
    factor = 1.0 + max(0.0, heat - 60.0) / 120.0
    width = (30.0 if mean <= 8.0 * (1.0 + EPS) else 40.0) * factor
    out = {"haz_width": width, "mean_thickness": mean, "temperature_factor": factor, "end_limit": 3.0 * width}
    if v["end_distance"] is not None:
        reaches = v["end_distance"] < 3.0 * width
        out["zone_reaches_end"] = 1.0 if reaches else 0.0
        if reaches:
            ctx.warn(
                "zone_reaches_end", "The plate ends within 3·b_haz of the weld: the zone runs to the end of the plate."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Width of the heat-affected zone in aluminium (GB 50429)",
        version="1.0.0",
        summary=(
            "How far the softened zone reaches from a MIG or TIG weld in aluminium by GB 50429-2007, for the "
            "thickness of the parts, the temperature between the runs and the distance to the end of the plate."
        ),
        keywords=(
            "heat affected zone width aluminium",
            "HAZ extent aluminum weld",
            "interpass temperature aluminium HAZ",
            "铝合金焊接热影响区 宽度",
            "热影响区范围 b_haz",
        ),
        inputs=(
            positive("first_thickness", "Thickness of one part.", "mm", "t_1"),
            positive("second_thickness", "Thickness of the other part.", "mm", "t_2"),
            Param(
                "interpass_temperature",
                "Temperature of the parts between the weld runs.",
                unit="degC",
                symbol="T_1",
                hard_max=120.0,
            ),
            positive(
                "end_distance", "Distance from the edge of the weld to the end of the plate.", "mm", "e", required=False
            ),
        ),
        outputs=(
            Output("haz_width", "Width of the zone on each side.", "mm", "b_haz"),
            Output("zone_reaches_end", "1 if the zone runs to the end of the plate, otherwise 0.", "1", "i_e"),
            Output("mean_thickness", "Mean thickness.", "mm", "t_m", intermediate=True),
            Output("temperature_factor", "Factor for the temperature between the runs.", "1", "α_T", intermediate=True),
            Output("end_limit", "Distance below which the zone runs to the end.", "mm", "e_lim", intermediate=True),
        ),
        formulas=(
            "t_m = (t_1 + t_2)/2",
            "b_haz = 30 mm·α_T for t_m ≤ 8 mm, 40 mm·α_T for 8 mm < t_m ≤ 16 mm",
            "α_T = 1 for T_1 ≤ 60 °C, 1 + (T_1 − 60)/120 for 60 °C < T_1 ≤ 120 °C",
            "e_lim = 3·b_haz; the zone reaches the end if e < e_lim",
        ),
        assumptions=(
            "Heat-treated alloys of the 6000 series or work-hardened alloys of the 5000 series, MIG or TIG welding.",
            "The width counts from the middle of a butt weld and, at a fillet weld, from the face of the plate at the "
            "root of the weld.",
        ),
        limitations=(
            GB_NOTE,
            "Above 16 mm, or with parts that differ by more than a factor of 2, the code asks for a hardness test.",
        ),
        sources=(gb50429("3.3.2, figure 3.3.2 and table 3.3.2", "Width, temperature factor and rule for plate ends."),),
        related=("mechanical/A-1201", "mechanical/A-1604"),
        formula=_formula,
    )
)
