"""mechanical/L-6207 — orthogonal combination of seismic effects, ASCE 7-02 9.5.2.5.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6207"


def _formula(v, ctx):
    warn_edition(ctx)
    x, y = v["effect_x"], v["effect_y"]
    first, second = x + 0.3 * y, 0.3 * x + y
    category = v["design_category"]
    needed = category not in ("A", "B") and v["nonparallel_system"] == "yes"
    if category in ("D", "E", "F") and v["shared_member"] == "yes":
        if v["axial_strength"] is None:
            needed = True
            ctx.warn("axial_ratio_unknown", "No axial design strength given: the combination is applied to be safe.")
        else:
            needed = needed or max(x, y) >= 0.2 * v["axial_strength"] * (1.0 - 1e-9)
    if not needed:
        ctx.warn("combination_not_required", "The two directions may be applied separately.")
    return {
        "design_effect": max(first, second) if needed else max(x, y),
        "combined_effect": max(first, second),
        "effect_x_governs": first,
        "effect_y_governs": second,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Orthogonal combination of seismic effects, 100 % plus 30 % (ASCE 7-02)",
        version="1.0.0",
        summary="Seismic effect in a column or wall from two horizontal directions by the 100 % plus 30 % rule of ASCE 7-02, with a check of when the combination is required.",
        keywords=(
            "ASCE 7-02",
            "orthogonal combination",
            "100 percent plus 30 percent",
            "100/30 rule",
            "bidirectional seismic",
            "corner column seismic",
            "美标地震",
            "双向地震组合",
            "正交方向组合",
        ),
        inputs=(
            Param(
                "effect_x",
                "Axial force from seismic forces in direction x, without sign.",
                unit="kN",
                symbol="E_x",
                hard_min=0.0,
            ),
            Param(
                "effect_y",
                "Axial force from seismic forces in direction y, without sign.",
                unit="kN",
                symbol="E_y",
                hard_min=0.0,
            ),
            Param(
                "design_category",
                "Seismic design category (mechanical/L-6008).",
                kind="choice",
                choices=("A", "B", "C", "D", "E", "F"),
            ),
            Param(
                "nonparallel_system",
                "Plan irregularity type 5, nonparallel systems.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Parallel systems.",
            ),
            Param(
                "shared_member",
                "Column or wall that is part of two or more intersecting seismic systems.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Member of one system.",
            ),
            Param(
                "axial_strength",
                "Axial design strength of the member.",
                unit="kN",
                symbol="φP_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("design_effect", "Effect to design for.", "kN", "E"),
            Output("combined_effect", "Larger of the two combinations.", "kN", "E_100/30"),
            Output("effect_x_governs", "100 % of x with 30 % of y.", "kN", "E_1"),
            Output("effect_y_governs", "30 % of x with 100 % of y.", "kN", "E_2"),
        ),
        formulas=(
            "E_1 = E_x + 0.3 E_y, E_2 = 0.3 E_x + E_y",
            "needed in C to F for nonparallel systems, and in D to F for shared members with E ≥ 0.2 φP_n",
        ),
        assumptions=("The effects are axial forces here; the rule holds for all components and their foundations.",),
        limitations=(
            "Combine the result with gravity load and the vertical seismic effect (mechanical/L-6201).",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(asce7_02("9.5.2.5.2.1 to 9.5.2.5.2.3", "Direction of loading and the 100 % plus 30 % rule."),),
        related=(
            "mechanical/L-6201",
            "mechanical/L-6204",
        ),
        formula=_formula,
    )
)
