"""mechanical/Y-8011 — solution treatment and ageing of aluminium alloys."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MIL_ALUMINIUM, scope_error

CALC_ID = "mechanical/Y-8011"


# °F as printed: solution range, then ageing steps (low, high, least hours, longest hours or None)
WROUGHT = {
    "2014-T6": ((925, 945), (340, 360, 10, None)),
    "2017-T4": ((925, 950), None),
    "2024-T4": ((910, 930), None),
    "2024-T62_sheet_plate": ((910, 930), (365, 385, 9, None)),
    "2024-T62_other": ((910, 930), (365, 385, 16, None)),
    "2219-T62": ((985, 1005), (365, 385, 36, None)),
    "6061-T6": ((960, 1075), (310, 330, 18, None)),
    "6061-T6_extrusion": ((960, 1075), (340, 360, 8, None)),
    "6063-T6_extrusion": ((960, 985), (340, 360, 8, None)),
    "7050-T7451_plate": ((880, 900), (240, 260, 3, 6), (315, 335, 24, 30)),
    "7050-T7651_plate": ((880, 900), (240, 260, 3, 6), (315, 335, 12, 15)),
    "7075-T6_sheet_plate": ((860, 930), (240, 260, 24, None)),
    "7075-T6_extrusion": ((860, 880), (240, 260, 24, None)),
    "7075-T73_sheet_plate": ((860, 930), (215, 235, 6, 8), (315, 335, 24, 30)),
    "7075-T73_extrusion": ((860, 880), (215, 235, 6, 8), (340, 360, 6, 8)),
    "7075-T76_sheet_plate": ((860, 930), (240, 260, 3, 5), (315, 335, 15, 18)),
    "7178-T6_sheet": ((860, 930), (240, 260, 24, None)),
}
# solution range, soaking hours, ageing step
CAST = {
    "295-T62_casting": ((940, 970), (6, 18), (300, 320, 12, 20)),
    "319-T6_casting": ((920, 950), (6, 18), (300, 320, 1, 6)),
    "355-T6_casting": ((960, 995), (6, 24), (300, 320, 1, 6)),
    "355-T61_casting": ((960, 995), (6, 24), (300, 320, 10, 12)),
    "356-T6_casting": ((980, 1025), (6, 24), (300, 320, 1, 6)),
    "356-T61_casting": ((980, 1025), (6, 24), (300, 320, 6, 10)),
    "357-T6_casting": ((980, 1025), (8, 24), (300, 340, 2, 12)),
    "359-T61_casting": ((980, 1010), (10, 14), (300, 320, 8, 12)),
}
# thickness in inches up to: salt bath, longest for alclad, air furnace, longest for alclad, in minutes
SOAK = (
    (0.016, 10, 15, 20, 25),
    (0.020, 10, 20, 20, 30),
    (0.032, 15, 25, 25, 35),
    (0.063, 20, 30, 30, 40),
    (0.090, 25, 35, 35, 45),
    (0.124, 30, 40, 40, 50),
    (0.250, 35, 45, 50, 60),
    (0.500, 45, 55, 60, 70),
    (1.0, 60, 70, 90, 100),
    (1.5, 90, 100, 120, 130),
    (2.0, 105, 115, 150, 160),
    (2.5, 120, 130, 180, 190),
    (3.0, 135, 160, 210, 220),
    (3.5, 150, 175, 240, 250),
    (4.0, 165, 190, 270, 280),
)
DELAY = ((0.016, 5.0), (0.031, 7.0), (0.090, 10.0), (math.inf, 15.0))


def celsius(fahrenheit: float) -> float:
    return (fahrenheit - 32.0) / 1.8


def _formula(v, ctx):
    name, clad = v["alloy_temper"], v["alclad"] == "yes"
    out = {}
    if name in CAST:
        if clad or v["quench_delay"] is not None:
            raise scope_error(CALC_ID, "castings have no cladding and no quench delay table here.", "Leave these out.")
        (low, high), (least, most), *steps = CAST[name]
        out["soak_time"], out["longest_soak"] = 60.0 * least, 60.0 * most
    else:
        if v["thickness"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a wrought alloy needs the thickness.", "Give thickness.")
        inch = v["thickness"] / 25.4 * (1.0 - 1.0e-9)
        row = next((line for line in SOAK if inch <= line[0]), None)
        if row is None:
            raise scope_error(
                CALC_ID, "the soaking table ends at 4 inches (101.6 mm).", "Use thermocouples in the load."
            )
        (low, high), *steps = WROUGHT[name]
        if clad and name.startswith("6061"):
            high = 1000
        column = 1 if v["heating"] == "salt_bath" else 3
        out["soak_time"] = float(row[column])
        if clad:
            out["longest_soak"] = float(row[column + 1])
        limit = next(seconds for edge, seconds in DELAY if inch <= edge)
        out["largest_quench_delay"] = limit
        if v["quench_delay"] is not None and v["quench_delay"] > limit * (1.0 + 1.0e-9):
            ctx.warn(
                "quench_too_late", "The load gets into the quench too late: strength and corrosion resistance suffer."
            )
        if name.startswith(("7075", "7178")) and high > 900:
            ctx.warn(
                "melting_risk", "Above 482 °C (900 °F) parts of 7075 or 7178 may begin to melt: raise it with care."
            )
    width = 30 if name.startswith("6061") else 20
    if high - low > width:
        text = f"Pick a band of {width / 1.8:.0f} K inside this range and keep the whole load in it."
        ctx.warn("narrow_band", text)
    out["solution_low"], out["solution_high"] = celsius(low), celsius(high)
    if steps == [None]:
        out["ageing_time"] = 96.0
        ctx.warn("natural_ageing", "This temper ages at room temperature; the time shown is the least.")
        return out
    for step, keys in zip(steps, (("ageing", "ageing"), ("second", "second")), strict=False):
        key = keys[0]
        out[f"{key}_low"], out[f"{key}_high"] = celsius(step[0]), celsius(step[1])
        out[f"{key}_time"] = float(step[2])
        if step[3] is not None:
            out[f"{key}_time_max"] = float(step[3])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Solution treatment and ageing of aluminium alloys",
        version="1.0.0",
        summary="Solution temperature, soaking time, longest quench delay and the ageing steps for common wrought and cast aluminium alloys and tempers after a US military specification.",
        keywords=(
            "solution heat treatment",
            "ageing",
            "aging",
            "T6",
            "T73",
            "aluminium alloy",
            "quench delay",
            "soaking time",
            "固溶处理",
            "时效",
            "铝合金热处理",
            "淬火转移时间",
            "人工时效",
        ),
        inputs=(
            Param(
                "alloy_temper",
                "Alloy, temper and, where it matters, the product.",
                kind="choice",
                choices=(
                    "2014-T6",
                    "2017-T4",
                    "2024-T4",
                    "2024-T62_sheet_plate",
                    "2024-T62_other",
                    "2219-T62",
                    "6061-T6",
                    "6061-T6_extrusion",
                    "6063-T6_extrusion",
                    "7050-T7451_plate",
                    "7050-T7651_plate",
                    "7075-T6_sheet_plate",
                    "7075-T6_extrusion",
                    "7075-T73_sheet_plate",
                    "7075-T73_extrusion",
                    "7075-T76_sheet_plate",
                    "7178-T6_sheet",
                    "295-T62_casting",
                    "319-T6_casting",
                    "355-T6_casting",
                    "355-T61_casting",
                    "356-T6_casting",
                    "356-T61_casting",
                    "357-T6_casting",
                    "359-T61_casting",
                ),
            ),
            Param(
                "thickness",
                "Smallest dimension of the heaviest section; needed for wrought alloys.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heating",
                "Air furnace or salt bath.",
                kind="choice",
                choices=("air_furnace", "salt_bath"),
                required=False,
                default="air_furnace",
                default_reason="most common",
            ),
            Param(
                "alclad",
                "Whether the sheet has a clad surface.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="bare metal",
            ),
            Param(
                "quench_delay",
                "Time from opening the furnace to full immersion, to be checked.",
                unit="s",
                symbol="t_q",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("solution_low", "Lower end of the solution temperature.", "degC", "T_1"),
            Output("solution_high", "Upper end of the solution temperature.", "degC", "T_2"),
            Output("soak_time", "Least soaking time.", "min", "t_s"),
            Output("longest_soak", "Longest soaking time, where the specification sets one.", "min", "t_m"),
            Output("largest_quench_delay", "Longest time from furnace to quench.", "s", "t_d"),
            Output("ageing_low", "Lower end of the ageing temperature, first step.", "degC", "T_a1"),
            Output("ageing_high", "Upper end of the ageing temperature, first step.", "degC", "T_a2"),
            Output("ageing_time", "Least ageing time, first step.", "h", "t_a"),
            Output("ageing_time_max", "Longest ageing time of a range, first step.", "h", "t_b"),
            Output("second_low", "Lower end of the ageing temperature, second step.", "degC", "T_b1"),
            Output("second_high", "Upper end of the ageing temperature, second step.", "degC", "T_b2"),
            Output("second_time", "Least ageing time, second step.", "h", "t_c"),
            Output("second_time_max", "Longest ageing time, second step.", "h", "t_e"),
        ),
        formulas=("T(°C) = (T(°F) − 32)/1.8",),
        assumptions=(
            "The furnace is loaded so that air or salt reaches all surfaces, and holding starts when the instruments are back in the range.",
            "The quench is immersion in water; the delay runs from the opening of the door until the last corner is under water.",
        ),
        limitations=(
            "The specification was cancelled in 1997 in favour of SAE AMS-H-6088, and heat treating is now controlled by later AMS documents. The numbers are for reference.",
            "Forgings are left out: an amendment of 1992 has rules of its own for their quench.",
            "7075 plate and bar over 102 mm must stay at or below 488 °C, and the table of soaking times ends at that thickness.",
        ),
        sources=(MIL_ALUMINIUM,),
        related=(
            "mechanical/Y-8006",
            "mechanical/Y-8008",
            "mechanical/Y-8010",
        ),
        formula=_formula,
    )
)
