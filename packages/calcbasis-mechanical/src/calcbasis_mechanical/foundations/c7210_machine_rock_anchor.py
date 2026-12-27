"""mechanical/C-7210 — Rock anchors of a machine foundation (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, not_negative, positive

CALC_ID = "mechanical/C-7210"
SCOPE = "Follows Appendix A of GB 50040-2020 for block foundations on sound rock."


def _formula(v, ctx):
    cage = v["kind"] == "cage"
    bar, hole = v["bar_diameter"], v["hole_diameter"]
    bars = v["bars_per_anchor"] if cage else 1.0
    if cage and bars is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: a cage needs bars_per_anchor.", hint="The standard uses 4 to 6 bars."
        )
    if cage:
        if not 4 <= bars <= 6 or not 12.0 <= bar <= 16.0:
            ctx.warn("cage_bars", "A cage should have 4 to 6 bars of 12 to 16 mm (A.0.2).")
        if not 100.0 <= hole <= 200.0:
            ctx.warn("hole_size", "The hole of a cage may be 100 to 200 mm wide (A.0.2).")
    elif hole < max(3.0 * bar, bar + 50.0) * (1.0 - 1e-9):
        ctx.warn("hole_size", "The hole should be three times as wide as the bar and at least 50 mm wider (A.0.3).")
    each = bars * math.pi / 4.0 * bar**2
    area = v["steel_ratio"] / 100.0 * v["length"] * v["width"] * 1e6
    strength = each * v["steel_strength"] / 1000.0
    by_area = math.ceil(area / each * (1.0 - 1e-9))
    by_bolts = math.ceil(v["bolt_strength"] / strength * (1.0 - 1e-9))
    needed = max(by_area, by_bolts, 1)
    least = max(6.0 * hole, 400.0) / 1000.0
    if least > 1.2 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: six hole diameters are more than the largest spacing of 1.2 m.",
            hint="Use a hole of 200 mm or less.",
        )
    edge = v["edge_clearance"] / 1000.0 + hole / 2000.0
    ranges, spans = [], []
    for side in (v["length"], v["width"]):
        span = side - 2.0 * edge
        if span < least * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the base is too small for two rows of anchors.",
                hint="The rows need six hole diameters, at least 400 mm, and 150 mm to the edge.",
            )
        spans.append(span)
        ranges.append((math.ceil(span / 1.2 * (1.0 - 1e-9)) + 1, math.floor(span / least * (1.0 + 1e-9)) + 1))
    (low_x, high_x), (low_y, high_y) = ranges
    if high_x * high_y < needed:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {needed} anchors do not fit; the base has room for {high_x * high_y}.",
            hint="Use thicker bars, more bars per hole or stronger steel.",
        )
    choices = []
    for nx in range(low_x, high_x + 1):
        ny = max(math.ceil(needed / nx), low_y)
        if ny <= high_y:
            choices.append((nx * ny, abs(spans[0] / (nx - 1) - spans[1] / (ny - 1)), nx, ny))
    if not choices:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no even grid keeps the spacing between {least:g} m and 1.2 m on both sides.",
            hint="Use a smaller hole, or change the length, the width or the edge clearance of the base.",
        )
    total, _, nx, ny = min(choices)
    return {
        "anchors_needed": float(needed),
        "anchor_count": float(total),
        "count_x": float(nx),
        "count_y": float(ny),
        "spacing_x": spans[0] / (nx - 1),
        "spacing_y": spans[1] / (ny - 1),
        "steel_needed": area,
        "steel_provided": total * each,
        "total_strength": total * strength,
        "rock_depth": (15.0 if cage else 20.0) * hole / 1000.0,
        "foundation_depth": 25.0 * bar,
        "least_spacing": least,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rock anchors of a machine foundation (GB 50040)",
        version="1.0.1",
        summary="Number, layout and least lengths of the anchors that tie a block foundation of a machine to rock, to GB 50040-2020, Appendix A.",
        keywords=(
            "compressor block on rock",
            "岩石上的压缩机基础",
            "rock anchor",
            "machine foundation",
            "anchor pile",
            "block foundation",
            "foundation on rock",
            "锚桩",
            "锚杆",
            "动力机器基础",
            "岩石地基",
            "锚桩基础",
            "锚杆基础",
            "主筋",
            "GB 50040",
        ),
        inputs=(
            Param(
                "kind",
                "cage: anchor pile with a cage of bars. bar: anchor with one bar.",
                kind="choice",
                choices=("cage", "bar"),
                default="cage",
                default_reason="the kind the standard names first",
            ),
            positive("length", "Length of the base.", "m", "L"),
            positive("width", "Width of the base.", "m", "B"),
            positive("bar_diameter", "Diameter of a main bar.", "mm", "d"),
            Param(
                "bars_per_anchor",
                "Main bars in the cage, 4 to 6.",
                unit="1",
                symbol="n_b",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
            positive("hole_diameter", "Diameter of the hole.", "mm", "D"),
            positive("steel_strength", "Design strength of the bars (C-1403).", "MPa", "f_y"),
            not_negative(
                "bolt_strength",
                "Total strength of the anchor bolts of the machine, which the anchors must reach.",
                "kN",
                "T_b",
            ),
            Param(
                "steel_ratio",
                "Steel of the anchors over the area of the base, 0.05 to 0.12 %.",
                unit="percent",
                symbol="ρ",
                hard_min=0.05,
                hard_max=0.12,
                default=0.12,
                default_reason="the upper end of the range",
            ),
            positive(
                "edge_clearance",
                "Clear distance from the hole to the edge of the base.",
                "mm",
                "c",
                default=150.0,
                default_reason="the least clear distance of the standard",
            ),
        ),
        outputs=(
            Output("anchor_count", "Number of anchors in the layout.", "1", "n"),
            Output("anchors_needed", "Number that strength and steel ratio need.", "1", "n_r"),
            Output("count_x", "Anchors along the length.", "1", "n_x"),
            Output("count_y", "Anchors along the width.", "1", "n_y"),
            Output("spacing_x", "Spacing along the length.", "m", "s_x"),
            Output("spacing_y", "Spacing along the width.", "m", "s_y"),
            Output("steel_needed", "Steel area from the steel ratio.", "mm**2", "A_r"),
            Output("steel_provided", "Steel area of the layout.", "mm**2", "A_s"),
            Output("total_strength", "Strength of all bars.", "kN", "T"),
            Output("rock_depth", "Least depth in the rock.", "m", "h_r"),
            Output("foundation_depth", "Least length of the bars in the foundation.", "mm", "h_f"),
            Output("least_spacing", "Least spacing.", "m", "s_min"),
        ),
        formulas=(
            "A_r = ρ·L·B",
            "a = n_b·π·d²/4, n_b = 1 for a single bar",
            "n_r = max(A_r/a, T_b/(a·f_y)), rounded up",
            "s_min = max(6·D, 400 mm), s_max = 1200 mm",
            "s_x = (L − 2·c − D)/(n_x − 1), s_y = (B − 2·c − D)/(n_y − 1)",
            "n = n_x·n_y, at least n_r, A_s = n·a, T = n·a·f_y",
            "h_r = 15·D for a cage, 20·D for a single bar",
            "h_f = 25·d",
        ),
        assumptions=("The anchors form a full grid over the base, with the fewest anchors that meet all rules.",),
        limitations=(
            SCOPE,
            "The rock must be sound: more than 30 MPa saturated strength without clay seams, or grouted until it is nearly whole (A.0.1).",
            "For wall and frame foundations the anchors must reach the strength of the main bars in the walls or columns above them (A.0.8). This layout is for blocks.",
            "Use ribbed hot rolled bars and fine concrete of C30 or more in clean holes.",
            "The pull of single anchors under a moment, and the bond to the rock, need their own check (C-7201).",
        ),
        sources=(gb50040("Appendix A", "Anchors of machine foundations in rock."),),
        related=(
            "mechanical/C-7201",
            "mechanical/C-8101",
            "mechanical/C-8701",
        ),
        formula=_formula,
    )
)
