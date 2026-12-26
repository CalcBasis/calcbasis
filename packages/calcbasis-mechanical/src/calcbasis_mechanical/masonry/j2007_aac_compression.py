"""mechanical/J-2007 — compression of a wall of autoclaved aerated concrete blocks (JGJ/T 17)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import buckling, jgj17, overloaded, scope_error

CALC_ID = "mechanical/J-2007"


def _formula(v, ctx):
    depth, width, off = v["depth"], v["width"], v["eccentricity"] / v["depth"]
    if off > 0.25 * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"e/h = {off:.3g} is above 0.25, the limit of 5.3.8.",
            "Move the load inward or use a thicker wall.",
        )
    joint = 1.1 if v["joints"] == "thick" else 1.0
    slender = joint * 1000.0 * v["effective_height"] / depth
    other = None
    if width < depth * (1.0 - 1e-9):
        height = v["effective_height"] if v["other_effective_height"] is None else v["other_effective_height"]
        other = joint * 1000.0 * height / width
    if max(slender, other or 0.0) > 26.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the slenderness is above 26, where the table ends.", "Use a thicker wall.")
    factor = buckling(slender, off, 0.0015)[0]
    thin = min(1.0, 1.0 - 0.9 * (2.0 * off - 0.4)) if depth < 200.0 * (1.0 - 1e-9) else 1.0
    full = 0.75 * v["strength"] * width * depth / 1000.0
    out = {
        "capacity": factor * thin * full,
        "factor": factor,
        "thin_wall_factor": thin,
        "slenderness": slender,
        "eccentricity_ratio": off,
    }
    least = out["capacity"]
    if other is not None:
        out["other_capacity"] = buckling(other, 0.0, 0.0015)[0] * full
        least = min(least, out["other_capacity"])
    out["utilization"] = overloaded(v, ctx, least)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compression of a wall of autoclaved aerated concrete blocks (JGJ/T 17)",
        version="1.0.0",
        summary="Load that a load-bearing wall or pier of aerated concrete blocks carries with its slenderness and the eccentricity of the load.",
        keywords=(
            "autoclaved aerated concrete",
            "AAC block wall",
            "compression",
            "eccentric load",
            "slenderness",
            "蒸压加气混凝土",
            "加气混凝土砌块",
            "受压承载力",
            "JGJ/T 17",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param("force", "Design axial force.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "depth",
                "Side h of the section in the direction of the eccentricity, the thickness of a wall.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "The other side b of the section, the length of a wall.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity", "Eccentricity of the design load from the middle.", unit="mm", symbol="e", hard_min=0.0
            ),
            Param(
                "effective_height",
                "Effective height (mechanical/J-1403).",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "other_effective_height",
                "Effective height for buckling across b, for a pier with b smaller than h.",
                unit="m",
                symbol="H_0b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength",
                "Design compressive strength of the masonry, JGJ/T 17, 3.3.2.",
                unit="MPa",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joints",
                "thick: joints over 3 mm. thin: joints up to 3 mm in thin-bed mortar.",
                kind="choice",
                choices=("thick", "thin"),
                required=False,
                default="thick",
                default_reason="ordinary mortar",
            ),
        ),
        outputs=(
            Output("capacity", "Load that the section carries with its eccentricity.", "kN", "N_u"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("factor", "Factor of Appendix E for slenderness and eccentricity.", "1", "φ"),
            Output("thin_wall_factor", "Factor for walls thinner than 200 mm.", "1", "η"),
            Output("slenderness", "Slenderness ratio.", "1", "β"),
            Output("eccentricity_ratio", "Eccentricity over the depth.", "1", "e/h"),
            Output("other_capacity", "Load that the section carries across its smaller side b.", "kN", "N_ub"),
        ),
        formulas=(
            "N ≤ N_u = 0.75·φ·η·f·b·h",
            "β = γ_β·H_0/h, γ_β = 1.1 (thick joints), 1.0 (thin joints)",
            "φ = 1/{1 + 12·[e/h + √((1/φ_0 - 1)/12)]²}, φ_0 = 1/(1 + 0.0015·β²)",
            "h < 200 mm: η = 1 - 0.9·(2·e/h - 0.4) ≤ 1, else η = 1",
            "e ≤ 0.25·h",
        ),
        assumptions=(
            "The mortar is at least M5 or Ma5, which the table of the standard asks for.",
            "The factor 0.75 covers the lower strength of large walls against test pieces; the standard gives it without a name.",
        ),
        limitations=(
            "Follows JGJ/T 17-2020. The strength must already hold the reductions of GB 50003, 3.2.3.",
            "The table of Appendix E is the formula of GB 50003, Appendix D. In its column e/h = 0.075 the values for β = 14 and 16 are printed the wrong way round, 0.51 and 0.66; the formula is used here.",
            "Local pressure below beams is a check of its own.",
            "Shear walls in earthquakes are not covered.",
        ),
        sources=(
            jgj17("5.3.7, 5.3.8, Appendix E", "Equations 5.3.7-1 to 5.3.7-3 and 5.3.8, and the table of factors."),
        ),
        related=(
            "mechanical/J-1403",
            "mechanical/J-2001",
            "mechanical/J-2303",
        ),
        formula=_formula,
    )
)
