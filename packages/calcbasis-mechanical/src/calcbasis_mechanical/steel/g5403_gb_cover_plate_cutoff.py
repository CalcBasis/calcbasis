"""mechanical/G-5403 — cover plate cut-off on a welded beam: theoretical point and GB 50017 extension."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5403"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.6.2, expressions (6.6.2-1) and (6.6.2-2)",
    note="An outer flange plate that does not run the full length extends beyond its theoretical cut-off "
    "point by l_1. With a transverse fillet weld across the plate end: l_1 ≥ b when h_f ≥ 0.75·t, and "
    "l_1 ≥ 1.5·b when h_f < 0.75·t, with b and t the width and thickness of the outer plate. The thickness "
    "of the outer plate should be 0.5 to 1.0 times that of the inner plate. The expression for a plate end "
    "without a transverse weld is not legible in the public copy consulted, so that case is refused. Method "
    "cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on "
    "2026-12-19.",
)
STATICS = Source(
    title="Statics of a simply supported beam under uniform load",
    license_status="public_domain",
    note="Derived: M(x) = 4·M_max·x·(L − x)/L², so the moment equals the resistance M_r of the section "
    "without the outer plate at x_t = L/2·(1 − √(1 − M_r/M_max)) from each support.",
)

END_WELDS = ("transverse_weld", "no_transverse_weld")


def theoretical_point(span: float, ratio: float) -> float:
    """Distance from a support at which a uniformly loaded simple beam reaches `ratio` of its midspan moment."""
    return span / 2.0 * (1.0 - math.sqrt(1.0 - ratio))


def extension(width: float, thickness: float, weld: float) -> float:
    """l_1 for a plate end with a transverse fillet weld."""
    return width if weld >= 0.75 * thickness else 1.5 * width


def _formula(v, ctx):
    if v["end_weld"] == "no_transverse_weld":
        raise CalcError(
            "out_of_scope",
            "The extension for a plate end without a transverse fillet weld is not available.",
            hint="The public copy of GB 50017-2017 that was consulted does not show this expression. Take it "
            "from the printed standard, or weld across the plate end.",
        )
    b, t, hf = v["plate_width"], v["plate_thickness"], v["weld_size"]
    if hf > t:
        raise CalcError(
            "invalid_value",
            "The fillet weld is larger than the plate is thick.",
            hint="A fillet weld along a plate edge cannot exceed the plate thickness.",
        )
    l1 = extension(b, t, hf)
    out = {"extension": l1, "weld_ratio": hf / t}
    if v["inner_thickness"] is not None:
        out["thickness_ratio"] = t / v["inner_thickness"]
        if not 0.5 <= out["thickness_ratio"] <= 1.0:
            ctx.warn("thickness_ratio", "The outer plate should be 0.5 to 1.0 times as thick as the inner plate.")
    given = [v[n] is not None for n in ("span", "maximum_moment", "reduced_resistance")]
    if any(given):
        if not all(given):
            raise CalcError(
                "invalid_value",
                "The data for the cut-off point are incomplete.",
                hint="Enter span, maximum_moment and reduced_resistance together.",
            )
        ratio = v["reduced_resistance"] / v["maximum_moment"]
        if ratio >= 1.0:
            raise CalcError(
                "out_of_scope",
                "The section without the outer plate already carries the largest moment.",
                hint="No outer plate is needed; check the moments entered.",
            )
        span = v["span"]
        x_t = theoretical_point(span, ratio)
        out["moment_ratio"] = ratio
        out["theoretical_distance"] = x_t
        end = x_t - l1
        if end <= 0.0:
            ctx.warn("plate_full_length", "With the extension the plate reaches the support: run it the full length.")
            end = 0.0
        out["plate_end_distance"] = end
        out["plate_length"] = span - 2.0 * end
    return out


def _opt(name, description, unit, symbol):
    return Param(name, description, unit=unit, symbol=symbol, required=False, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Cover plate cut-off point and end extension (GB 50017)",
        version="1.0.0",
        summary=(
            "Where an outer flange plate of a welded beam may stop: the theoretical cut-off point of a simply "
            "supported beam under uniform load from statics, and the extension beyond it that GB 50017 clause "
            "6.6.2 requires for a plate end with a transverse fillet weld."
        ),
        keywords=(
            "GB 50017 cover plate cut-off",
            "theoretical cut-off point flange plate",
            "outer flange plate extension length",
            "welded girder flange curtailment",
            "翼缘板理论截断点",
            "外层翼缘板 外伸长度",
            "焊接梁 翼缘变截面",
            "双层翼缘板 切断",
        ),
        inputs=(
            Param(
                "end_weld",
                "Whether a fillet weld runs across the end of the outer plate.",
                kind="choice",
                choices=END_WELDS,
            ),
            Param("plate_width", "Width of the outer flange plate.", unit="mm", symbol="b", **_POS),
            Param("plate_thickness", "Thickness of the outer flange plate.", unit="mm", symbol="t", **_POS),
            Param("weld_size", "Leg size of the side and end fillet welds.", unit="mm", symbol="h_f", **_POS),
            _opt("inner_thickness", "Thickness of the inner flange plate.", "mm", "t_0"),
            _opt("span", "Span of the simply supported beam.", "mm", "L"),
            _opt("maximum_moment", "Design moment at midspan under the uniform load.", "kN*m", "M_max"),
            _opt("reduced_resistance", "Moment resistance of the section without the outer plate.", "kN*m", "M_r"),
        ),
        outputs=(
            Output("extension", "Least extension of the plate beyond the theoretical cut-off point.", "mm", "l_1"),
            Output("theoretical_distance", "Theoretical cut-off point, from each support.", "mm", "x_t"),
            Output("plate_end_distance", "Plate end, from each support.", "mm", "x_e"),
            Output("plate_length", "Length of the outer plate, centred on the span.", "mm", "L_p"),
            Output("thickness_ratio", "Outer plate thickness over inner plate thickness.", "1", "t/t_0"),
            Output("weld_ratio", "h_f/t.", "1", "h_f/t", intermediate=True),
            Output("moment_ratio", "M_r/M_max.", "1", "M_r/M_max", intermediate=True),
        ),
        formulas=(
            "h_f ≥ 0.75·t: l_1 ≥ b",
            "h_f < 0.75·t: l_1 ≥ 1.5·b",
            "x_t = L/2·(1 − √(1 − M_r/M_max))",
            "x_e = x_t − l_1, L_p = L − 2·x_e",
        ),
        assumptions=(
            "The cut-off point is for a simply supported beam under uniform load, with the plate centred on the span.",
            "For other loadings, find the theoretical point from the moment diagram and add the extension.",
        ),
        limitations=(
            "Plate ends without a transverse fillet weld are refused: the expression is missing from the public "
            "copy of the standard that was consulted.",
            "The welds within the extension must also develop the force in the plate; that check is not made here.",
            "Fatigue at the plate end is not checked.",
        ),
        sources=(GB_50017, STATICS),
        related=("mechanical/G-1217", "mechanical/G-5401", "mechanical/G-3607"),
        formula=_formula,
    )
)
