"""mechanical/J-8301 — cross-laminated timber in bending (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, LAYERS, PANEL_WIDTH, cross_laminated, gb50005

CALC_ID = "mechanical/J-8301"


def _formula(v, ctx):
    depth, stiffness, along = cross_laminated(CALC_ID, v)
    stiffness *= v["width"]
    factor = min(1.0 + 0.025 * v["boards"], 1.2)
    per_moment = along[0][0] * depth / (2.0 * stiffness)
    stress = 1e6 * v["moment"] * per_moment
    strength = factor * v["bending_strength"]
    if v["span"] is not None and 1000.0 * v["span"] <= 10.0 * depth:
        ctx.warn("short_span", "The check is for spans above 10 depths. Shear between the layers counts here.")
    if stress > strength * (1.0 + 1e-9):
        ctx.warn("overloaded", "The outer layer is overstressed.")
    return {
        "utilization": stress / strength,
        "stiffness": stiffness / 1e9,
        "stress": stress,
        "board_factor": factor,
        "capacity": strength / per_moment / 1e6,
        "panel_depth": depth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cross-laminated timber in bending (GB 50005)",
        version="1.0.0",
        summary="Effective bending stiffness of a cross-laminated panel from its layers along the span, and the bending check of its outer layer.",
        keywords=(
            "effective stiffness",
            "bending",
            "panel",
            "layup",
            "有效抗弯刚度",
            "受弯",
            "层板",
            "组合系数",
            "GB 50005",
            "cross-laminated timber",
            "CLT",
            "timber",
            "正交胶合木",
            "木结构",
        ),
        inputs=(
            LAYERS,
            PANEL_WIDTH,
            Param("moment", "Design moment on this width.", unit="kN*m", symbol="M", hard_min=0.0),
            Param(
                "bending_strength",
                "Design bending strength of the outer layer, from its wood and grade, without the factor for boards side by side.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "boards",
                "Boards side by side in the outer layer over this width.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="the safe value",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "span",
                "Span of the panel. Brings the check of the slenderness.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("stiffness", "Effective bending stiffness.", "kN*m**2", "EI"),
            Output("stress", "Bending stress in the outer layer.", "MPa", "σ_m"),
            Output("board_factor", "Factor for boards side by side.", "1", "k_c"),
            Output("capacity", "Design moment capacity.", "kN*m", "M_u"),
            Output("panel_depth", "Depth of the panel.", "mm", "h"),
        ),
        formulas=(
            "EI = Σ(E_i·I_i + E_i·A_i·e_i²), layers along the span only",
            "I_i = b·t_i³/12, A_i = b·t_i",
            "σ_m = M·E_l·h/(2·EI) ≤ k_c·f_m",
            "k_c = 1 + 0.025·n ≤ 1.2",
        ),
        assumptions=(
            "Sections stay plane and the cross layers carry no stress along the span.",
            "The layup is symmetrical.",
        ),
        limitations=(
            GB_SCOPE,
            "The slip in the cross layers is left out, so the stiffness is too high for short spans.",
            "Bending across the main direction needs the layers of that direction: enter the panel without its outer layers.",
        ),
        sources=(gb50005("G.0.1 to G.0.4", "Equations G.0.1, G.0.3-1 to G.0.3-3 and G.0.4."),),
        related=(
            "mechanical/J-8302",
            "mechanical/J-8303",
            "mechanical/J-9001",
        ),
        formula=_formula,
    )
)
