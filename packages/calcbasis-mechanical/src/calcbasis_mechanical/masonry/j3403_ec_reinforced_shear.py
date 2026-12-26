"""mechanical/J-3403 — reinforced masonry in shear (Eurocode 6)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC_DESIGN_STRENGTH, EC_SCOPE, en1996, missing, wrong

CALC_ID = "mechanical/J-3403"


def _strength(v) -> float:
    width, depth, given = v["width"], v["depth"], v["shear_strength"]
    if given is not None:
        if v["main_bars"] is not None:
            raise wrong(CALC_ID, "give shear_strength or main_bars, not both.", "Leave one of them out.")
        if v["member"] == "wall" or v["support_distance"] is None:
            return given
        return max(given, min(given * min(max(2.0 * depth / v["support_distance"], 1.0), 4.0), 0.3))
    if v["main_bars"] is None or v["material_factor"] is None:
        raise missing(
            CALC_ID,
            "the shear strength of the masonry is open.",
            "Give shear_strength, or main_bars and material_factor.",
        )
    partial = v["material_factor"]
    strength = min(0.35 + 17.5 * v["main_bars"] / (width * depth), 0.7) / partial
    if v["shear_span"] is not None and v["shear_span"] <= 6.0 * depth * (1.0 + 1e-9):
        strength = min(strength * (2.5 - 0.25 * v["shear_span"] / depth), 1.75 / partial)
    return strength


def _links(v, ctx, least: float) -> float:
    area, steel, wall = v["link_area"], v["link_strength"], v["member"] == "wall"
    if area == 0.0:
        return 0.0
    if steel is None or (not wall and v["link_spacing"] is None):
        raise missing(CALC_ID, "the shear bars need more input.", "Give link_strength, and link_spacing for a beam.")
    if area < least * (1.0 - 1e-9):
        ctx.warn("few_links", "The shear bars are below 0.05 % of the section, so they do not count.")
        return 0.0
    if wall:
        return 0.9 * area * steel
    if v["link_angle"] < 45.0:
        raise wrong(CALC_ID, "links must stand at 45 to 90 degrees to the axis.", "Check link_angle.")
    angle = math.radians(v["link_angle"])
    return 0.9 * v["depth"] * area / v["link_spacing"] * steel * (math.sin(angle) + math.cos(angle))


def _formula(v, ctx):
    area = v["width"] * v["depth"]
    strength, least = _strength(v), 0.0005 * area
    masonry, links = strength * area / 1000.0, _links(v, ctx, least) / 1000.0
    most = (2.0 if v["member"] == "wall" else 0.25 * v["strength"]) * area / 1000.0
    capacity = min(masonry + links, most) if links else masonry
    if v["shear_force"] > capacity:
        ctx.warn("overloaded", "The shear force is above what the member carries.")
    return {
        "utilization": v["shear_force"] / capacity,
        "capacity": capacity,
        "masonry_part": masonry,
        "link_part": links,
        "upper_limit": most,
        "used_strength": strength,
        "least_links": least,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced masonry in shear (Eurocode 6)",
        version="1.0.0",
        summary="Shear force that a reinforced masonry wall or beam carries, with the help of the main bars, the nearness of the support and links.",
        keywords=(
            "reinforced masonry shear",
            "shear reinforcement",
            "links",
            "Annex J",
            "shear span",
            "配筋砌体受剪",
            "箍筋",
            "剪跨比",
            "附录J",
            "水平钢筋",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "member",
                "wall: force in the plane of the wall. beam: a beam, or a wall that bends out of its plane.",
                kind="choice",
                choices=("wall", "beam"),
            ),
            Param("shear_force", "Design shear force.", unit="kN", symbol="V_Ed", hard_min=0.0),
            Param(
                "width",
                "Thickness of the wall, or least width of the beam.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Length of the wall, or effective depth of the beam.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_DESIGN_STRENGTH,
            Param(
                "shear_strength",
                "Design shear strength of the masonry or of the infill, whichever is less. Leave it out to use Annex J.",
                unit="MPa",
                symbol="f_vd0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "main_bars",
                "Area of the main bars in concrete infill, for Annex J.",
                unit="mm**2",
                symbol="A_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "material_factor",
                "Partial factor of the masonry, for Annex J.",
                symbol="γ_M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_span",
                "Largest moment over largest shear force, for Annex J: simple beams and cantilevers.",
                unit="mm",
                symbol="a_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "support_distance",
                "Distance of the section from the face of the support, for a beam without Annex J.",
                unit="mm",
                symbol="a_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "link_area",
                "Wall: all horizontal bars over the height. Beam: one set of links.",
                unit="mm**2",
                symbol="A_sw",
                required=False,
                default=0.0,
                default_reason="no shear reinforcement",
                hard_min=0.0,
            ),
            Param(
                "link_strength",
                "Design strength of the shear bars.",
                unit="MPa",
                symbol="f_yd",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "link_spacing",
                "Distance of the links along a beam.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "link_angle",
                "Angle of the links to the axis of a beam, 45 to 90 degrees.",
                unit="deg",
                symbol="α",
                required=False,
                default=90.0,
                default_reason="upright links",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Shear force that the member carries.", "kN", "V_Rd"),
            Output("masonry_part", "Part of the masonry.", "kN", "V_Rd1"),
            Output("link_part", "Part of the shear bars.", "kN", "V_Rd2"),
            Output("upper_limit", "Largest shear force with shear bars.", "kN", "V_max"),
            Output("used_strength", "Shear strength of the masonry with its increase.", "MPa", "f_vd"),
            Output("least_links", "Least area of shear bars that counts.", "mm**2", "A_min"),
        ),
        formulas=(
            "V_Rd = V_Rd1 + V_Rd2 ≤ V_max, V_Rd1 = f_vd·b·d",
            "wall: V_Rd2 = 0.9·A_sw·f_yd, V_max = 2.0 MPa·b·d",
            "beam: V_Rd2 = 0.9·d·(A_sw/s)·f_yd·(1 + cot α)·sin α",
            "beam: V_max = 0.25·f_d·b·d",
            "Annex J: f_vd = χ·(0.35 + 17.5·ρ)/γ_M, first ≤ 0.7/γ_M, then ≤ 1.75/γ_M",
            "ρ = A_s/(b·d), χ = 2.5 − 0.25·a_v/d for a_v ≤ 6·d",
            "beam: f_vd = f_vd0·min(2·d/a_x, 4) ≤ 0.3 MPa, not below f_vd0",
            "A_min = 0.0005·b·d",
        ),
        assumptions=(
            "Shear bars are anchored on both sides of a crack.",
            "Annex J holds for main bars in pockets, cores or cavities that are filled with concrete.",
        ),
        limitations=(
            EC_SCOPE,
            "Links in a beam stand no farther apart than 0.75·d and 300 mm.",
            "If the concrete infill carries much more than the masonry, use EN 1992-1-1.",
            "Annex J is informative; your National Annex may replace it.",
        ),
        sources=(
            en1996("6.7.2, 6.7.3", "Equations 6.33 to 6.43 for walls and beams."),
            en1996(
                "Annex J, 8.2.3",
                "Shear strength with main bars, equations J.1 to J.3, and the least area of shear bars.",
            ),
        ),
        related=(
            "mechanical/J-3401",
            "mechanical/J-2403",
            "mechanical/J-1103",
            "mechanical/J-3304",
        ),
        formula=_formula,
    )
)
