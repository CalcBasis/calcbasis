"""mechanical/J-4205 — earthen and adobe houses in earthquake zones (IS 13827)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_IMPORTANCE, IS_ZONE, is13827, scope_error

CALC_ID = "mechanical/J-4205"


_OPENINGS = {"II": 0.50, "III": 0.40, "IV": 0.40, "V": 1.0 / 3.0}  # 10.1.7 with Amendments 1 and 2


def _formula(v, ctx):
    severe, vital = v["zone"] in ("IV", "V"), v["importance"] == "1.5"
    if severe and vital:
        raise scope_error(
            CALC_ID, "important buildings must not have earthen walls in zones IV and V.", "Use another material."
        )
    most = 1.0 if severe or vital else 2.0
    thick, height, length = v["thickness"] / 1000.0, v["height"], v["length"]
    longest, highest = min(10.0 * thick, 64.0 * thick**2 / height), 8.0 * thick
    ratio, limit = v["opening_sum"] / length, _OPENINGS[v["zone"]]
    use = [v["storeys"] / most, length / longest, height / highest, ratio / limit]
    if v["widest_opening"] is not None:
        use.append(v["widest_opening"] / 1.2)
    if v["corner_distance"] is not None:
        use.append(1.2 / v["corner_distance"])
    if v["lintel_bearing"] is not None:
        use.append(300.0 / v["lintel_bearing"])
    if max(use) > 1.0 + 1e-9:
        ctx.warn(
            "breaks_rule", "The house breaks at least one rule. Use a thicker or shorter wall, or smaller openings."
        )
    wide = (1.0 if v["storeys"] == 1.0 else 1.5) if v["soil"] == "firm" else (1.5 if v["storeys"] == 1.0 else 2.0)
    return {
        "utilization": max(use),
        "largest_length": longest,
        "largest_height": highest,
        "opening_ratio": ratio,
        "opening_limit": limit,
        "most_storeys": most,
        "footing_width": wide * v["thickness"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Earthen and adobe houses in earthquake zones (IS 13827)",
        version="1.0.0",
        summary="Largest length and height of an earthen wall, its openings, the number of storeys and the width of the footing for a house of adobe or rammed earth.",
        keywords=(
            "adobe house",
            "earthen wall",
            "rammed earth",
            "mud house",
            "earthquake limits",
            "土坯房",
            "生土墙",
            "夯土墙",
            "抗震限值",
            "墙长墙高限值",
            "IS 13827",
            "Indian Standard",
            "印度标准砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            IS_ZONE,
            IS_IMPORTANCE,
            Param(
                "storeys",
                "Full storeys of the house, without an attic.",
                symbol="n",
                hard_min=1.0,
                whole=True,
                hard_max=4.0,
            ),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("height", "Height of the wall.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "length",
                "Length of the wall between cross walls or buttresses.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_sum",
                "Sum of the widths of the openings in the wall.",
                unit="m",
                symbol="b_o",
                required=False,
                default=0.0,
                default_reason="no openings",
                hard_min=0.0,
            ),
            Param(
                "widest_opening",
                "Width of the widest opening.",
                unit="m",
                symbol="b_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "corner_distance",
                "Distance of the first opening from the outside corner.",
                unit="m",
                symbol="a_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lintel_bearing",
                "Bearing of the lintel on each side.",
                unit="mm",
                symbol="l_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "soil",
                "Ground under the footing: firm or soft.",
                kind="choice",
                choices=("firm", "soft"),
                required=False,
                default="firm",
                default_reason="common ground",
            ),
        ),
        outputs=(
            Output("utilization", "Largest ratio of a rule. In order up to 1.", "1", "u"),
            Output("largest_length", "Largest length of the wall.", "m", "L_max"),
            Output("largest_height", "Largest height of the wall.", "m", "h_max"),
            Output("opening_ratio", "Openings over the length of the wall.", "1", "r_o"),
            Output("opening_limit", "Largest share of openings.", "1", "r_max"),
            Output("most_storeys", "Largest number of full storeys.", "1", "n_max"),
            Output("footing_width", "Width of the strip footing.", "mm", "b_f"),
        ),
        formulas=(
            "L ≤ min(10·t, 64·t²/h)",
            "h ≤ 8·t",
            "b_o/L ≤ r_max",
            "b_f = t, 1.5·t or 2·t",
        ),
        assumptions=(
            "One storey with an attic counts as one storey for the walls. For its footing the code asks for the width of two storeys.",
        ),
        limitations=(
            "Follows IS 13827:1993 with Amendments 1 and 2. Look for later amendments before you build.",
            "The rules are guidelines for low cost houses, not a calculation of the strength.",
            "The soil must be tested as clause 8 describes, and the walls kept dry.",
            "Bands of wood or bamboo at lintel and roof level are needed too (clause 11).",
        ),
        sources=(
            is13827("10.1 with Amendments 1 and 2", "Storeys, walls and openings of earthen buildings."),
            is13827("10.3", "Width of the footing."),
        ),
        related=(
            "mechanical/J-4204",
            "mechanical/J-4203",
        ),
        formula=_formula,
    )
)
