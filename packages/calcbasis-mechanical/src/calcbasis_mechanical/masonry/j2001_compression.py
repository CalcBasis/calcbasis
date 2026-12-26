"""mechanical/J-2001 — compression of masonry walls and columns (GB 50003)."""

from __future__ import annotations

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
)

CALC_ID = "mechanical/J-2001"


def _formula(v, ctx):
    h, b, e = v["height"], v["width"], v["eccentricity"]
    if e > 0.3 * h * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"the eccentricity of {e:.4g} mm is above 0.6·y = {0.3 * h:.4g} mm.",
            "Use a deeper section, bring the load closer to the axis, or use reinforced masonry.",
        )
    correction, alpha = SLENDERNESS_FACTOR[v["masonry"]], MORTAR_FACTOR[v["mortar"]]
    area = b * h / 1e6
    slender = correction * 1000.0 * v["effective_height"] / h
    factor, axial = buckling(slender, e / h, alpha)
    full = v["strength"] * area * 1000.0
    capacity = factor * full
    out = {
        "capacity": capacity,
        "factor": factor,
        "axial_factor": axial,
        "slenderness": slender,
        "relative_eccentricity": e / h,
        "area": area,
    }
    least = capacity
    if v["other_effective_height"] is not None:
        other, _ = buckling(correction * 1000.0 * v["other_effective_height"] / b, 0.0, alpha)
        out["other_factor"], out["other_capacity"] = other, other * full
        least = min(capacity, other * full)
    out["utilization"] = v["force"] / least
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The force is above the load that the section carries.")
    if area < 0.3:
        ctx.warn(
            "small_section",
            "The section is below 0.3 m². The strength must contain the factor A + 0.7 (mechanical/J-1001).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compression of masonry walls and columns (GB 50003)",
        version="1.0.0",
        summary="Load that a plain masonry wall or column of rectangular section carries, with the factor φ for its slenderness and the eccentricity of the load, and the check in the other direction.",
        keywords=(
            "masonry compression",
            "eccentric load",
            "slenderness",
            "buckling factor",
            "bearing wall",
            "brick column",
            "受压承载力",
            "影响系数",
            "偏心受压",
            "轴心受压",
            "砖柱",
            "承重墙",
            "高厚比β",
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
                "Eccentricity of the force from design values, along the side h.",
                unit="mm",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="load in the axis",
                hard_min=0.0,
            ),
            Param(
                "height",
                "Side h of the section in the direction of the eccentricity: the thickness of a wall.",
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
                "Effective height for bending along h, from mechanical/J-1403.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "other_effective_height",
                "Effective height for bending along b. Give it for columns; without it the other direction is not checked.",
                unit="m",
                symbol="H_0b",
                required=False,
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
            Output("relative_eccentricity", "Eccentricity over the side h.", "1", "r_e"),
            Output("area", "Area of the section.", "m**2", "A"),
            Output("other_factor", "Factor in the other direction, without eccentricity.", "1", "φ_b"),
            Output("other_capacity", "Load that the section carries in the other direction.", "kN", "N_ub"),
        ),
        formulas=(
            "N ≤ N_u = φ·f·A",
            "β = γ_β·H_0/h",
            "φ = 1/{1 + 12·[e/h + √((1/φ_0 − 1)/12)]²}, φ_0 = 1/(1 + α·β²); φ_0 = 1 for β ≤ 3",
            "α = 0.0015 for M5 and more, 0.002 for M2.5, 0.009 for fresh mortar",
            "γ_β = 1.0 fired brick and grouted block, 1.1 concrete brick or block, 1.2 autoclaved brick and fine stone, 1.5 rough stone",
            "e ≤ 0.6·y = 0.3·h",
        ),
        assumptions=(
            "The strength contains the factors for small sections, mortar and workmanship.",
            "Buckling and eccentricity act in the same direction. The other direction is checked as a central load.",
        ),
        limitations=(
            SCOPE,
            "Holds for rectangular sections with eccentricity in one direction. For T sections see mechanical/J-2003.",
            "Add the own weight of the wall for the section at its foot.",
            "The permitted ratio of height to thickness is a check of its own (mechanical/J-1401).",
            "The local pressure below beams is not in it (mechanical/J-2102).",
        ),
        sources=(
            gb50003(
                "5.1.1, 5.1.2, 5.1.5, Appendix D.0.1",
                "Eq. 5.1.1, 5.1.2-1 and D.0.1-1 to D.0.1-3, Table 5.1.2, and the limit of the eccentricity.",
            ),
        ),
        related=(
            "mechanical/J-1001",
            "mechanical/J-1002",
            "mechanical/J-1401",
            "mechanical/J-1403",
            "mechanical/J-2003",
            "mechanical/J-2102",
        ),
        formula=_formula,
    )
)
