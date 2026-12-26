"""mechanical/J-3404 — reinforced masonry deep beam in shear (EN 1996-1-1)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC_DESIGN_STRENGTH, EC_SCOPE, en1996, missing, scope_error

CALC_ID = "mechanical/J-3404"


def _formula(v, ctx):
    span, height = 1.15 * v["opening"], v["height"]
    if height < 0.5 * span * (1.0 - 1e-9):
        raise scope_error(
            CALC_ID, "the masonry is lower than half the span, so this is no deep beam.", "Use mechanical/J-3403."
        )
    arm = 1000.0 * min(0.7 * span, 0.4 * height + 0.2 * span)
    depth = 1.3 * arm
    area = v["width"] * depth
    masonry, links, most = v["shear_strength"] * area / 1000.0, 0.0, 0.25 * v["strength"] * area / 1000.0
    if v["link_area"] > 0.0:
        if v["link_spacing"] is None or v["link_strength"] is None:
            raise missing(CALC_ID, "the links need more input.", "Give link_spacing and link_strength.")
        angle = math.radians(v["link_angle"])
        pull = v["link_area"] / v["link_spacing"] * v["link_strength"]
        links = 0.9 * depth * pull * (math.sin(angle) + math.cos(angle)) / 1000.0
        if v["link_spacing"] > min(0.75 * depth, 300.0) * (1.0 + 1e-9):
            ctx.warn("wide_links", "Links may stand at most 0.75 of the effective depth or 300 mm apart.")
    capacity = min(masonry + links, most) if links else masonry
    shear = v["load"] * v["opening"] / 2.0
    if shear > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The shear force is above what the beam carries.")
    return {
        "utilization": shear / capacity,
        "capacity": capacity,
        "shear_force": shear,
        "masonry_part": masonry,
        "link_part": links,
        "upper_limit": most,
        "lever_arm": arm,
        "effective_depth": depth,
        "span": span,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced masonry deep beam in shear (EN 1996-1-1)",
        version="1.0.0",
        summary="Shear force at the edge of the support of a reinforced masonry deep beam, and the force that masonry and links carry together.",
        keywords=(
            "deep beam",
            "wall beam",
            "shear reinforcement",
            "links",
            "lever arm",
            "深梁",
            "墙梁",
            "受剪",
            "箍筋",
            "配筋砌体",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "load",
                "Design load on the beam with its own weight.",
                unit="kN/m",
                symbol="q_Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening", "Clear width of the opening.", unit="m", symbol="l_cl", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "height",
                "Height of the masonry that acts as the beam.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("width", "Width of the beam.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            EC_DESIGN_STRENGTH,
            Param(
                "shear_strength",
                "Design shear strength of the masonry.",
                unit="MPa",
                symbol="f_vd",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "link_area",
                "Area of one set of links.",
                unit="mm**2",
                symbol="A_sw",
                required=False,
                default=0.0,
                default_reason="no links",
                hard_min=0.0,
            ),
            Param(
                "link_spacing",
                "Distance of the links along the beam.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "link_strength",
                "Design strength of the links.",
                unit="MPa",
                symbol="f_ywd",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "link_angle",
                "Angle of the links to the axis of the beam.",
                unit="deg",
                symbol="α",
                required=False,
                default=90.0,
                default_reason="upright links",
                hard_max=90.0,
                hard_min=45.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Shear force that the beam carries.", "kN", "V_Rd"),
            Output("shear_force", "Design shear force at the edge of the support.", "kN", "V_Ed"),
            Output("masonry_part", "Part of the masonry.", "kN", "V_Rd1"),
            Output("link_part", "Part of the links.", "kN", "V_Rd2"),
            Output("upper_limit", "Largest force with links, for the masonry in compression.", "kN", "V_max"),
            Output("lever_arm", "Lever arm.", "mm", "z"),
            Output("effective_depth", "Effective depth.", "mm", "d"),
            Output("span", "Effective span.", "m", "l_ef"),
        ),
        formulas=(
            "l_ef = 1.15·l_cl",
            "z = min(0.7·l_ef, 0.4·h + 0.2·l_ef), d = 1.3·z",
            "V_Rd1 = f_vd·b·d",
            "V_Rd2 = 0.9·d·A_sw/s·f_ywd·(1 + cot α)·sin α",
            "V_Rd = V_Rd1 + V_Rd2 ≤ 0.25·f_d·b·d",
        ),
        assumptions=(
            "The beam has one span with supports that let it turn, and an even load.",
            "The gain in strength close to the support is left out, on the safe side.",
        ),
        limitations=(
            EC_SCOPE,
            "A load that hangs from the bottom of the beam needs bars that carry it up.",
            "The bending of the beam is checked with mechanical/J-3101.",
        ),
        sources=(
            en1996("6.7.4, 6.7.3", "Shear at the edge of the support with d = 1.3 z, equations 6.37 to 6.41."),
            en1996("5.5.2.3, 8.2.7", "Span and lever arm of deep beams, and the distance of links."),
        ),
        related=(
            "mechanical/J-3101",
            "mechanical/J-3403",
            "mechanical/J-3402",
        ),
        formula=_formula,
    )
)
