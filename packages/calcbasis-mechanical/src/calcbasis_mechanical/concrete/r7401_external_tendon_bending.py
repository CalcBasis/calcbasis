"""mechanical/R-7401 — Beam with external tendons (JGJ 369)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    BARS,
    CONCRETE_GRADE,
    STEEL,
    TOP_FLANGE,
    flanges,
    gb50010,
    limit_depth,
)
from ._prestress import (
    DESIGN_STRENGTH,
    bending,
    jgj369,
)

CALC_ID = "mechanical/R-7401"


def _formula(v, ctx):
    effective, strong = v["effective_stress"], v["design_strength"]
    if effective >= strong:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the effective stress must be below the design strength.",
            hint="Take off all losses.",
        )
    b, h = v["width"], v["height"]
    wide, thick, _, _ = flanges({**v, "tension_flange_width": None, "tension_flange_height": None}, CALC_ID)
    fy = STEEL[v["steel"]][1]
    gain = 100.0 if v["member"] == "simple" else 50.0
    stress = min(effective + gain, strong)
    result = {"tendon_stress": stress, "shear_stress": min(effective + 50.0, strong)}
    if v["control_stress"] is not None:
        share = v["control_stress"] / v["characteristic_strength"]
        result["jacking_share"] = share
        if share > 0.65 * (1.0 + 1e-9):
            ctx.warn("jacking_too_high", "The stress at the jack is above 0.65 of the characteristic strength.")
        elif share > 0.60 * (1.0 + 1e-9):
            ctx.warn(
                "jacking_high",
                "Between 0.60 and 0.65 of the characteristic strength is only allowed to make up for losses.",
            )
        elif share < 0.40 * (1.0 - 1e-9):
            ctx.warn("jacking_low", "The stress at the jack should be at least 0.40 of the characteristic strength.")
        if v["control_stress"] < effective:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the effective stress is above the stress at the jack.",
                hint="effective_stress is what is left after all losses.",
            )
    top = v["top_bar_area"]
    if top > 0.0 and v["top_bar_edge"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the top bars need top_bar_edge.",
            hint="Distance from their centre to the pressed edge.",
        )
    result.update(
        bending(
            CALC_ID,
            ctx,
            v["concrete"],
            h,
            (b, wide, thick),
            (fy * v["bar_area"], v["bar_edge"]),
            (stress * v["tendon_area"], v["tendon_edge"]),
            (min(fy, 435.0) * top, v["top_bar_edge"] or 0.0),
            (0.0, 0.0),
            limit_depth(v["concrete"], v["steel"]),
        )
    )
    result["tendon_force"] = stress * v["tendon_area"] / 1000.0
    if v["moment"] is not None:
        result["utilization"] = 100.0 * v["moment"] / result["moment_strength"]
        if v["moment"] > result["moment_strength"] * (1.0 + 1e-9):
            ctx.warn("overloaded", "The moment is above the bending strength.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam with external tendons (JGJ 369)",
        version="1.0.0",
        summary="Bending strength of a concrete beam with tendons outside the concrete, the stress of the tendons at failure, and the check of the stress at the jack, to JGJ 369, 9.2.",
        keywords=(
            "external tendons",
            "external prestressing",
            "bending strength",
            "tendon stress at failure",
            "box girder",
            "jacking stress",
            "体外预应力",
            "体外束",
            "受弯承载力",
            "应力设计值",
            "张拉控制应力",
            "JGJ 369",
        ),
        inputs=(
            Param(
                "member",
                "simple: simply supported beam. continuous: continuous beam or cantilever.",
                kind="choice",
                choices=("simple", "continuous"),
            ),
            positive("moment", "Design moment, with the secondary moment of a continuous beam.", "kN*m", "M", False),
            positive("width", "Width of the section, or of all webs together.", "mm", "b"),
            positive("height", "Height of the section.", "mm", "h"),
            *TOP_FLANGE,
            CONCRETE_GRADE,
            BARS,
            positive("bar_area", "Area of the plain bars on the pulled side.", "mm**2", "A_s"),
            not_negative("bar_edge", "From their centre to the pulled edge.", "mm", "a_s"),
            positive("tendon_area", "Area of the external tendons.", "mm**2", "A_p"),
            not_negative(
                "tendon_edge",
                "From the centre of the tendons at this section to the pulled edge. The tendons lie within the height of the beam.",
                "mm",
                "a_p",
            ),
            positive("effective_stress", "Stress of the tendons after all losses.", "MPa", "σ_pe"),
            DESIGN_STRENGTH,
            zero("top_bar_area", "Area of the plain bars on the pressed side.", "mm**2", "A'_s", "left out"),
            positive("top_bar_edge", "From their centre to the pressed edge.", "mm", "a'_s", False),
            positive("control_stress", "Stress of the tendons at the jack, for its check.", "MPa", "σ_con", False),
            Param(
                "characteristic_strength",
                "Characteristic strength of the tendons.",
                unit="MPa",
                symbol="f_ptk",
                default=1860.0,
                default_reason="the usual strand",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("moment_strength", "Bending strength.", "kN*m", "M_u"),
            Output("utilization", "Moment over strength.", "percent", "η"),
            Output("tendon_stress", "Stress of the tendons at failure in bending.", "MPa", "σ_pu"),
            Output("shear_stress", "Stress of the tendons for the check in shear.", "MPa", "σ_pv"),
            Output("tendon_force", "Force of the tendons at failure in bending.", "kN", "N_p"),
            Output("pressed_depth", "Depth of the pressed zone.", "mm", "x"),
            Output("effective_depth", "From the pressed edge to the centre of the pull.", "mm", "h_0"),
            Output("relative_depth", "Depth of the pressed zone over the effective depth.", "1", "ξ"),
            Output("limit_ratio", "Largest value of this ratio.", "1", "ξ_b"),
            Output("jacking_share", "Stress at the jack over the characteristic strength.", "1", "r_con"),
        ),
        formulas=(
            "Simple beam: σ_pu = σ_pe + 100 MPa; continuous beam and cantilever: σ_pu = σ_pe + 50 MPa; σ_pu ≤ f_py",
            "Shear: σ_pv = σ_pe + 50 MPa ≤ f_py",
            "α_1·f_c·A_c(x) = f_y·A_s + σ_pu·A_p − f'_y·A'_s",
            "ξ = x/h_0 ≤ ξ_b",
            "M_u = α_1·f_c·S_c(x) + f'_y·A'_s·(h_0 − a'_s), S_c is the first moment of the pressed area about the centre of the pull",
            "x < 2·a'_s: M_u is taken about the top bars",
            "r_con = σ_con/f_ptk between 0.40 and 0.60, or 0.65 to make up for losses",
        ),
        assumptions=(
            "The tendons keep their distance to the edge when the beam bends. This needs deviators that are close enough.",
        ),
        limitations=(
            "Follows JGJ 369-2016. No newer edition was found in December 2026; check before use.",
            "Tendons that hang below the beam are not covered.",
            "Between deviators the tendons come closer to the centre line as the beam sags. With few deviators use the distance after the sag.",
            "In shear, check the sections at the anchors and the deviators as well (JGJ 92, 5.4.4).",
            "For strengthening of old beams see mechanical/R-8602.",
        ),
        sources=(
            jgj369("9.2.2 and 9.2.3", "Stress at the jack and at failure."),
            jgj369("5.2.1 and 5.2.5", "Bending strength."),
            gb50010("6.2.10 and 6.2.11", "The same equations, and design strengths."),
        ),
        related=(
            "mechanical/R-7102",
            "mechanical/R-7101",
            "mechanical/R-8602",
        ),
        formula=_formula,
    )
)
