"""mechanical/J-2104 — bearing beam or ring beam that spreads a load on masonry (GB 50003)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, STRENGTH, gb50003, scope_error, wrong

CALC_ID = "mechanical/J-2104"


def _formula(v, ctx):
    wide, h = v["bearing_width"], v["wall_thickness"]
    if wide > h:
        raise wrong(CALC_ID, "the bearing beam is wider than the wall.", "bearing_width is at most wall_thickness.")
    second = wide * v["bearing_height"] ** 3 / 12.0
    height = 2.0 * (v["concrete_modulus"] * second / (v["masonry_modulus"] * h)) ** (1.0 / 3.0)
    spread = math.pi * height
    if v["length"] is not None and v["length"] <= spread:
        raise scope_error(
            CALC_ID,
            f"the bearing beam must be longer than {spread:.0f} mm to spread the load.",
            "Make it longer, or check it as a rigid pad with mechanical/J-2103.",
        )
    above = math.pi * wide * height * v["stress_above"] / 2000.0
    demand = above + v["beam_reaction"]
    capacity = 2.4 * (0.8 if v["spread"] == "uneven" else 1.0) * v["strength"] * wide * height / 1000.0
    used = demand / capacity
    if used > 1.0:
        ctx.warn("overloaded", "The masonry is overloaded. A higher bearing beam spreads the load further.")
    return {
        "capacity": capacity,
        "demand": demand,
        "utilization": used,
        "equivalent_height": height,
        "spread_length": spread,
        "load_above": above,
        "second_moment": second,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing beam or ring beam that spreads a load on masonry (GB 50003)",
        version="1.0.0",
        summary="Check of the masonry below a long concrete beam, such as a ring beam, that spreads the reaction of a floor beam along the wall: equivalent height, spread length, load from above and load that the masonry carries.",
        keywords=(
            "bearing beam",
            "ring beam",
            "spreader beam",
            "local compression",
            "elastic foundation",
            "masonry wall",
            "垫梁",
            "圈梁",
            "垫梁折算高度",
            "局部受压",
            "柔性垫梁",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "beam_reaction",
                "Design reaction of the floor beam.",
                unit="kN",
                symbol="N_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_width",
                "Width of the bearing beam across the wall.",
                unit="mm",
                symbol="b_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_height",
                "Height of the bearing beam.",
                unit="mm",
                symbol="h_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "concrete_modulus",
                "Elastic modulus of its concrete.",
                unit="MPa",
                symbol="E_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness", "Thickness of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "masonry_modulus",
                "Elastic modulus of the masonry, from mechanical/J-1006.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            STRENGTH,
            Param(
                "stress_above",
                "Mean design stress in the wall from the load above.",
                unit="MPa",
                symbol="σ_0",
                required=False,
                default=0.0,
                default_reason="no load above",
                hard_min=0.0,
            ),
            Param(
                "spread",
                "uneven: the floor beam bears on one side of the bearing beam. even: the load is spread evenly across the wall.",
                kind="choice",
                choices=("uneven", "even"),
                required=False,
                default="uneven",
                default_reason="floor beams bear on the inner side",
            ),
            Param(
                "length",
                "Length of the bearing beam. It must exceed π·h_0.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("capacity", "Load that the masonry carries.", "kN", "N_u"),
            Output("demand", "Beam reaction and load from above.", "kN", "N_d"),
            Output("utilization", "Demand over capacity.", "1", "u"),
            Output("equivalent_height", "Equivalent height of the bearing beam.", "mm", "h_0"),
            Output("spread_length", "Length over which the pressure spreads.", "mm", "L_0"),
            Output("load_above", "Load from above that counts.", "kN", "N_0"),
            Output("second_moment", "Second moment of area of the bearing beam.", "mm**4", "I_c"),
        ),
        formulas=(
            "N_0 + N_l ≤ 2.4·δ_2·f·b_b·h_0",
            "N_0 = π·b_b·h_0·σ_0/2",
            "h_0 = 2·∛(E_c·I_c/(E·h)), I_c = b_b·h_b³/12",
            "L_0 = π·h_0, δ_2 = 0.8 uneven, 1.0 even",
        ),
        assumptions=(
            "The bearing beam rests on the masonry as on elastic ground. The pressure falls to zero at π·h_0/2 to both sides of the load.",
        ),
        limitations=(
            SCOPE,
            "The bending and shear in the bearing beam are not calculated.",
            "Several floor beams whose spread lengths overlap are not covered.",
            "Hollow blocks without grout need care, since the code gives no rule of its own for them here.",
        ),
        sources=(gb50003("5.2.6", "Eq. 5.2.6-1 to 5.2.6-3, Fig. 5.2.6, and the commentary on the uneven load."),),
        related=(
            "mechanical/J-1006",
            "mechanical/J-2102",
            "mechanical/J-2103",
        ),
        formula=_formula,
    )
)
