"""mechanical/G-7659 — girder twist and cross-frame layout at skewed supports of a straight I-girder bridge, after the FHWA superstructure manual 6.3.2.9.4.3 and 6.4.9.5.1.1."""

from __future__ import annotations

from math import degrees, radians, tan

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7659"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _shape(place):
    """Deflection of a simple beam under uniform load over its largest value."""
    return 3.2 * (place - 2.0 * place**3 + place**4)


def _formula(v, ctx):
    span, depth, spacing = v["span"] * 1000.0, v["girder_depth"], v["girder_spacing"] * 1000.0
    slope = tan(radians(v["skew"]))
    step = spacing * slope
    if step >= span:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the skew moves the next girder by more than a span. No result is returned.",
            hint="Check the span, the girder spacing and the skew angle, which is zero for a square bridge.",
        )
    sag = v["deflection"]
    turn = 3.2 * sag / span
    # The slope falls steadily along the span, so the difference between the two shifted curves
    # is largest where the cross-frame meets the support of one girder.
    lag = _shape(step / span)
    out = {
        "end_rotation": degrees(turn),
        "end_twist": degrees(turn * slope),
        "end_layover": turn * slope * depth,
        "girder_offset": step,
        "differential_deflection": lag * sag,
        "span_twist": degrees(lag * sag / spacing),
        "span_layover": lag * sag / spacing * depth,
        "least_offset": 1.5 * depth,
    }
    if v["skew"] > 20.0:
        ctx.warn(
            "square_cross_frames", "Above 20° the cross-frames between the supports must stand square to the girders."
        )
    if v["unbraced_length"] is not None:
        out["least_offset"] = max(1.5 * depth, 400.0 * v["unbraced_length"])
    if v["first_offset"] is not None:
        out["offset_ratio"] = out["least_offset"] / (v["first_offset"] * 1000.0)
        if out["offset_ratio"] > 1.0:
            ctx.warn(
                "cross_frame_too_near",
                "The first cross-frame is too near the skewed support and will attract a large force.",
            )
    limit = v["layover_limit"]
    if limit is not None:
        out["layover_ratio"] = max(out["end_layover"], out["span_layover"]) / limit
        if out["layover_ratio"] > 1.0:
            ctx.warn("large_layover", "The webs lean more than the limit. Detail the cross-frames for a loaded fit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Girder twist and layover at skewed supports of a steel bridge",
        version="1.0.0",
        summary="Twist and sideways lean of the girders of a straight skewed bridge at the supports and in the span, and the least distance of the first cross-frame from the support.",
        keywords=(
            "skewed steel girder bridge layover web out of plumb",
            "girder twist at skewed support",
            "differential deflection cross-frame skew",
            "first cross-frame offset from skewed support nuisance stiffness",
            "斜交钢桥 主梁 扭转 侧倾",
            "斜支座 横联 第一道 距离",
            "斜桥 相邻主梁 挠度差",
        ),
        inputs=(
            Param("span", "Span of the girders.", unit="m", symbol="L", **_POS),
            Param(
                "skew",
                "Skew angle, measured from a line square to the girders.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=75.0,
            ),
            Param("girder_spacing", "Distance between the girders.", unit="m", symbol="S", **_POS),
            Param("girder_depth", "Depth of the girder.", unit="mm", symbol="D", **_POS),
            Param(
                "deflection",
                "Largest deflection of the girder under the load of the stage studied.",
                unit="mm",
                symbol="δ",
                **_POS,
            ),
            Param(
                "unbraced_length",
                "Distance between the first and the second cross-frame.",
                unit="m",
                symbol="L_b",
                required=False,
                **_POS,
            ),
            Param(
                "first_offset",
                "Distance from the support to the first cross-frame.",
                unit="m",
                symbol="o_1",
                required=False,
                **_POS,
            ),
            Param(
                "layover_limit",
                "Largest lean of the web that is accepted over its depth.",
                unit="mm",
                symbol="e_lim",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("end_layover", "Lean of the web at a skewed support.", "mm", "e_s"),
            Output("end_twist", "Twist of the girder at a skewed support.", "deg", "φ_s"),
            Output("span_layover", "Largest lean of the web at a square cross-frame in the span.", "mm", "e_m"),
            Output("span_twist", "Largest twist at a square cross-frame in the span.", "deg", "φ_m"),
            Output(
                "differential_deflection",
                "Largest difference in deflection between the two girders: at the square cross-frame that meets the support of one of them.",
                "mm",
                "δ_d",
            ),
            Output("least_offset", "Least distance from the support to the first cross-frame.", "mm", "o_min"),
            Output("offset_ratio", "Least over actual distance of the first cross-frame.", "1", "η_o"),
            Output("layover_ratio", "Largest lean over the limit.", "1", "η_e"),
            Output("end_rotation", "Slope of the girder at the support.", "deg", "φ_y", intermediate=True),
            Output("girder_offset", "Shift of the next girder along the bridge.", "mm", "a_s", intermediate=True),
        ),
        formulas=(
            "φ_y = 3.2·δ/L; φ_s = φ_y·tan θ; e_s = φ_s·D",
            "a_s = S·tan θ",
            "f(ξ) = 3.2·(ξ − 2·ξ³ + ξ⁴)",
            "δ_d = δ·f(a_s/L)",
            "φ_m = δ_d/S; e_m = φ_m·D",
            "o_min = max(1.5·D, 0.4·L_b)",
        ),
        assumptions=(
            "Simple spans of equal stiffness under equal uniform load.",
            "The cross-frame along the skewed support does not deform in its plane, so the girder end can only turn about the line of the support.",
            "Square cross-frames in the span keep their shape and turn with the two girders.",
        ),
        limitations=(
            "Own derivation from the described behavior. The restoring forces of the cross-frames on the deflection are left out, so the twist in the span is an upper estimate.",
            "Cross-frame forces and flange lateral bending in a skewed bridge need a refined analysis.",
            "Curved girders are not covered.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "6.3.2.9.4.3 and 6.4.9.5.1.1",
                "Rules for the first cross-frame, the limit of 20° and the description of the twist. The twist formulas are derived here.",
            ),
        ),
        related=(
            "mechanical/G-7178",
            "mechanical/G-7642",
            "mechanical/G-7643",
        ),
        formula=_formula,
    )
)
