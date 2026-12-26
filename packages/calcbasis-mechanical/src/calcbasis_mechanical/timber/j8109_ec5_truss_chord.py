"""mechanical/J-8109 — chord of a nail plate truss: moments and buckling length (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, TIMBER_STATICS, en1995, missing, scope_error, wrong

CALC_ID = "mechanical/J-8109"


def _formula(v, ctx):
    place, bay, load, ends = v["position"], v["bay_length"], v["lateral_load"], v["end_moment"] == "yes"
    if place in ("beam_end", "penultimate") and not ends:
        raise wrong(CALC_ID, "beam_end and penultimate belong to a chord with an end moment.", "Set end_moment to yes.")
    if (v["span"] is None) != (v["truss_height"] is None):
        raise missing(CALC_ID, "the limits need span and truss_height.", "Give both or none.")
    if v["span"] is not None:
        height, member = v["truss_height"], (v["member_depth"] or v["depth"]) / 1000.0
        if height <= 0.15 * v["span"] or height <= 10.0 * member:
            raise scope_error(
                CALC_ID,
                "the truss is too shallow for the simplified analysis: its height must be above 0.15 of the span and "
                "10 depths of the outer members.",
                "Analyse the truss as a frame.",
            )
    left, right = 0.9 * v["left_moment"], 0.9 * v["right_moment"]
    field = 0.0
    if load > 0.0:
        reaction = load * bay / 2.0 + (left - right) / bay
        if 0.0 < reaction < load * bay:
            field = max(reaction**2 / (2.0 * load) - left, 0.0)
    support = max(left, right)
    moment = support if place in ("node", "beam_end") else field
    area = v["width"] * v["depth"]
    bending, squeeze = 6e6 * moment / (area * v["depth"]), 1000.0 * v["axial_force"] / area
    ratio = bending / squeeze
    factor = 1.0
    if ratio >= 0.4 * (1.0 - 1e-9):
        factor = {"outer": 0.8, "inner": 0.6, "node": 0.6, "beam_end": 0.0, "penultimate": 1.0}[place]
    return {
        "length_factor": factor,
        "buckling_length": factor * bay,
        "support_moment": support,
        "span_moment": field,
        "design_moment": moment,
        "bending_stress": bending,
        "compressive_stress": squeeze,
        "stress_ratio": ratio,
        "design_axial_force": 1.1 * v["axial_force"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Chord of a nail plate truss: moments and buckling length (Eurocode 5)",
        version="1.0.0",
        summary="Moments in one bay of a continuous truss chord with the reduction at the nodes, the buckling length to use, and the axial force raised by 10 %.",
        keywords=(
            "timber truss",
            "truss chord",
            "effective column length",
            "simplified analysis",
            "rafter bay",
            "木桁架",
            "弦杆",
            "计算长度",
            "节间",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "position",
                "Bay or node that is checked. outer: end bay. inner: a bay between others. node: over an inner support. beam_end: the end with the moment. penultimate: the bay next to the end bay.",
                kind="choice",
                choices=("outer", "inner", "node", "beam_end", "penultimate"),
            ),
            Param(
                "bay_length",
                "Length of the bay, at a node that of the longer bay beside it.",
                unit="m",
                symbol="l_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_moment",
                "yes: the chord has a significant moment at its end, for example at a heel off the support.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="pinned heel",
            ),
            Param(
                "lateral_load",
                "Design load across the chord.",
                unit="kN/m",
                symbol="q_d",
                required=False,
                default=0.0,
                default_reason="loaded at the nodes only",
                hard_min=0.0,
            ),
            Param(
                "left_moment",
                "Hogging moment at the left node from the beam on rigid supports.",
                unit="kN*m",
                symbol="M_1",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "right_moment",
                "The same at the right node.",
                unit="kN*m",
                symbol="M_2",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param("width", "Width of the chord.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "depth",
                "Depth of the chord in the plane of the truss.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_force",
                "Design compression from the truss with pinned nodes.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "span",
                "Span of the truss, for the limits of the simplified method.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "truss_height",
                "Height of the truss.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "member_depth",
                "Largest depth of the outer members. Without it that of the chord.",
                unit="mm",
                symbol="h_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("length_factor", "Buckling length over the length of the bay.", "1", "k_l"),
            Output("buckling_length", "Buckling length in the plane of the truss.", "m", "l_ef"),
            Output("support_moment", "Larger moment at the two nodes after the reduction by 10 %.", "kN*m", "M_s"),
            Output("span_moment", "Largest moment in the bay.", "kN*m", "M_f"),
            Output("design_moment", "Moment for the check at this place.", "kN*m", "M_d"),
            Output("bending_stress", "Bending stress from it.", "MPa", "σ_m"),
            Output("compressive_stress", "Compressive stress from the axial force.", "MPa", "σ_c"),
            Output("stress_ratio", "Bending stress over compressive stress.", "1", "r"),
            Output("design_axial_force", "Axial force raised by 10 %, for members and joints.", "kN", "N_d"),
        ),
        formulas=(
            "l_ef = k_l·l_b",
            "k_l = 0.8 (outer), 0.6 (inner, node), 0 (beam_end), 1 (penultimate)",
            "k_l = 1 where σ_m < 0.4·σ_c",
            "M_s = 0.9·max(M_1, M_2)",
            "M_f = R²/(2·q_d) - 0.9·M_1, R = q_d·l_b/2 + 0.9·(M_1 - M_2)/l_b",
            "N_d = 1.1·N",
            "limits: H > 0.15·L, H > 10·h_m",
        ),
        assumptions=(
            "Fully triangulated truss with punched metal plates, no re-entrant corners, and supports close to the heel joints.",
            "The chord runs over the nodes as a continuous beam on supports, and its ends are pinned unless an end moment is given.",
        ),
        limitations=(
            EC5_SCOPE,
            "The support moments go in as they come from the beam on rigid supports: the reduction is made here.",
            "For trusses loaded at the nodes the sum of the stress ratios is limited to 0.9 (9.2.1(1)).",
            "Buckling out of the plane depends on the battens or bracing, mechanical/J-8111.",
            "The place of the bearing (Figure 5.2) is not checked.",
        ),
        sources=(
            en1995("5.4.3, 9.2.1", "Conditions, moments and effective column lengths."),
            TIMBER_STATICS,
        ),
        related=(
            "mechanical/J-6406",
            "mechanical/J-8111",
            "mechanical/J-8101",
            "mechanical/J-7301",
        ),
        formula=_formula,
    )
)
