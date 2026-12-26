"""mechanical/N-7001 — radiator area and number of sections."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MEASURES_2009, degrees, scope_error, share

CALC_ID = "mechanical/N-7001"


def _formula(v, ctx):
    difference = v["water_temperature_mean"] - v["room_temperature"]
    if difference <= 0.0:
        raise scope_error(CALC_ID, "the water is not warmer than the room.", "The radiator would give no heat.")
    corrections = v["length_factor"] * v["connection_factor"] * v["casing_factor"]
    area = v["heat"] * corrections / (v["coefficient"] * difference)
    out = {"area": area}
    if v["section_area"] is not None:
        exact = area / v["section_area"]
        if exact > 1e6:
            raise scope_error(CALC_ID, "more than a million sections are needed.", "Check the inputs.")
        nearest = round(exact)
        if abs(exact - nearest) < 1e-9 * exact:
            number = nearest
        else:
            down = math.floor(exact)
            number = down if 1.0 - down / exact < v["allowed_shortage"] - 1e-12 else down + 1
        out["sections_exact"] = exact
        out["sections"] = number
        out["heat_ratio"] = number / exact
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Radiator size: area and number of sections",
        version="1.0.0",
        summary=(
            "Area of a radiator for the heat of a room from its coefficient of heat transfer and the corrections "
            "for length, connection and casing, and the number of sections with the rounding rule of the Chinese "
            "technical measures."
        ),
        keywords=(
            "radiator sizing",
            "number of radiator sections",
            "radiator area",
            "cast iron radiator",
            "heating radiator correction factors",
            "散热器面积",
            "散热器片数",
            "散热器选型",
            "暖气片数量",
            "散热器修正系数",
        ),
        inputs=(
            Param(
                "heat",
                "Heat that the radiator has to give.",
                unit="W",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_temperature_mean",
                "Mean temperature of the water in the radiator.",
                unit="degC",
                symbol="t_p",
                hard_min=0.0,
                hard_max=150.0,
            ),
            degrees("room_temperature", "Temperature of the room.", "t_n", -20.0, 50.0),
            Param(
                "coefficient",
                "Coefficient of heat transfer of the radiator at this difference of temperature.",
                unit="W/(m**2*K)",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length_factor",
                "Correction for the number of sections or the length.",
                unit="1",
                symbol="β_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.0,
                default_reason="6 to 10 sections",
            ),
            Param(
                "connection_factor",
                "Correction for the way the pipes are connected.",
                unit="1",
                symbol="β_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.0,
                default_reason="no correction",
            ),
            Param(
                "casing_factor",
                "Correction for a niche or a casing.",
                unit="1",
                symbol="β_3",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.0,
                default_reason="free in front of the wall",
            ),
            Param(
                "section_area",
                "Heating area of one section.",
                unit="m**2",
                symbol="f_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            share(
                "allowed_shortage",
                "Part of the heat that may be missing when the number is rounded down.",
                "x_r",
                default=0.05,
                default_reason="two-pipe systems, clause 2.3.3",
            ),
        ),
        outputs=(
            Output("area", "Heating area.", "m**2", "F"),
            Output("sections_exact", "Number of sections before rounding.", "1", "n_x"),
            Output("sections", "Number of sections.", "1", "n"),
            Output("heat_ratio", "Heat of these sections over the heat needed.", "1", "u_n"),
        ),
        formulas=(
            "F = Q·β_1·β_2·β_3/[K·(t_p − t_n)]",
            "n_x = F/f_1",
            "n = ⌊n_x⌋ if 1 − ⌊n_x⌋/n_x < x_r, otherwise n = ⌈n_x⌉",
            "u_n = n/n_x",
        ),
        assumptions=("The coefficient belongs to the difference of temperature and the flow of the design.",),
        limitations=(
            (
                "For one-pipe systems the measures allow 7.5 % in the first third, 5 % in the middle and 2.5 % in the "
                "last third of the radiators."
            ),
            (
                "The correction for the length depends on the number of sections: 0.95 below 6 cast iron sections, "
                "1.0 for 6 to 10, more above. Repeat with the number found."
            ),
            "Heat from bare pipes in the room can be taken off the demand first.",
            "For radiators with a rating in watts use mechanical/N-7002.",
        ),
        sources=(MEASURES_2009,),
        related=(
            "mechanical/N-7002",
            "mechanical/N-7003",
            "mechanical/H-7408",
        ),
        formula=_formula,
    )
)
