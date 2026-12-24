"""mechanical/R-1409 — Flange width of a T-beam that counts (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-1409"


def _formula(v, ctx):
    b, hf, h0, span = v["web_width"], v["slab_thickness"], v["effective_depth"], v["span"] * 1000.0
    edge, single = v["section"] == "inverted_L", v["beam"] == "separate"
    if edge and single:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the table has no value for a separate beam with a flange on one side.",
            hint="Count the web alone, or treat the beam as part of a ribbed floor if it is one.",
        )
    if hf >= h0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: slab_thickness must be below effective_depth.",
            hint="effective_depth counts from the top of the slab to the bars at the bottom of the beam.",
        )
    ratio = hf / h0
    values = {1: span / (6.0 if edge else 3.0)}
    result = {"thickness_ratio": ratio, "by_span": values[1]}
    if not single:
        if v["clear_distance"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a beam of a ribbed floor needs clear_distance.",
                hint="Clear distance between the webs of neighbouring beams.",
            )
        values[2] = b + v["clear_distance"] / (2.0 if edge else 1.0)
        result["by_distance"] = values[2]
    if single:
        times = 12.0 if ratio >= 0.1 else 6.0 if ratio >= 0.05 else 0.0
    else:
        times = None if ratio >= 0.1 or v["cross_ribs"] == "yes" else 5.0 if edge else 12.0
    if times is not None:
        values[3] = b + times * hf
        result["by_thickness"] = values[3]
    if v["actual_width"] is not None:
        if v["actual_width"] < b:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: actual_width must not be below web_width.",
                hint="Enter the whole width of the flange with the web in it.",
            )
        values[4] = v["actual_width"]
    governing = min(values, key=lambda k: values[k])
    width = values[governing]
    if width <= b:
        ctx.warn("no_flange", "No flange counts. Design the beam as a rectangle.")
        width = b
    result.update(
        {"flange_width": width, "overhang": (width - b) / (1.0 if edge else 2.0), "governing": float(governing)}
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Flange width of a T-beam that counts (GB/T 50010)",
        version="1.0.0",
        summary="Width of the compressed slab that works together with a concrete beam, the smallest of the values from the span, the clear distance of the beams and the thickness of the slab, to GB/T 50010, Table 5.2.4.",
        keywords=(
            "effective flange width",
            "T-beam",
            "L-beam",
            "slab as flange",
            "ribbed slab",
            "翼缘计算宽度",
            "有效翼缘宽度",
            "T形梁",
            "倒L形梁",
            "肋形梁",
            "楼板作翼缘",
            "GB 50010",
        ),
        inputs=(
            Param(
                "section",
                "T: slab on both sides, also for I-sections. inverted_L: slab on one side, as in an edge beam.",
                kind="choice",
                choices=("T", "inverted_L"),
                default="T",
                default_reason="beams inside a floor",
            ),
            Param(
                "beam",
                "ribbed_floor: beam that is cast with a slab. separate: single beam with its own flange.",
                kind="choice",
                choices=("ribbed_floor", "separate"),
                default="ribbed_floor",
                default_reason="most T-beams belong to a floor",
            ),
            positive("span", "Span of the beam for the calculation.", "m", "l_0"),
            positive("web_width", "Width of the web.", "mm", "b"),
            positive("slab_thickness", "Thickness of the slab or flange.", "mm", "h'_f"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            positive(
                "clear_distance",
                "Clear distance between the webs of neighbouring beams, for ribbed_floor.",
                "mm",
                "s_n",
                False,
            ),
            Param(
                "cross_ribs",
                "Whether cross ribs stand closer together than the main ribs. The limit from the slab thickness then falls away (note 2).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the limit stays, on the safe side",
            ),
            positive(
                "actual_width",
                "Real width of the flange, when it may be smaller than the rules allow.",
                "mm",
                "b_a",
                False,
            ),
        ),
        outputs=(
            Output("flange_width", "Width of the flange that counts, with the web.", "mm", "b'_f"),
            Output("overhang", "Part of the flange beside the web, on each side that has a slab.", "mm", "b_o"),
            Output("by_span", "Value from the span.", "mm", "b_1"),
            Output("by_distance", "Value from the clear distance.", "mm", "b_2"),
            Output("by_thickness", "Value from the thickness of the slab, if it is a limit.", "mm", "b_3"),
            Output("thickness_ratio", "Thickness of the slab over the effective depth.", "1", "r_f"),
            Output("governing", "Rule that decides: 1 span, 2 distance, 3 thickness, 4 real width.", "1", "k_g"),
        ),
        formulas=(
            "b'_f = min(b_1, b_2, b_3, b_a)",
            "b_1 = l_0/3; inverted L: l_0/6",
            "b_2 = b + s_n; inverted L: b + s_n/2; not for a separate beam",
            "r_f = h'_f/h_0",
            "ribbed floor: b_3 = b + 12·h'_f, inverted L: b + 5·h'_f, only for r_f < 0.1",
            "separate beam: b_3 = b + 12·h'_f for r_f ≥ 0.1, b + 6·h'_f for r_f ≥ 0.05, else b",
            "b_o = (b'_f − b)/2; inverted L: b'_f − b",
        ),
        assumptions=("The slab lies on the compressed side of the beam, as at the middle of a span.",),
        limitations=(
            SCOPE,
            "Over the supports of a continuous beam the slab is in tension and does not count as a flange.",
            "Slabs with haunches at the web may count a little wider (note 3); this is left out, on the safe side.",
            "If the flange of a separate beam may crack along the web, only the web counts (note 4).",
            "For the width of the slab in a composite steel beam use G-7501.",
        ),
        sources=(gb50010("5.2.4 and Table 5.2.4", "Width of the flange."),),
        related=(
            "mechanical/R-2001",
            "mechanical/R-2002",
            "mechanical/R-2402",
            "mechanical/C-1403",
        ),
        formula=_formula,
    )
)
