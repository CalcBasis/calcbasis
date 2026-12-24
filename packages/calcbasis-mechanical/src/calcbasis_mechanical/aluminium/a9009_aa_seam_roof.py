"""mechanical/A-9009 — standing seam roofing (US 1971)."""

from __future__ import annotations

from math import ceil

from calcbasis import Calculation, Output, Source, register

from ._en1999 import EPS, choice, outside, passes, positive

CALC_ID = "mechanical/A-9009"
INCH = 25.4


def _formula(v, ctx):
    spacing, sheet, run = v["seam_spacing"], v["sheet_length"], v["run_length"]
    if v["slope"] < 0.25 * (1.0 - EPS):
        raise outside(CALC_ID, "the roof is flatter than 3 in 12.", "Use a roofing system made for flat slopes.")
    if spacing > 26.0 * INCH * (1.0 + EPS):
        raise outside(CALC_ID, "the seams are more than 26 in (660 mm) apart.", "Use narrower pans.")
    wall = 0.024 if spacing <= 20.0 * INCH * (1.0 + EPS) else 0.032
    if v["building"] == "other":
        wall = 0.032
    wall *= INCH
    use = wall / v["thickness"]
    if sheet > 120.0 * INCH * (1.0 + EPS):
        ctx.warn("sheet_too_long", "The sheets are longer than 10 ft (3048 mm).")
    sliding = run > 360.0 * INCH * (1.0 + EPS)
    if sliding:
        ctx.warn(
            "sliding_cleats",
            "The run is longer than 30 ft (9144 mm). Fixed cleats would work loose: use sliding cleats where the length on one side of the middle exceeds 15 ft.",
        )
    steep = v["slope"] >= 0.5 * (1.0 - EPS)
    passes(ctx, use, "The sheet thickness")
    return {
        "least_thickness": wall,
        "utilization": use,
        "pan_width": spacing - 0.125 * INCH,
        "cleats_per_seam": float(ceil(run / (12.0 * INCH) * (1.0 - EPS)) + 1),
        "sheets_per_run": float(ceil(run / sheet * (1.0 - EPS))),
        "sliding_cleats": float(sliding),
        "sealed_cross_seams": float(not steep),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Standing seam roofing of aluminium sheet, thickness and cleats (US 1971)",
        version="1.0.0",
        summary=(
            "Least sheet thickness, pan width, number of cleats and the limits of slope and length for "
            "folded aluminium roofs, by the US specification for sheet metal work of 1971."
        ),
        keywords=(
            "standing seam aluminium roof sheet thickness",
            "aluminum roofing cleat spacing pan width",
            "Aluminum Association sheet metal work in building construction 1971",
            "铝板 立边咬合 屋面 板厚",
            "美标 铝屋面 固定件间距 1971",
        ),
        inputs=(
            choice("building", "residential for homes, other for all other buildings.", "residential", "other"),
            positive("slope", "Slope of the roof as rise over run.", "1", "s_r"),
            positive("seam_spacing", "Distance of the standing seams, centre to centre.", "mm", "a"),
            positive("thickness", "Nominal thickness of the sheet.", "mm", "t"),
            positive("run_length", "Straight length of roofing along the slope.", "mm", "L"),
            positive(
                "sheet_length",
                "Length of one sheet.",
                "mm",
                "L_s",
                default=3048.0,
                default_reason="10 ft, the longest sheet the specification allows.",
            ),
        ),
        outputs=(
            Output("least_thickness", "Least nominal thickness.", "mm", "t_min"),
            Output("utilization", "Least thickness over chosen thickness; at most 1.", "1", "U"),
            Output("pan_width", "Width of the pan between the seams.", "mm", "a_p"),
            Output("cleats_per_seam", "Cleats along one seam.", "1", "n_c"),
            Output("sheets_per_run", "Sheets along the slope, without laps.", "1", "n_s"),
            Output("sliding_cleats", "1 if sliding cleats are needed.", "1", "k_s"),
            Output("sealed_cross_seams", "1 if the cross seams need a locking strip or sealant.", "1", "k_d"),
        ),
        formulas=(
            ("t_min = 0.024 in up to a = 20 in, 0.032 in up to 26 in; at least 0.032 in if not residential"),
            "a_p = a − 1/8 in",
            "n_c = L/(12 in) rounded up, plus 1",
            "n_s = L/L_s rounded up, L_s ≤ 10 ft",
            "s_r ≥ 3/12; below 6/12 the cross seams get a locking strip or sealant",
            "L ≤ 30 ft with fixed cleats",
        ),
        assumptions=(
            ("The sheet is alloy 3003-H14 or one of the listed alternatives, laid on a wood deck or nailers."),
            "Cleats are at least 2 in wide and of the same sheet.",
        ),
        limitations=(
            "This is an old edition from 1971, for reference only.",
            "Wind uplift is not checked. In windy places the cleats need a calculation or tests.",
            "For the movement by heat see mechanical/A-9010.",
        ),
        sources=(
            Source(
                title="Specifications for Aluminum Sheet Metal Work in Building Construction (Aluminum Construction Manual, section 5), second edition, 1971",
                publisher="The Aluminum Association",
                license_status="method_cited",
                section="2.1, 5.1 to 5.6 and table 1",
                note="Rules for standing seam roofing. Method cited; text not reproduced. Read from the public copy at law.resource.org on 2026-12-24.",
            ),
        ),
        related=(
            "mechanical/A-9010",
            "mechanical/A-9008",
        ),
        formula=_formula,
    )
)
