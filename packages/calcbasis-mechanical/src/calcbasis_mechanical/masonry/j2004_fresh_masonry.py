"""mechanical/J-2004 — fresh masonry during construction: strength and slenderness (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALIGNED_BLOCK,
    BRICKS,
    LIGHT_BLOCK,
    MORTAR_FACTOR,
    SCOPE,
    buckling,
    gb50003,
    look_up,
    overloaded,
    scope_error,
)

CALC_ID = "mechanical/J-2004"


_TABLES = {
    "fired_brick": (BRICKS["fired_solid"], 1.0),
    "concrete_brick": (BRICKS["concrete_brick"], 1.1),
    "autoclaved_brick": (BRICKS["autoclaved_brick"], 1.2),
    "aligned_block": (ALIGNED_BLOCK, 1.1),
    "light_block": (LIGHT_BLOCK, 1.1),
}


def _formula(v, ctx):
    h, b, column = v["height"], v["width"], v["member"] == "column"
    if v["eccentricity"] > 0.3 * h * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the eccentricity is above 0.3·h.", "Bring the load closer to the axis.")
    table, correction = _TABLES[v["masonry"]]
    adjustment, area = 1.1, b * h / 1e6
    if column:
        adjustment *= min(area + 0.7, 1.0) * (0.7 if v["masonry"] == "aligned_block" else 1.0)
    strength = adjustment * look_up(CALC_ID, table, v["unit_grade"], "fresh")
    slender, most = 1000.0 * v["effective_height"] / h, 11.0 if column else 14.0
    factor, _ = buckling(correction * slender, v["eccentricity"] / h, MORTAR_FACTOR["fresh"])
    capacity = factor * strength * area * 1000.0
    if slender > most * (1.0 + 1e-9):
        ctx.warn("too_slender", "The fresh masonry is too slender: support it, or build it in lower lifts.")
    return {
        "capacity": capacity,
        "utilization": overloaded(v, ctx, capacity),
        "strength": strength,
        "factor": factor,
        "slenderness": slender,
        "permitted_slenderness": most,
        "adjustment": adjustment,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fresh masonry during construction: strength and slenderness (GB 50003)",
        version="1.0.0",
        summary="Load that a new masonry wall or column carries before its mortar has hardened, and its permitted height to thickness ratio.",
        keywords=(
            "fresh masonry",
            "green masonry",
            "construction stage",
            "mortar not hardened",
            "winter construction",
            "施工阶段",
            "砂浆未硬化",
            "新砌砌体",
            "砂浆强度为零",
            "冬期施工",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param(
                "force",
                "Design axial force during construction with the weight of the masonry.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity",
                "Eccentricity of the force along the side h.",
                unit="mm",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="load in the axis",
                hard_min=0.0,
            ),
            Param(
                "height",
                "Side h of the section: the thickness of a wall.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Other side of the section: 1000 mm for a strip of wall.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_height",
                "Effective height during construction. For a wall that nothing holds at the top: twice its height.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "member",
                "wall, or column that stands free.",
                kind="choice",
                choices=("wall", "column"),
                required=False,
                default="wall",
                default_reason="most common",
            ),
            Param(
                "masonry",
                "aligned_block: hollow blocks with the holes in line. light_block: blocks of light concrete with several rows of holes.",
                kind="choice",
                choices=("fired_brick", "concrete_brick", "autoclaved_brick", "aligned_block", "light_block"),
            ),
            Param(
                "unit_grade",
                "Strength grade of the units.",
                kind="choice",
                choices=("MU30", "MU25", "MU20", "MU15", "MU10", "MU7.5", "MU5", "MU3.5"),
            ),
        ),
        outputs=(
            Output("capacity", "Load that the fresh masonry carries.", "kN", "N_u"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("strength", "Design strength with its adjustment factors.", "MPa", "f"),
            Output("factor", "Factor for slenderness and eccentricity.", "1", "φ"),
            Output("slenderness", "Height to thickness ratio.", "1", "β"),
            Output("permitted_slenderness", "Permitted height to thickness ratio of fresh masonry.", "1", "β_max"),
            Output("adjustment", "Adjustment factor of the strength.", "1", "γ_a"),
        ),
        formulas=(
            "N ≤ N_u = φ·f·b·h",
            "f = γ_a·f_0, f_0 for mortar without strength",
            "γ_a = 1.1 for a wall, 1.1·(A + 0.7) for a column with A = b·h below 0.3 m²",
            "column of aligned blocks: γ_a also times 0.7",
            "φ = 1/{1 + 12·[e/h + √((1/φ_0 - 1)/12)]²}, φ_0 = 1/(1 + 0.009·(γ_β·H_0/h)²)",
            "β = H_0/h ≤ β_max = 14 for walls, 11 for columns",
        ),
        assumptions=(
            "The mortar has no strength at all yet.",
            "Workmanship is of class B.",
        ),
        limitations=(
            SCOPE,
            "Wind on a free wall is not in it; it often limits the height that may stand without support.",
            "For a column check both directions.",
            "Masonry with salted mortar in winter follows its own rules: from M10 the grade for normal weather may count, below M10 one grade more is needed.",
        ),
        sources=(
            gb50003(
                "3.2.1, 3.2.3, 3.2.4, 5.1.2, 6.1.1, Appendix D",
                "Column for mortar strength 0 of the tables, the factor of 1.1 for construction, α = 0.009, and the permitted ratios of 14 and 11.",
            ),
        ),
        related=(
            "mechanical/J-1001",
            "mechanical/J-1002",
            "mechanical/J-1401",
            "mechanical/J-2001",
        ),
        formula=_formula,
    )
)
