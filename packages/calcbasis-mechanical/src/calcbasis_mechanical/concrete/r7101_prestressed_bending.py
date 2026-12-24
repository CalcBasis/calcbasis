"""mechanical/R-7101 — Bending strength of a prestressed beam (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    BARS,
    CONCRETE_GRADE,
    STEEL,
    TOP_FLANGE,
    flanges,
    limit_depth,
)
from ._prestress import (
    DESIGN_STRENGTH,
    MODULUS,
    SCOPE,
    bending,
    gb50010,
    limit_depth_prestress,
    need_together,
)

CALC_ID = "mechanical/R-7101"


def _formula(v, ctx):
    for area, edge in (
        ("bar_area", "bar_edge"),
        ("top_bar_area", "top_bar_edge"),
        ("top_tendon_area", "top_tendon_edge"),
    ):
        if v[area] > 0.0 and v[edge] is None:
            raise CalcError("missing_input", f"{CALC_ID}: {area} needs {edge}.", hint=f"Enter {edge}.")
    if v["zero_stress"] >= v["design_strength"]:
        ctx.warn(
            "zero_stress_high", "The stress at zero concrete stress is above the design strength. Check the losses."
        )
    wide, thick, _, _ = flanges({**v, "tension_flange_width": None, "tension_flange_height": None}, CALC_ID)
    fy = STEEL[v["steel"]][1]
    limit = limit_depth_prestress(v["concrete"], v["design_strength"], v["zero_stress"], v["tendon_modulus"])
    if v["bar_area"] > 0.0:
        limit = min(limit, limit_depth(v["concrete"], v["steel"]))
    extra = 0.0
    if v["top_tendon_area"] > 0.0:
        if not need_together(
            CALC_ID,
            "Both belong to the top tendons.",
            top_zero_stress=v["top_zero_stress"],
            pressure_strength=v["pressure_strength"],
        ):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: top tendons need top_zero_stress and pressure_strength.",
                hint="See mechanical/R-7201 and Table 4.2.3-2.",
            )
        extra = (v["top_zero_stress"] - v["pressure_strength"]) * v["top_tendon_area"]
    result = bending(
        CALC_ID,
        ctx,
        v["concrete"],
        v["height"],
        (v["width"], wide, thick),
        (fy * v["bar_area"], v["bar_edge"] or 0.0),
        (v["design_strength"] * v["tendon_area"], v["tendon_edge"]),
        (fy * v["top_bar_area"], v["top_bar_edge"] or 0.0),
        (extra, v["top_tendon_edge"] or 0.0),
        limit,
    )
    if v["moment"] is not None:
        result["utilization"] = 100.0 * v["moment"] / result["moment_strength"]
        if v["moment"] > result["moment_strength"] * (1.0 + 1e-9):
            ctx.warn("overloaded", "The moment is above the bending strength.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bending strength of a prestressed beam (GB/T 50010)",
        version="1.0.0",
        summary="Bending strength of a rectangular, T- or I-section with bonded tendons and plain bars at the bottom and the top, to GB/T 50010, 6.2.10, 6.2.11 and 6.2.14.",
        keywords=(
            "prestressed beam",
            "bending strength",
            "flexural capacity",
            "bonded tendons",
            "T-section",
            "GB/T 50010",
            "预应力混凝土",
            "正截面受弯承载力",
            "受压区高度",
            "界限受压区高度",
            "T形截面",
        ),
        inputs=(
            positive(
                "moment",
                "Design moment, with the secondary moment of a continuous beam (mechanical/R-7111).",
                "kN*m",
                "M",
                False,
            ),
            positive("width", "Width of the section, or of its web.", "mm", "b"),
            positive("height", "Height of the section.", "mm", "h"),
            *TOP_FLANGE,
            CONCRETE_GRADE,
            positive("tendon_area", "Area of the tendons in the tension zone.", "mm**2", "A_p"),
            not_negative("tendon_edge", "Distance from the centre of these tendons to the pulled edge.", "mm", "a_p"),
            DESIGN_STRENGTH,
            not_negative(
                "zero_stress",
                "Stress of the tendons when the concrete around them has no stress, after all losses (mechanical/R-7201).",
                "MPa",
                "σ_p0",
            ),
            MODULUS,
            zero("bar_area", "Area of the plain bars in the tension zone.", "mm**2", "A_s", "no plain bars counted"),
            not_negative("bar_edge", "Distance from the centre of these bars to the pulled edge.", "mm", "a_s", False),
            BARS,
            zero("top_bar_area", "Area of plain bars in the pressed zone.", "mm**2", "A_s2", "no top bars counted"),
            not_negative("top_bar_edge", "Distance from their centre to the pressed edge.", "mm", "a_s2", False),
            zero("top_tendon_area", "Area of tendons in the pressed zone.", "mm**2", "A_p2", "no tendons at the top"),
            not_negative("top_tendon_edge", "Distance from their centre to the pressed edge.", "mm", "a_p2", False),
            not_negative(
                "top_zero_stress",
                "Stress of the top tendons when the concrete around them has no stress.",
                "MPa",
                "σ_p02",
                False,
            ),
            positive(
                "pressure_strength",
                "Design strength of the top tendons in compression. 390 MPa for strands, 410 MPa for wires, 400 MPa for threaded bars (Table 4.2.3-2).",
                "MPa",
                "f'_py",
                False,
            ),
        ),
        outputs=(
            Output("moment_strength", "Bending strength.", "kN*m", "M_u"),
            Output("pressed_depth", "Depth of the pressed zone.", "mm", "x"),
            Output("relative_depth", "Depth of the pressed zone over the effective depth.", "1", "ξ"),
            Output("limit_ratio", "Largest value of this ratio.", "1", "ξ_b"),
            Output(
                "effective_depth", "Distance from the pressed edge to the centre of the pull in all steel.", "mm", "h_0"
            ),
            Output("utilization", "Moment over the bending strength.", "percent", "η"),
        ),
        formulas=(
            "α_1·f_c·A_c(x) = f_y·A_s − f_y·A_s2 + F_p + F_2, A_c is the pressed area: b'_f·x up to the flange, then b·x + (b'_f − b)·h'_f",
            "M_u = α_1·f_c·S_c(x) + f_y·A_s2·(h_0 − a_s2) − F_2·(h_0 − a_p2), S_c is the first moment of A_c about the centre of the pull",
            "F_p = f_py·A_p, F_2 = (σ_p02 − f'_py)·A_p2",
            "h_0 = h − (f_y·A_s·a_s + f_py·A_p·a_p)/(f_y·A_s + f_py·A_p)",
            "Tendons: ξ_b = β_1/[1 + 0.002/ε_cu + (f_py − σ_p0)/(E_p·ε_cu)]",
            "Bars: ξ_b = β_1/[1 + f_y/(E_s·ε_cu)], the smaller one counts",
            "ξ = x/h_0 ≤ ξ_b, else M_u is taken at x = ξ_b·h_0",
            "x < 2·a_2 with top bars: M_u = f_py·A_p·(h − a_p − a_s2) + f_y·A_s·(h − a_s − a_s2) + F_2·(a_p2 − a_s2)",
            "η = M/M_u",
        ),
        assumptions=(
            "Plane sections stay plane, and concrete carries no tension.",
            "a_2 is the distance of the push in the top steel to the pressed edge. If F_2 is a pull, only the top bars count for it.",
        ),
        limitations=(
            SCOPE,
            "For tendons that are bonded over their whole length. Unbonded ones reach less stress (mechanical/R-7102). Near the ends of pretensioned members use the strength from mechanical/R-7110.",
            "The same grade is used for bottom and top bars.",
            "The strength must also be at least the cracking moment (10.1.17).",
        ),
        sources=(
            gb50010("6.2.10, 6.2.11, 6.2.14", "Bending strength."),
            gb50010("6.2.7", "Limit of the pressed depth for tendons and bars."),
        ),
        related=(
            "mechanical/R-7201",
            "mechanical/R-7102",
            "mechanical/R-7103",
            "mechanical/R-2002",
        ),
        formula=_formula,
    )
)
