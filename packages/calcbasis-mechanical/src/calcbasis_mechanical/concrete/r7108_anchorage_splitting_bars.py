"""mechanical/R-7108 — Bars against splitting at the end of a post-tensioned member (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    STEEL,
)
from ._prestress import (
    SCOPE,
    gb50010,
    need_together,
)

CALC_ID = "mechanical/R-7108"


def _formula(v, ctx):
    h = v["height"]
    fyv = STEEL[v["steel"]][1]
    rows = [("", v["force"], v["edge_distance"])]
    if need_together(
        CALC_ID,
        "Both belong to the tendons on the other side of the centroid.",
        second_force=v["second_force"],
        second_edge_distance=v["second_edge_distance"],
    ):
        rows.append(("second", v["second_force"], v["second_edge_distance"]))
    if v["plate_side"] > v["base_side"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plate is higher than the area to which its load spreads.",
            hint="base_side is at most three times plate_side.",
        )
    split = face = pull = 0.0
    for _, force, edge in rows:
        if edge > h / 2.0 * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the edge distance is above half the height.",
                hint="Measure to the nearer edge.",
            )
        split = max(split, 0.18 * (1.0 - v["plate_side"] / v["base_side"]) * force * 1e3 / fyv)
        if edge <= 0.2 * h * (1.0 + 1e-9):
            tension = (0.25 - edge / h) * force
            pull = max(pull, tension)
            face = max(face, tension * 1e3 / fyv)
        else:
            ctx.warn(
                "end_bars_by_judgement",
                "The tendons lie more than 0.2 of the height from the edge. The standard then leaves the bars in the end face to your judgement.",
            )
    edge = max(e for _, _, e in rows)
    result = {
        "splitting_steel": split,
        "zone_length": min(3.0 * edge, 1.2 * h),
        "zone_height": 2.0 * edge,
        "end_tension": pull,
        "end_steel": face,
        "end_zone": 0.2 * h,
    }
    if v["width"] is not None:
        result["least_steel_volume"] = 0.005 * v["width"] * result["zone_length"] * result["zone_height"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars against splitting at the end of a post-tensioned member (GB/T 50010)",
        version="1.0.0",
        summary="Extra stirrups against splitting behind the anchors and against cracks in the end face of a post-tensioned member, with the zones where they go, to GB/T 50010, 10.3.8.",
        keywords=(
            "anchorage zone",
            "bursting reinforcement",
            "spalling reinforcement",
            "end block",
            "post-tensioning",
            "GB/T 50010",
            "端部锚固区",
            "防劈裂钢筋",
            "端面裂缝",
            "附加竖向钢筋",
            "后张法",
        ),
        inputs=(
            positive(
                "force",
                "Design force of the tendons on one side of the centroid: 1.2 times the force at the jack (mechanical/R-7107).",
                "kN",
                "P",
            ),
            positive("edge_distance", "Distance from the centre of these tendons to the nearer edge.", "mm", "e"),
            positive("height", "Height of the end section.", "mm", "h"),
            positive("plate_side", "Height of the pressed area behind the plate.", "mm", "l_l"),
            positive("base_side", "Height of the area to which this load spreads (6.6.2).", "mm", "l_b"),
            positive("second_force", "Force of tendons on the other side of the centroid.", "kN", "P_2", False),
            positive("second_edge_distance", "Distance of those tendons to their nearer edge.", "mm", "e_2", False),
            positive("width", "Width of the member at its end, to get the smallest volume of steel.", "mm", "b", False),
            Param(
                "steel",
                "Grade of these bars.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="ribbed bars, as the standard advises",
            ),
        ),
        outputs=(
            Output("splitting_steel", "Area of the extra stirrups against splitting.", "mm**2", "A_sb"),
            Output("zone_length", "Length of the zone for them, from the end face.", "mm", "l"),
            Output("zone_height", "Height of this zone.", "mm", "h_z"),
            Output("end_steel", "Area of the upright bars at the end face.", "mm**2", "A_sv"),
            Output("end_tension", "Pull in the end face.", "kN", "T_s"),
            Output("end_zone", "Depth from the end face for these bars.", "mm", "l_e"),
            Output(
                "least_steel_volume",
                "Smallest volume of stirrup steel in the zone against splitting.",
                "mm**3",
                "U_min",
            ),
        ),
        formulas=(
            "A_sb = 0.18·(1 − l_l/l_b)·P/f_yv",
            "l = min(3·e, 1.2·h), h_z = 2·e",
            "T_s = (0.25 − e/h)·P for e ≤ 0.2·h",
            "A_sv = T_s/f_yv",
            "l_e = 0.2·h",
            "U_min = 0.5 %·b·l·h_z",
            "With tendons on both sides the larger A_sb and the larger A_sv count",
        ),
        assumptions=("The tendons lie close together near the bottom, or near the bottom and the top.",),
        limitations=(
            SCOPE,
            "The stirrups against splitting go behind the spiral or mesh of mechanical/R-7107, spread evenly.",
            "Check the end face across the width in the same way, and join both sets of bars to a mesh.",
            "With tendons on both sides, the zone shown is that of the larger edge distance.",
            "For precast members, cantilevers, and anchors in pockets along the beam.",
        ),
        sources=(gb50010("10.3.8", "Bars against splitting and cracks in the end face."),),
        related=(
            "mechanical/R-7107",
            "mechanical/R-7206",
            "mechanical/R-6603",
        ),
        formula=_formula,
    )
)
