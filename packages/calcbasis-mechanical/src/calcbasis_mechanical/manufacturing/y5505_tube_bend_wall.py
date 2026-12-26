"""mechanical/Y-5505 — wall thinning and thickening in tube bending."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import TUBE_GEOMETRY, scope_error

CALC_ID = "mechanical/Y-5505"


def _formula(v, ctx):
    radius, half, neutral = v["bend_radius"], 0.5 * v["outside_diameter"], v["bend_radius"] - v["neutral_shift"]
    if v["wall"] > half:
        raise scope_error(CALC_ID, "the wall is thicker than half the tube.", "Check diameter and wall.")
    if radius <= half:
        raise scope_error(
            CALC_ID, "the inside of the bend has no radius left.", "Use a radius above half the diameter."
        )
    if v["neutral_shift"] >= half:
        raise scope_error(
            CALC_ID, "the neutral line lies outside the tube.", "It shifts by a small part of the diameter."
        )
    outer, inner = neutral / (radius + half), neutral / (radius - half)
    out = {
        "outer_wall": v["wall"] * outer,
        "inner_wall": v["wall"] * inner,
        "thinning": 100.0 * (1.0 - outer),
        "thickening": 100.0 * (inner - 1.0),
        "outer_strain": 100.0 * (1.0 / outer - 1.0),
        "bend_ratio": radius / v["outside_diameter"],
    }
    if v["required_wall"] is not None:
        out["order_wall"] = v["required_wall"] / outer
        if out["outer_wall"] < v["required_wall"]:
            ctx.warn("wall_too_thin", "The wall at the outside falls below the required wall: order the thicker wall.")
    if out["bend_ratio"] < 1.5:
        ctx.warn("tight_bend", "The radius is below 1.5 diameters: a mandrel and a wiper die are usually needed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wall thinning and thickening in tube bending",
        version="1.0.0",
        summary="Wall at the outside and the inside of a tube bent to a given centre-line radius, with thinning, stretch and the wall to order for a required smallest wall.",
        keywords=(
            "tube bending",
            "wall thinning",
            "centre-line radius",
            "bend factor",
            "弯管减薄",
            "壁厚减薄率",
            "弯管壁厚",
            "绕弯",
        ),
        inputs=(
            Param(
                "outside_diameter",
                "Outside diameter of the tube.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("wall", "Wall before bending.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bend_radius",
                "Radius of the centre line.",
                unit="mm",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "neutral_shift",
                "Distance of the neutral line from the centre line, towards the inside of the bend.",
                unit="mm",
                symbol="c",
                required=False,
                default=0.0,
                default_reason="neutral line in the middle",
                hard_min=0.0,
            ),
            Param(
                "required_wall",
                "Smallest wall needed after bending.",
                unit="mm",
                symbol="t_req",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("outer_wall", "Wall at the outside of the bend.", "mm", "t_o"),
            Output("inner_wall", "Wall at the inside of the bend.", "mm", "t_i"),
            Output("thinning", "Loss of wall at the outside.", "percent", "r_o"),
            Output("thickening", "Gain of wall at the inside.", "percent", "r_i"),
            Output("outer_strain", "Stretch along the outside.", "percent", "e_o"),
            Output("bend_ratio", "Centre-line radius over outside diameter.", "1", "R/D"),
            Output("order_wall", "Wall before bending that leaves the required wall.", "mm", "t_ord"),
        ),
        formulas=(
            "t_o = t·(R − c)/(R + D/2)",
            "t_i = t·(R − c)/(R − D/2)",
            "e_o = (D/2 + c)/(R − c)",
            "t_ord = t_req·(R + D/2)/(R − c)",
        ),
        assumptions=(
            "Sections stay round and flat, and strain is in proportion to the distance from the neutral line.",
            "The hoop strain is zero, so all stretch comes from the wall.",
        ),
        limitations=(
            "In a free tube part of the stretch comes from the circumference, so the thinning is usually smaller than here. A tight pressure die or a mandrel that drags adds to it.",
            "Ovality is not computed. Code limits for pipe bends are checked in mechanical/P-212.",
        ),
        sources=(TUBE_GEOMETRY,),
        related=(
            "mechanical/Y-5506",
            "mechanical/Y-5508",
            "mechanical/P-212",
            "mechanical/F-5010",
        ),
        formula=_formula,
    )
)
