"""mechanical/J-8103 — bearing of a light timber truss at its support (JGJ/T 265)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import jgj265, missing, on_line, wrong

CALC_ID = "mechanical/J-8103"


_LENGTHS = (12.5, 25.0, 38.0, 50.0, 75.0, 100.0, 150.0)  # Table 5.1.4-1
_LENGTH_FACTORS = (1.75, 1.38, 1.25, 1.19, 1.13, 1.10, 1.00)


def _formula(v, ctx):
    width, length = v["width"], v["bearing_length"]
    area, short = width * length, 1.0
    if v["loading"] == "both_sides":
        if v["other_length"] is None:
            raise missing(CALC_ID, "loads on both sides need other_length.", "Give the length of the opposite bearing.")
        if v["other_length"] < length:
            raise wrong(CALC_ID, "bearing_length is not the smaller one.", "Exchange the two lengths.")
        area = min(width * (length + v["other_length"]) / 2.0, 1.5 * area)
    elif v["edge_distance"] >= 75.0 and v["high_bending"] == "no":
        short = on_line(min(max(length, _LENGTHS[0]), _LENGTHS[-1]), _LENGTHS, _LENGTH_FACTORS)
    shape = 1.0 + 0.15 * min(max(width / v["depth"] - 1.0, 0.0), 1.0)
    capacity = area * short * shape * v["bearing_strength"] / 1000.0
    if v["force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The timber is crushed at the bearing. Use a longer bearing or nail plates.")
    return {
        "utilization": v["force"] / capacity,
        "stress": 1000.0 * v["force"] / area,
        "capacity": capacity,
        "length_factor": short,
        "shape_factor": shape,
        "area": area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing of a light timber truss at its support (JGJ/T 265)",
        version="1.0.1",
        summary="Compression across the grain where a light timber truss rests on a wall or takes a load from both sides, with the factors for short bearings and flat members and the effect of nail plates.",
        keywords=(
            "truss bearing",
            "compression perpendicular to grain",
            "nail plate reinforcement",
            "heel joint",
            "桁架支座",
            "局部受压",
            "横纹承压",
            "齿板加强",
            "JGJ/T 265",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "force", "Design force on the bearing.", unit="kN", symbol="N_c", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the section.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bearing_length",
                "Length of the bearing along the grain, the smaller one if both sides are loaded.",
                unit="mm",
                symbol="L_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loading",
                "one_side: only the support presses. both_sides: a second load sits opposite, closer than the depth. both_sides_with_plates: the same, with nail plates that meet 6.2.3.",
                kind="choice",
                choices=("one_side", "both_sides", "both_sides_with_plates"),
                required=False,
                default="one_side",
                default_reason="a truss on a wall",
            ),
            Param(
                "other_length",
                "Length of the opposite bearing, for both_sides.",
                unit="mm",
                symbol="L_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_strength",
                "Design bearing strength across the grain. For both_sides the value for the whole face.",
                unit="MPa",
                symbol="f_c,90",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "edge_distance",
                "Distance of the bearing from the end of the member.",
                unit="mm",
                symbol="a_e",
                required=False,
                default=0.0,
                default_reason="at the end of the chord",
                hard_min=0.0,
            ),
            Param(
                "high_bending",
                "High bending stress in the member at the bearing.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="at a support",
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("stress", "Compression across the grain.", "MPa", "σ_90"),
            Output("capacity", "Design capacity of the bearing.", "kN", "N_R"),
            Output("length_factor", "Factor for a short bearing.", "1", "K_B"),
            Output("shape_factor", "Factor for a member that lies flat.", "1", "K_Zcp"),
            Output("area", "Area that counts.", "mm**2", "A"),
        ),
        formulas=(
            "N_c/(A·K_B·K_Zcp) ≤ f_c,90",
            "A = b·L_1 for one side and for both sides with nail plates; both sides without plates: b·(L_1 + L_2)/2 ≤ 1.5·b·L_1",
            "K_B from 1.75 (12.5 mm) to 1.00 (150 mm)",
            "K_Zcp = 1.00 for b/h ≤ 1 to 1.15 for b/h ≥ 2",
        ),
        assumptions=(
            "The bearing covers the full width of the member.",
            "For loads on both sides the factor K_B stays 1, on the safe side: the code gives the area and does not say whether it applies as well.",
        ),
        limitations=(
            "Follows JGJ/T 265-2012. It refers to the strengths of an older GB 50005; take the present values of GB 50005-2017.",
            "K_B needs at least 75 mm to the end of the member and no high bending stress at the bearing.",
            "Two loads count as opposite if their centres are no further apart than the depth.",
            "Nail plates count if they end within 6 mm of the bearing and 3 mm of its sides, and the web member above is at least as wide as the bearing (6.2.3).",
        ),
        sources=(
            jgj265(
                "5.1.4 to 5.1.6 and 6.2.3",
                "Equation 5.1.4, Tables 5.1.4-1 and 5.1.4-2, equation 5.1.5 and the details of the nail plates.",
            ),
        ),
        related=(
            "mechanical/J-6007",
            "mechanical/J-8101",
            "mechanical/J-7101",
        ),
        formula=_formula,
    )
)
