"""mechanical/J-2003 — compression of a masonry pier with a T section (GB 50003)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    MASONRY,
    MORTAR_FACTOR,
    MORTAR_RANGE,
    SCOPE,
    SLENDERNESS_FACTOR,
    STRENGTH,
    buckling,
    gb50003,
    scope_error,
    wrong,
)

CALC_ID = "mechanical/J-2003"


def _formula(v, ctx):
    wide, wall, rib, depth = v["flange_width"], v["wall_thickness"], v["pilaster_width"], v["total_depth"]
    if depth <= wall or wide < rib:
        raise wrong(
            CALC_ID, "this is no T section.", "total_depth must exceed wall_thickness, and flange_width pilaster_width."
        )
    # the T section as two rectangles that share the flat face: a wide thin one and a narrow deep one
    parts = ((wide - rib, wall), (rib, depth))
    area = sum(b * d for b, d in parts)
    flat = sum(b * d**2 / 2.0 for b, d in parts) / area
    second = sum(b * d**3 / 3.0 for b, d in parts) - area * flat**2
    thick = 3.5 * math.sqrt(second / area)
    edge = flat if v["side"] == "flange" else depth - flat
    e = v["eccentricity"]
    if e > 0.6 * edge * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"the eccentricity of {e:.4g} mm is above 0.6·y = {0.6 * edge:.4g} mm.",
            "Use a deeper pilaster, bring the load closer to the centre, or use reinforced masonry.",
        )
    slender = SLENDERNESS_FACTOR[v["masonry"]] * 1000.0 * v["effective_height"] / thick
    factor, axial = buckling(slender, e / thick, MORTAR_FACTOR[v["mortar"]])
    area /= 1e6
    capacity = factor * v["strength"] * area * 1000.0
    used = v["force"] / capacity
    if used > 1.0:
        ctx.warn("overloaded", "The force is above the load that the section carries.")
    if area < 0.3:
        ctx.warn(
            "small_section",
            "The section is below 0.3 m². The strength must contain the factor A + 0.7 (mechanical/J-1001).",
        )
    return {
        "capacity": capacity,
        "utilization": used,
        "factor": factor,
        "axial_factor": axial,
        "slenderness": slender,
        "equivalent_thickness": thick,
        "area": area,
        "flange_distance": flat,
        "pilaster_distance": depth - flat,
        "eccentricity_limit": 0.6 * edge,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compression of a masonry pier with a T section (GB 50003)",
        version="1.0.0",
        summary="Load that a wall pier with a pilaster carries under a central or eccentric force, with the equivalent thickness of the T section and the limit of the eccentricity towards the flange or the pilaster.",
        keywords=(
            "T section",
            "pilaster",
            "wall pier",
            "eccentric compression",
            "masonry pier",
            "equivalent thickness",
            "T形截面",
            "带壁柱墙",
            "墙垛",
            "偏心受压",
            "折算厚度",
            "受压承载力",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "force",
                "Design axial force at the section.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity",
                "Eccentricity of the force from the centre of the T section, from design values.",
                unit="mm",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="load in the centre",
                hard_min=0.0,
            ),
            Param(
                "side",
                "Side of the centre on which the force acts.",
                kind="choice",
                choices=("pilaster", "flange"),
                required=False,
                default="pilaster",
                default_reason="the side on which beams bear",
            ),
            Param(
                "flange_width",
                "Width of the flange, from mechanical/J-1305.",
                unit="mm",
                symbol="b_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall.",
                unit="mm",
                symbol="h_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pilaster_width", "Width of the pilaster.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "total_depth",
                "Depth of the pilaster together with the wall.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_height",
                "Effective height, from mechanical/J-1403.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            STRENGTH,
            MASONRY,
            MORTAR_RANGE,
        ),
        outputs=(
            Output("capacity", "Load that the section carries.", "kN", "N_u"),
            Output("utilization", "Force over the load that the section carries.", "1", "u"),
            Output("factor", "Factor for slenderness and eccentricity.", "1", "φ"),
            Output("axial_factor", "The same without eccentricity.", "1", "φ_0"),
            Output("slenderness", "Slenderness for the factor.", "1", "β"),
            Output("equivalent_thickness", "Equivalent thickness.", "mm", "h_T"),
            Output("area", "Area of the section.", "m**2", "A"),
            Output("flange_distance", "Distance from the centre to the flat face of the wall.", "mm", "y_1"),
            Output("pilaster_distance", "Distance from the centre to the face of the pilaster.", "mm", "y_2"),
            Output("eccentricity_limit", "Largest eccentricity that the code allows on this side.", "mm", "e_max"),
        ),
        formulas=(
            "N ≤ N_u = φ·f·A",
            "β = γ_β·H_0/h_T, h_T = 3.5·i",
            "φ = 1/{1 + 12·[e/h_T + √((1/φ_0 − 1)/12)]²}, φ_0 = 1/(1 + α·β²); φ_0 = 1 for β ≤ 3",
            "e ≤ e_max = 0.6·y, y = y_1 or y_2",
        ),
        assumptions=(
            "The strength contains the factors for small sections, mortar and workmanship.",
            "The pilaster stands in the middle of the flange.",
        ),
        limitations=(
            SCOPE,
            "Bending along the wall is not checked.",
            "The local pressure below beams is not in it (mechanical/J-2102 and J-2103).",
            "For walls of aligned blocks the strength needs the factor 0.85 for T sections (mechanical/J-1002).",
        ),
        sources=(
            gb50003(
                "5.1.1, 5.1.2, 5.1.5, Appendix D.0.1",
                "Eq. 5.1.1, 5.1.2-2 and D.0.1-1 to D.0.1-3 with h_T in place of h, and the limit of the eccentricity.",
            ),
        ),
        related=(
            "mechanical/J-1305",
            "mechanical/J-1402",
            "mechanical/J-2001",
            "mechanical/J-1304",
        ),
        formula=_formula,
    )
)
