"""mechanical/R-8501 — Beam strengthened with new concrete and bars on the tension side: bending (GB 50367)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    STEEL,
)
from ._strengthen import (
    CRUSH,
    OLD_CONCRETE,
    OLD_STEEL,
    SCOPE_STRENGTHEN,
    STEEL_MODULUS,
    gb50367,
    old_limit,
    old_strength,
    root,
)

CALC_ID = "mechanical/R-8501"


def _formula(v, ctx):
    b, h01, h0, top = v["width"], v["old_effective_depth"], v["effective_depth"], v["top_bar_edge"]
    if h0 < h01 or top >= h01:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must not be below old_effective_depth, nor top_bar_edge above it.",
            hint="Measure all three from the compression face.",
        )
    stress, fy0 = v["old_concrete_strength"], v["old_steel_strength"]
    _, fy, modulus = STEEL[v["steel"]]
    old, new = v["old_bars"], v["new_bars"]
    push = fy0 * v["top_bars"]
    old_strain = v["first_moment"] * 1e6 / (0.85 * h01 * old * STEEL_MODULUS)
    new_strain = (1.6 * h0 / h01 - 0.6) * old_strain
    limit = 0.8 / (1.0 + 0.9 * fy / (CRUSH * modulus) + new_strain / CRUSH)

    def old_stress(x):
        return min((0.8 * h01 / x - 1.0) * CRUSH * STEEL_MODULUS, fy0)

    x = root(lambda x: stress * b * x + push - 0.9 * fy * new - old_stress(x) * old, 1e-6 * h0, 2.0 * h0)
    if x > limit * h0:
        x = limit * h0
        ctx.warn("much_steel", "The section has more steel than it can use. Its strength is taken at the limit depth.")
    if push > 0.0 and x < 2.0 * top:
        strength = 0.9 * fy * new * (h0 - top) + old_stress(2.0 * top) * old * (h01 - top)
    else:
        strength = stress * b * x * (h0 - x / 2.0) + push * (h0 - top) - old_stress(x) * old * (h0 - h01)
    strength /= 1e6
    before = old_strength(b, h01, top, stress, fy0 * old, push, old_limit(fy0)) / 1e6
    use = 100.0 * v["moment"] / strength
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("too_weak", "The strengthened section is still too weak. Add bars or make the new layer deeper.")
    if v["first_moment"] > before * (1.0 + 1e-9):
        ctx.warn(
            "old_overloaded",
            "The moment during the work is above the strength of the old section. Take load off first.",
        )
    return {
        "utilization": use,
        "strength": strength,
        "old_strength": before,
        "gain": 100.0 * (strength / before - 1.0),
        "depth": x,
        "limit_ratio": limit,
        "old_bar_stress": old_stress(max(x, 2.0 * top) if push > 0.0 else x),
        "first_strain": 1000.0 * old_strain,
        "new_strain": 1000.0 * new_strain,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam strengthened with new concrete and bars on the tension side: bending (GB 50367)",
        version="1.0.0",
        summary="Bending strength of a rectangular beam or slab that gets a new layer of reinforced concrete on the tension side, with the strain that the old bars already carry, to GB 50367.",
        keywords=(
            "strengthening",
            "section enlargement",
            "concrete jacketing",
            "beam",
            "bending strength",
            "retrofit",
            "GB 50367",
            "增大截面加固",
            "加大截面",
            "受弯",
            "加固",
            "新增钢筋",
        ),
        inputs=(
            positive("moment", "Design moment after the work.", "kN*m", "M"),
            not_negative(
                "first_moment", "Moment that acts while the new layer is built, characteristic value.", "kN*m", "M_0k"
            ),
            positive("width", "Width of the section.", "mm", "b"),
            positive("old_effective_depth", "Depth from the compression face to the old bars.", "mm", "h_01"),
            positive("effective_depth", "Depth from the compression face to the new bars.", "mm", "h_0"),
            OLD_CONCRETE,
            positive("old_bars", "Old tension bars.", "mm**2", "A_s0"),
            OLD_STEEL,
            Param(
                "top_bars",
                "Old compression bars.",
                unit="mm**2",
                symbol="A_s2",
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
            ),
            Param(
                "top_bar_edge",
                "Distance from the compression face to these bars.",
                unit="mm",
                symbol="a_2",
                default=40.0,
                default_reason="usual cover",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("new_bars", "New tension bars.", "mm**2", "A_s"),
            Param(
                "steel",
                "Grade of the new bars.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="usual grade",
            ),
        ),
        outputs=(
            Output("utilization", "Design moment against the strength.", "percent", "η"),
            Output("strength", "Bending strength after the work.", "kN*m", "M_u"),
            Output("old_strength", "Bending strength before the work.", "kN*m", "M_u0"),
            Output("gain", "Gain in strength.", "percent", "g"),
            Output("depth", "Depth of the stress block.", "mm", "x"),
            Output("limit_ratio", "Largest depth of the stress block over h_0.", "1", "ξ_b"),
            Output("old_bar_stress", "Stress in the old bars at failure.", "MPa", "σ_s0"),
            Output("first_strain", "Strain in the old bars during the work, in thousandths.", "1", "ε_s0"),
            Output("new_strain", "Strain that the new bars miss, in thousandths.", "1", "ε_s1"),
        ),
        formulas=(
            "f_c0·b·x = σ_s0·A_s0 + 0.9·f_y·A_s − f_y0·A_s2",
            "M_u = 0.9·f_y·A_s·(h_0 − x/2) + σ_s0·A_s0·(h_01 − x/2) + f_y0·A_s2·(x/2 − a_2)",
            "σ_s0 = (0.8·h_01/x − 1)·0.0033·E_s0 ≤ f_y0",
            "ξ_b = 0.8/(1 + 0.9·f_y/(0.0033·E_s) + ε_s1/0.0033), x ≤ ξ_b·h_0",
            "ε_s1 = (1.6·h_0/h_01 − 0.6)·ε_s0, ε_s0 = M_0k/(0.85·h_01·A_s0·E_s0)",
        ),
        assumptions=(
            "Old and new concrete act together. The faces are roughened and bonded (5.5.2).",
            "With x < 2·a_2 the moments are taken about the compression bars.",
            "The old bars have E_s0 = 200000 MPa.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            "The section is a rectangle. A tee section needs the rules of 5.2.6.",
            "The new layer must be at least 40 mm thick on slabs and 60 mm on beams, 50 mm if sprayed (5.5.3).",
            "Shear is a separate check (5.3).",
        ),
        sources=(gb50367("5.2.3 to 5.2.5", "Bending strength, limit depth and stress in the old bars."),),
        related=(
            "mechanical/R-8601",
            "mechanical/R-8606",
            "mechanical/R-2001",
        ),
        formula=_formula,
    )
)
