"""mechanical/R-4705 — Added moments of a slender column (IS 456)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    BAR_STRENGTH,
    CUBE_STRENGTH,
    SCOPE_IS,
    check_range,
    is456,
    sp16,
)

CALC_ID = "mechanical/R-4705"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("is456", f, fy, CALC_ID)
    h, b, load = v["height"], v["width"], v["axial_force"] * 1e3
    area, steel, braced = b * h, v["steel_area"], v["sway"] == "no"
    if steel >= area:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: steel_area must be below the area of the section.",
            hint="Give the area of all long bars.",
        )
    squash = 0.45 * f * (area - steel) + 0.75 * fy * steel
    if load >= squash:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is above the strength of {squash / 1e3:.4g} kN.",
            hint="Use a larger section, stronger concrete or more steel.",
        )
    result = {"axial_strength": squash / 1e3}
    for name, size in (("x", h), ("y", b)):
        slim = v[f"effective_length_{name}"] * 1e3 / size
        if slim > 60.0 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the effective length is above 60 times the size of the column.",
                hint="Use a larger section or hold the column better.",
            )
        balanced = v[f"balanced_force_{name}"]
        reduction = 1.0
        if balanced is not None:
            if balanced * 1e3 >= squash:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: balanced_force_{name} must be below the axial strength.",
                    hint="Take balanced_force from mechanical/R-4703.",
                )
            reduction = min((squash - load) / (squash - balanced * 1e3), 1.0)
        extra = load * size / 2000.0 * slim**2 / 1e6 * reduction if slim >= 12.0 * (1.0 - 1e-12) else 0.0
        large, small = v[f"large_moment_{name}"], v[f"small_moment_{name}"]
        if abs(small) > large * (1.0 + 1e-12):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: small_moment_{name} must not be larger than large_moment_{name}.",
                hint="large_moment is the end moment with the larger size, always entered as positive.",
            )
        least = load * max(v["length"] * 1e3 / 500.0 + size / 30.0, 20.0) / 1e6
        if braced:
            initial = max(0.4 * small + 0.6 * large, 0.4 * large)
            if v["cross_loads"] == "yes":
                initial = large
        else:
            initial = large
        design = max(max(initial, least) + extra, large)
        result.update(
            {
                f"slenderness_{name}": slim,
                f"reduction_{name}": reduction,
                f"added_moment_{name}": extra,
                f"initial_moment_{name}": initial,
                f"least_moment_{name}": least,
                f"design_moment_{name}": design,
            }
        )
    if max(result["slenderness_x"], result["slenderness_y"]) < 12.0 * (1.0 - 1e-12):
        ctx.warn("short_column", "The column is short in both directions, so there are no added moments.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Added moments of a slender column (IS 456)",
        version="1.0.0",
        summary="Added moments from the bending of a slender column in both directions, with the reduction for its axial force, and the final design moments, to IS 456:2000, clause 39.7.",
        keywords=(
            "slender column",
            "additional moment",
            "second-order effects",
            "P-delta",
            "braced column",
            "unbraced column",
            "IS 456",
            "印度规范",
            "细长柱",
            "附加弯矩",
            "二阶效应",
        ),
        inputs=(
            positive("axial_force", "Design axial force.", "kN", "P_u"),
            positive("height", "Size of the section in direction x.", "mm", "h"),
            positive("width", "Size of the section in direction y.", "mm", "b"),
            positive("length", "Clear length of the column, for the least eccentricity.", "m", "l"),
            positive(
                "effective_length_x", "Effective length for bending in direction x, see mechanical/R-4701.", "m", "l_ex"
            ),
            positive("effective_length_y", "Effective length for bending in direction y.", "m", "l_ey"),
            Param("sway", "yes: the storey can move sideways.", kind="choice", choices=("no", "yes")),
            not_negative("large_moment_x", "Larger end moment in direction x, as a positive size.", "kN*m", "M_x2"),
            Param(
                "small_moment_x",
                "Smaller end moment in direction x. Negative if the column bends in an S.",
                unit="kN*m",
                symbol="M_x1",
                default=0.0,
                default_reason="no moment at the other end",
            ),
            not_negative("large_moment_y", "Larger end moment in direction y.", "kN*m", "M_y2"),
            Param(
                "small_moment_y",
                "Smaller end moment in direction y. Negative if the column bends in an S.",
                unit="kN*m",
                symbol="M_y1",
                default=0.0,
                default_reason="no moment at the other end",
            ),
            Param(
                "cross_loads",
                "yes: loads act across a braced column between its ends. Then the larger moment counts in full.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="loads at the ends only",
            ),
            positive("steel_area", "Area of all long bars.", "mm**2", "A_sc"),
            CUBE_STRENGTH,
            BAR_STRENGTH,
            positive(
                "balanced_force_x",
                "Balanced axial force for direction x, from mechanical/R-4703. Left out: no reduction.",
                "kN",
                "P_bx",
                False,
            ),
            positive(
                "balanced_force_y", "Balanced axial force for direction y. Left out: no reduction.", "kN", "P_by", False
            ),
        ),
        outputs=(
            Output("design_moment_x", "Design moment in direction x.", "kN*m", "M_ux"),
            Output("design_moment_y", "Design moment in direction y.", "kN*m", "M_uy"),
            Output("added_moment_x", "Added moment in direction x. Zero for a slenderness below 12.", "kN*m", "M_ax"),
            Output("added_moment_y", "Added moment in direction y.", "kN*m", "M_ay"),
            Output("slenderness_x", "Effective length over size in direction x.", "1", "λ_x"),
            Output("slenderness_y", "The same in direction y.", "1", "λ_y"),
            Output("reduction_x", "Reduction of the added moment in direction x.", "1", "k_x"),
            Output("reduction_y", "The same in direction y.", "1", "k_y"),
            Output(
                "initial_moment_x",
                "First-order moment that goes with the added moment, in direction x.",
                "kN*m",
                "M_ix",
            ),
            Output("initial_moment_y", "The same in direction y.", "kN*m", "M_iy"),
            Output("least_moment_x", "Moment of the least eccentricity in direction x.", "kN*m", "M_x0"),
            Output("least_moment_y", "The same in direction y.", "kN*m", "M_y0"),
            Output("axial_strength", "Axial strength for the reduction.", "kN", "P_uz"),
        ),
        formulas=(
            "λ_x = l_ex/h, λ_y = l_ey/b",
            "λ_x ≥ 12: M_ax = k_x·P_u·h/2000·λ_x²; λ_y ≥ 12: M_ay = k_y·P_u·b/2000·λ_y²",
            "k_x = min[(P_uz − P_u)/(P_uz − P_bx), 1], k_y in the same way with P_by",
            "P_uz = 0.45·f_ck·(b·h − A_sc) + 0.75·f_yk·A_sc",
            "No sway: M_ix = max(0.4·M_x1 + 0.6·M_x2, 0.4·M_x2)",
            "Sway, or loads across the column: M_ix = M_x2",
            "M_x0 = P_u·max(l/500 + h/30, 20 mm)",
            "M_ux = max[max(M_ix, M_x0) + M_ax, M_x2]",
            "Direction y in the same way, with b, M_y1 and M_y2",
        ),
        assumptions=("The column has the same section and steel over its length.",),
        limitations=(
            SCOPE_IS,
            "If the storey can sway, all columns of the storey must take part, and the mean added moment of the storey may be used (39.7.1, note 2). This is not done here.",
            "The axial force and both design moments must pass the check of mechanical/R-4704. If both moments are only from the least eccentricity, the code counts it about one axis at a time.",
            "The balanced force depends on the bars, so repeat the check after you change them.",
        ),
        sources=(
            is456("39.7", "Slender columns, with the notes on the first-order moments."),
            is456("25.1.2, 25.4", "Limit of 12 and least eccentricity."),
            sp16("3.4", "The same rules with an example."),
        ),
        related=(
            "mechanical/R-4701",
            "mechanical/R-4703",
            "mechanical/R-4704",
            "mechanical/R-4504",
        ),
        formula=_formula,
    )
)
