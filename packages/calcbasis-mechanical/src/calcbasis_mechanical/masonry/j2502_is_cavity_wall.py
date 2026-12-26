"""mechanical/J-2502 — cavity walls and faced walls under vertical load (IS 1905)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    IS_MORTAR,
    IS_SCOPE,
    IS_STONE,
    IS_UNIT_SHAPE,
    IS_UNIT_STRENGTH,
    is1905,
    is_area_factor,
    is_basic_stress,
    is_shape_factor,
    is_stress_reduction,
    scope_error,
)

CALC_ID = "mechanical/J-2502"


def _way(height: float, thickness: float, shift: float) -> tuple[float, float, float] | None:
    """Reduction factor with the bending part, slenderness and effective thickness; None outside of Table 9."""
    slender, ratio = height / thickness, shift / thickness
    if slender > 27.0 or ratio > 1.0 / 6.0 + 1e-9:
        return None
    factor = is_stress_reduction(CALC_ID, slender, ratio)
    return factor, slender, thickness


def _formula(v, ctx):
    inner, outer, shift = v["inner_thickness"], v["outer_thickness"], v["eccentricity"]
    height, both = 1000.0 * v["effective_height"], inner + outer
    if v["wall"] != "faced" and min(inner, outer) < 75.0:
        raise scope_error(CALC_ID, "each leaf of a cavity wall needs at least 75 mm.", "Use thicker leaves.")
    if v["wall"] == "faced":
        area, ways = both, [_way(height, both, shift)]
    elif v["wall"] == "both_leaves":
        area, ways = both, [_way(height, 2.0 / 3.0 * both, shift)]
    else:
        # distance of the middle of the inner leaf from the centre of gravity of both leaves
        offset = outer * (both / 2.0 + v["cavity"]) / both
        area, ways = inner, [_way(height, inner, shift), _way(height, 2.0 / 3.0 * both, offset + shift)]
    found = [way for way in ways if way is not None]
    if not found:
        raise scope_error(
            CALC_ID,
            "the wall is too slender, or the load acts more than a sixth of the thickness off centre.",
            "Use thicker leaves, a lower wall, or bring the load closer to the centre.",
        )
    factor, slender, thickness = max(found)
    basic = is_basic_stress(CALC_ID, v) * is_shape_factor(v["unit_strength"], v["unit_shape"])
    basic *= is_area_factor(v["length"] * area / 1000.0) if v["length"] * area < 200.0 else 1.0
    ratio = shift / (inner if v["wall"] == "inner_leaf" else thickness)
    allowed = basic * factor * (1.25 / (1.0 + 6.0 * ratio) if ratio > 1.0 / 24.0 + 1e-9 else 1.0)
    stress = v["load"] / area
    if stress > allowed * (1.0 + 1e-9):
        ctx.warn("overloaded", "The load is above the permissible load.")
    return {
        "utilization": stress / allowed,
        "capacity": allowed * area,
        "stress": stress,
        "permissible_stress": allowed,
        "effective_thickness": thickness,
        "slenderness": slender,
        "reduction": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cavity walls and faced walls under vertical load (IS 1905)",
        version="1.0.0",
        summary="Permissible load of a cavity wall that is loaded on both leaves or on one, and of a wall with a bonded facing of another material.",
        keywords=(
            "cavity wall",
            "faced wall",
            "two leaves",
            "effective thickness",
            "loaded leaf",
            "空心墙",
            "夹心墙",
            "贴面墙",
            "有效厚度",
            "IS 1905",
            "Indian Standard",
            "印度标准砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "wall",
                "both_leaves: cavity wall, load on both leaves. inner_leaf: cavity wall, load on the inner leaf only. faced: solid wall of two materials that are bonded together.",
                kind="choice",
                choices=("both_leaves", "inner_leaf", "faced"),
            ),
            Param(
                "load",
                "Vertical load per metre of wall, without load factor.",
                unit="kN/m",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_thickness",
                "Thickness of the inner leaf, or of the backing of a faced wall.",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outer_thickness",
                "Thickness of the outer leaf, or of the facing.",
                unit="mm",
                symbol="t_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cavity",
                "Width of the cavity, for a cavity wall.",
                unit="mm",
                symbol="c",
                required=False,
                default=50.0,
                default_reason="common cavity",
                hard_min=0.0,
            ),
            Param(
                "effective_height",
                "Effective height of the wall, or its effective length if that is less.",
                unit="m",
                symbol="h_ef",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity",
                "Distance of the load from the centre of gravity of the loaded part: both leaves, the inner leaf or the faced wall.",
                unit="mm",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="load at the centre",
                hard_min=0.0,
            ),
            Param(
                "length",
                "Length of the wall between openings.",
                unit="m",
                symbol="b",
                required=False,
                default=1.0,
                default_reason="no reduction for a small section",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            IS_MORTAR,
            IS_UNIT_STRENGTH,
            IS_UNIT_SHAPE,
            IS_STONE,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Permissible load per metre of wall.", "kN/m", "w_a"),
            Output("stress", "Mean stress in the loaded part.", "MPa", "f"),
            Output("permissible_stress", "Permissible mean stress.", "MPa", "F_c"),
            Output("effective_thickness", "Effective thickness that governs.", "mm", "t_ef"),
            Output("slenderness", "Slenderness ratio that governs.", "1", "SR"),
            Output("reduction", "Stress reduction factor that governs.", "1", "k_s"),
        ),
        formulas=(
            "w_a = F_c·A, A = t_1 + t_2 or t_1 alone",
            "cavity: t_ef = 2/3·(t_1 + t_2), faced: t_ef = t_1 + t_2",
            "F_c = f_b·k_s·k_a·k_p for e ≤ t_ef/24",
            "F_c = 1.25·f_b·k_s·k_a·k_p/(1 + 6·e/t_ef) above",
        ),
        assumptions=(
            "The code does not say which thickness the eccentricity is compared with in a cavity wall. The effective thickness is used here, which is on the safe side.",
            "For a load on the inner leaf the better of the two methods of the code counts: the leaf alone, or the whole wall with the load off its centre.",
            "Leaves without piers. The strength of a faced wall is that of the weaker of its two materials.",
        ),
        limitations=(
            IS_SCOPE,
            "Loads more than a sixth of the thickness off centre are left out.",
            "An outer leaf of half a brick must rest on a support at every third storey or every 10 m of height, and at every 10 m of length.",
            "A veneer that is only tied to the wall does not count: use mechanical/J-2501 for the backing alone.",
        ),
        sources=(
            is1905("5.5.1.1 to 5.5.1.4, 4.5.4, 4.5.5", "Cavity walls, faced walls and their effective thickness."),
            is1905("5.4.1, Tables 8 to 10", "Basic stress and its factors."),
        ),
        related=(
            "mechanical/J-1108",
            "mechanical/J-1309",
            "mechanical/J-2501",
        ),
        formula=_formula,
    )
)
