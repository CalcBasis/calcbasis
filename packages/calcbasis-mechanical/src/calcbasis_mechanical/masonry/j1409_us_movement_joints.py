"""mechanical/J-1409 — movement joints in brick and block walls: spacing and width (US manual, 1992)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import US_SCOPE, missing, tm5809

CALC_ID = "mechanical/J-1409"


_FOOT = 0.3048
_PANELS = {"none": (2.0, 18.0), "16_inch": (3.0, 24.0), "8_inch": (4.0, 30.0)}  # length to height, feet; Table 4-1
_CLIMATE = {"humid": 6.0, "intermediate": 0.0, "arid": -6.0}  # feet


def _formula(v, ctx):
    if v["wall_type"] == "clay_brick":
        if v["joint_spacing"] is None or v["temperature_range"] is None:
            raise missing(CALC_ID, "a brick wall needs more.", "Give joint_spacing and temperature_range.")
        strain = 0.0003 + 0.000004 * max(100.0, 1.8 * v["temperature_range"])
        growth = 1000.0 * strain * v["joint_spacing"]
        if 2.0 * growth > 25.4 * (1.0 + 1e-9):
            ctx.warn("joint_too_wide", "The joint would be wider than 1 inch, the widest of Table 4-2. Add joints.")
        return {
            "growth": growth,
            "joint_width": 2.0 * growth,
            "largest_brick_spacing": 0.0254 / (2.0 * strain),
        }
    if v["wall_height"] is None:
        raise missing(CALC_ID, "a block wall needs its height.", "Give wall_height.")
    if v["exposed"] == "no":
        spacing = min(4.0 * v["wall_height"], 100.0 * _FOOT)
    else:
        times, most = _PANELS[v["joint_steel"]]
        spacing = min(times * v["wall_height"], (most + _CLIMATE[v["climate"]]) * _FOOT)
    return {"block_spacing": 0.5 * spacing if v["end_held"] == "yes" else spacing}


register(
    Calculation(
        id=CALC_ID,
        name="Movement joints in brick and block walls: spacing and width (US manual, 1992)",
        version="1.0.0",
        summary="Growth of a clay brick wall from moisture and heat with the joint it needs, or the spacing of control joints in a wall of concrete blocks that shrinks.",
        keywords=(
            "control joint",
            "expansion joint",
            "shrinkage",
            "brick growth",
            "movement joint",
            "控制缝",
            "伸缩缝",
            "收缩",
            "砖膨胀",
            "masonry",
            "砌体结构",
            "TM 5-809-3",
            "CMU",
            "concrete block",
        ),
        inputs=(
            Param(
                "wall_type",
                "clay_brick: the wall grows. concrete_block: the wall shrinks.",
                kind="choice",
                choices=("clay_brick", "concrete_block"),
            ),
            Param(
                "joint_spacing",
                "Clay brick: distance between the expansion joints.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature_range",
                "Clay brick: largest temperature difference in the life of the wall. Not less than 100 °F (55.6 K) counts.",
                unit="delta_degC",
                symbol="T_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_height",
                "Concrete blocks: height between supports.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joint_steel",
                "Concrete blocks: spacing of the steel in the bed joints, two wires of 9 gauge.",
                kind="choice",
                choices=("none", "16_inch", "8_inch"),
                required=False,
                default="none",
                default_reason="the safe side",
            ),
            Param(
                "climate",
                "Concrete blocks: humid or arid air changes the spacing by 6 feet.",
                kind="choice",
                choices=("humid", "intermediate", "arid"),
                required=False,
                default="intermediate",
                default_reason="the table is for this",
            ),
            Param(
                "exposed",
                "Concrete blocks: no, if cracks would not be seen.",
                kind="choice",
                choices=("yes", "no"),
                required=False,
                default="yes",
                default_reason="the safe side",
            ),
            Param(
                "end_held",
                "Concrete blocks: yes near a bonded corner, where one end of the panel is held.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="a panel between two joints",
            ),
        ),
        outputs=(
            Output("growth", "Clay brick: growth between two joints.", "mm", "W_x"),
            Output("joint_width", "Clay brick: width of the joint, twice the growth.", "mm", "w_j"),
            Output(
                "largest_brick_spacing", "Clay brick: largest spacing for a joint of 1 inch, the widest.", "m", "L_max"
            ),
            Output("block_spacing", "Concrete blocks: largest spacing of the control joints.", "m", "L_c"),
        ),
        formulas=(
            "brick: W_x = (0.0003 + 0.0000072·T_d)·L, w_j = 2·W_x",
            "blocks: L_c = min(r·H, L_t), r = 2, 3 or 4",
            "blocks out of sight: L_c = min(4·H, 100 ft)",
        ),
        assumptions=(
            "Clay brick grows by 0.0003 of its length from moisture and by 0.000004 for each °F.",
            "The sealant of a joint can be pressed to half its width, so the joint is twice as wide as the growth.",
            "The blocks are of the moisture-controlled type of the time (ASTM C90, Type I).",
            "The rule for humid and arid air changes the largest spacing, not the ratio of length to height.",
        ),
        limitations=(
            US_SCOPE,
            "Put a first expansion joint of a brick wall 6 to 10 feet from a corner. In a parapet use half the spacing.",
            "Joints are also needed where the height or the thickness of the wall changes and at other places of high stress. Joints next to openings weaken the wall.",
        ),
        sources=(
            tm5809(
                "4-2, 4-3, equation 4-1, Tables 4-1 and 4-2",
                "Growth of brick, width of the joints and spacing of the control joints of block walls.",
            ),
        ),
        related=(
            "mechanical/J-1401",
            "mechanical/J-3602",
        ),
        formula=_formula,
    )
)
