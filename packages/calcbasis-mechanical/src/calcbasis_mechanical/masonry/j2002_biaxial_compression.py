"""mechanical/J-2002 — masonry column with eccentricity in two directions (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    MASONRY,
    MORTAR_FACTOR,
    MORTAR_RANGE,
    SCOPE,
    SLENDERNESS_FACTOR,
    STRENGTH,
    gb50003,
    overloaded,
    scope_error,
)

CALC_ID = "mechanical/J-2002"


def _formula(v, ctx):
    b, h = v["width"], v["height"]
    first, second = v["eccentricity_b"] / b, v["eccentricity_h"] / h
    if max(first, second) > 0.25 * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            "an eccentricity is above a quarter of its side, where the tests behind the equation end.",
            "Use a larger section or bring the load closer to the axis.",
        )
    slender = SLENDERNESS_FACTOR[v["masonry"]] * 1000.0 * v["effective_height"] / min(b, h)
    axial = 1.0 if slender <= 3.0 else 1.0 / (1.0 + MORTAR_FACTOR[v["mortar"]] * slender**2)
    extra, total = ((1.0 / axial - 1.0) / 12.0) ** 0.5, first + second
    along_b, along_h = (extra * first / total, extra * second / total) if total > 0.0 else (extra, 0.0)
    factor = 1.0 / (1.0 + 12.0 * ((first + along_b) ** 2 + (second + along_h) ** 2))
    area = b * h / 1e6
    capacity = factor * v["strength"] * area * 1000.0
    if area < 0.3:
        ctx.warn(
            "small_section",
            "The section is below 0.3 m². The strength must contain the factor A + 0.7 (mechanical/J-1001).",
        )
    return {
        "capacity": capacity,
        "utilization": overloaded(v, ctx, capacity),
        "factor": factor,
        "axial_factor": axial,
        "extra_b": along_b * b,
        "extra_h": along_h * h,
        "slenderness": slender,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Masonry column with eccentricity in two directions (GB 50003)",
        version="1.0.0",
        summary="Load that a plain masonry column of rectangular section carries when the force is off the axis in both directions.",
        keywords=(
            "biaxial eccentricity",
            "two-way eccentric load",
            "corner column",
            "brick column",
            "双向偏心受压",
            "双向偏心",
            "影响系数",
            "砖柱",
            "masonry",
            "GB 50003",
            "砌体结构",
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
                "eccentricity_b",
                "Eccentricity along the side b, from design values.",
                unit="mm",
                symbol="e_b",
                hard_min=0.0,
            ),
            Param(
                "eccentricity_h",
                "Eccentricity along the side h, from design values.",
                unit="mm",
                symbol="e_h",
                hard_min=0.0,
            ),
            Param("width", "Side b of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("height", "Side h of the section.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "effective_height",
                "Effective height, the larger one if the two directions differ (mechanical/J-1403).",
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
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("factor", "Factor for slenderness and eccentricity.", "1", "φ"),
            Output("axial_factor", "The same without eccentricity.", "1", "φ_0"),
            Output("extra_b", "Additional eccentricity along b.", "mm", "e_ib"),
            Output("extra_h", "Additional eccentricity along h.", "mm", "e_ih"),
            Output("slenderness", "Slenderness for the factor.", "1", "β"),
        ),
        formulas=(
            "N ≤ N_u = φ·f·b·h",
            "φ = 1/{1 + 12·[((e_b + e_ib)/b)² + ((e_h + e_ih)/h)²]}",
            "e_ib = b/√12·√(1/φ_0 - 1)·(e_b/b)/(e_b/b + e_h/h)",
            "e_ih = h/√12·√(1/φ_0 - 1)·(e_h/h)/(e_b/b + e_h/h)",
            "φ_0 = 1/(1 + α·β²), 1 for β ≤ 3; β = γ_β·H_0/min(b, h)",
            "e_b ≤ 0.25·b, e_h ≤ 0.25·h",
        ),
        assumptions=(
            "The strength contains the factors for small sections, mortar and workmanship.",
            "The slenderness of the more slender direction is used for both, which is on the safe side.",
            "Without any eccentricity the result is that for central load.",
        ),
        limitations=(
            SCOPE,
            "Holds for plain masonry of rectangular section.",
            "The code lets you treat the load as eccentric in one direction only when the smaller ratio e/h is at most 5 % of the larger one. The equation is used here in every case.",
            "Tests showed horizontal cracks early when both eccentricities went beyond the limits.",
        ),
        sources=(
            gb50003(
                "5.1.1, 5.1.2, 5.1.5, Appendix D.0.3",
                "Equations D.0.3-1 to D.0.3-3 and the limits of the eccentricities.",
            ),
        ),
        related=(
            "mechanical/J-1001",
            "mechanical/J-1403",
            "mechanical/J-2001",
            "mechanical/J-2003",
        ),
        formula=_formula,
    )
)
