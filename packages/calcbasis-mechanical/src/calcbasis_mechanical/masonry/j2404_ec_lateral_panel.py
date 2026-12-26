"""mechanical/J-2404 — masonry panel under wind (Eurocode 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_MATERIAL_FACTOR, EC_SCOPE, en1996, missing, panel_four_edges, panel_free_edge, scope_error

CALC_ID = "mechanical/J-2404"


def _coefficient(ratio, mu, v):
    fixed = {edge: int(v[edge] == "continuous") for edge in ("top", "bottom", "left", "right")}
    free = [edge for edge in ("top", "left", "right") if v[edge] == "free"]
    if len(free) > 1:
        raise scope_error(
            CALC_ID, "the panel is held on fewer than three edges.", "Design it as a strip or cantilever."
        )
    if not free:
        return panel_four_edges(ratio, mu, fixed["left"], fixed["right"], fixed["bottom"], fixed["top"])
    if free == ["top"]:
        return panel_free_edge(ratio, mu, fixed["left"], fixed["right"], fixed["bottom"])
    held = fixed["right" if free == ["left"] else "left"]
    return panel_free_edge(1.0 / ratio, 1.0 / mu, fixed["top"], fixed["bottom"], held) * ratio**2 / mu


def _formula(v, ctx):
    factor, thickness = v["material_factor"], v["wall_thickness"]
    help_ = 0.0
    if v["vertical_stress"] > 0.0:
        if v["strength"] is None:
            raise missing(CALC_ID, "vertical_stress needs strength.", "Give the design compressive strength f_d.")
        help_ = min(v["vertical_stress"], 0.2 * v["strength"])
    bed, across = v["strength_bed"] / factor + help_, v["strength_across"] / factor
    mu = bed / across
    if thickness > 250.0:
        ctx.warn("thick_wall", "Annex E gives these coefficients for walls up to 250 mm.")
    alpha = _coefficient(v["height"] / v["wall_length"], mu, v)
    modulus = thickness**2 / 6000.0
    moment = alpha * v["load"] * v["wall_length"] ** 2
    use = moment / (across * modulus)
    if use > 1.0:
        ctx.warn("overloaded", "The wind load is above what the panel carries.")
    return {
        "utilization": use,
        "coefficient_across": alpha,
        "moment_across": moment,
        "capacity_across": across * modulus,
        "moment_bed": mu * moment,
        "capacity_bed": bed * modulus,
        "orthogonal_ratio": mu,
        "largest_load": v["load"] / use,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Masonry panel under wind (Eurocode 6)",
        version="1.0.0",
        summary="Bending of a masonry panel held on three or four edges under wind, with the moment coefficients of Annex E worked out by yield lines.",
        keywords=(
            "wall panel",
            "wind load",
            "lateral load",
            "bending moment coefficient",
            "yield line",
            "out of plane",
            "平面外受弯",
            "风荷载",
            "弯矩系数",
            "屈服线",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "load",
                "Design wind load on the wall.",
                unit="kN/m**2",
                symbol="W_Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("wall_length", "Length of the panel.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param("height", "Height of the panel.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "wall_thickness",
                "Thickness of the wall, up to 250 mm.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength_bed",
                "Characteristic flexural strength for cracks along the bed joints (mechanical/J-1104).",
                unit="MPa",
                symbol="f_xk1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength_across",
                "Characteristic flexural strength for cracks across the bed joints.",
                unit="MPa",
                symbol="f_xk2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_MATERIAL_FACTOR,
            Param(
                "top",
                "Top edge: free, supported (can turn) or continuous.",
                kind="choice",
                choices=("free", "supported", "continuous"),
                required=False,
                default="supported",
                default_reason="held by a floor or roof, free to turn",
            ),
            Param(
                "bottom",
                "Bottom edge: supported (for example on a damp proof course) or continuous.",
                kind="choice",
                choices=("supported", "continuous"),
                required=False,
                default="supported",
                default_reason="on a damp proof course",
            ),
            Param(
                "left",
                "Left edge: free, supported or continuous.",
                kind="choice",
                choices=("free", "supported", "continuous"),
                required=False,
                default="supported",
                default_reason="tied to a post or wall",
            ),
            Param(
                "right",
                "Right edge: free, supported or continuous.",
                kind="choice",
                choices=("free", "supported", "continuous"),
                required=False,
                default="supported",
                default_reason="tied to a post or wall",
            ),
            Param(
                "vertical_stress",
                "Design pressure in the wall from vertical load that is always there. It adds to f_xd1.",
                unit="MPa",
                symbol="σ_d",
                required=False,
                default=0.0,
                default_reason="no vertical load counts",
                hard_min=0.0,
            ),
            Param(
                "strength",
                "Design compressive strength of the masonry. Needed with vertical_stress, of which 0.2·f_d counts at most.",
                unit="MPa",
                symbol="f_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Moment over the capacity, the same in both directions.", "1", "u"),
            Output("coefficient_across", "Moment coefficient α_2 for bending along the wall.", "1", "α_2"),
            Output("moment_across", "Moment per metre of height.", "kN", "M_Ed2"),
            Output("capacity_across", "Moment capacity per metre of height.", "kN", "M_Rd2"),
            Output("moment_bed", "Moment per metre of length.", "kN", "M_Ed1"),
            Output("capacity_bed", "Moment capacity per metre of length.", "kN", "M_Rd1"),
            Output("orthogonal_ratio", "Ratio of the design strengths, with the vertical load.", "1", "μ"),
            Output("largest_load", "Wind load at which the wall is used up.", "kN/m**2", "W_Rd"),
        ),
        formulas=(
            "M_Ed2 = α_2·W_Ed·l² ≤ M_Rd2 = f_xk2/γ_M·t²/6",
            "M_Ed1 = μ·α_2·W_Ed·l² ≤ M_Rd1 = f_xd1,app·t²/6",
            "f_xd1,app = f_xk1/γ_M + min(σ_d, 0.2·f_d), μ = f_xd1,app·γ_M/f_xk2",
            "α_2 = max over the yield line patterns of W_ext/(W_int·l²)",
            "held on four edges, x from the sides: α_2 = max (h·l/2 − h·x/6)/(l²·(h·S_v/x + μ·l·S_h/h)), S = (√(1+i_1) + √(1+i_2))²",
        ),
        assumptions=(
            "The panel is a rectangle without openings, with an even load.",
            "A continuous edge carries the same moment as the middle of the panel.",
            "The wall cracks along straight lines and keeps its moment there, as in the tables of Annex E. With the tables for four held edges and for a free top the results agree within 0.003.",
        ),
        limitations=(
            EC_SCOPE,
            "Also keep to the limits for length and height of Annex F, so that the wall does not move too much.",
            "The supports must carry the reactions; check the ties.",
            "A cavity wall can share the load between its leaves by strength or stiffness; check each leaf with its part.",
            "Not for earth pressure (mechanical/J-2405).",
        ),
        sources=(
            en1996("5.5.5, 6.3.1", "Moments and moment of resistance, equations 5.17, 5.18 and 6.14 to 6.16."),
            en1996("Annex E", "Moment coefficients, used to check the yield line results."),
        ),
        related=(
            "mechanical/J-1104",
            "mechanical/J-2401",
            "mechanical/J-2403",
            "mechanical/J-2405",
            "mechanical/J-1303",
        ),
        formula=_formula,
    )
)
