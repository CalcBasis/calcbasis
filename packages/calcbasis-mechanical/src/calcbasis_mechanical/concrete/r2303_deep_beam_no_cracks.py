"""mechanical/R-2303 — Deep beam without inclined cracks (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-2303"


def _formula(v, ctx):
    b, h, h0, span = v["width"], v["height"], v["effective_depth"], v["span"] * 1000.0
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover and half of the zone with the bars.",
        )
    ratio = span / h
    top = 2.0 if v["system"] == "simple" else 2.5
    if ratio > top * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a span of {ratio:.4g} times the height is not a deep beam.",
            hint="A simple beam is deep up to 2, a continuous beam up to 2.5 times the height.",
        )
    ftk = CONCRETE[v["concrete"]][2]
    limit = 0.5 * ftk * b * h0
    force = v["shear"] * 1000.0
    slim = (h if ratio >= 1.0 else span) / b
    least = max(140.0, (h if ratio >= 1.0 else span) / 25.0)
    if force > limit * (1.0 + 1e-9):
        ctx.warn("cracks_expected", "Inclined cracks can open in service. Then check the shear strength with R-2302.")
    if b < least * (1.0 - 1e-9):
        ctx.warn("too_thin", "The beam is thinner than G.0.7 allows. It can buckle sideways.")
    return {
        "crack_free_shear": limit / 1000.0,
        "utilization": 100.0 * force / limit,
        "needed_width": max(force / (0.5 * ftk * h0), least),
        "slimness": slim,
        "least_width": least,
        "span_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Deep beam without inclined cracks (GB/T 50010)",
        version="1.0.0",
        summary="Checks whether a deep concrete beam stays free of inclined cracks in service, and whether it is thick enough, to GB/T 50010, G.0.5 and G.0.7.",
        keywords=(
            "deep beam",
            "inclined crack",
            "shear crack",
            "slenderness",
            "least width",
            "GB 50010",
            "深梁",
            "斜裂缝",
            "抗裂验算",
            "截面宽度",
            "高厚比",
        ),
        inputs=(
            positive("shear", "Shear force in service, from characteristic loads.", "kN", "V_k"),
            Param(
                "system",
                "simple: one span on two supports. continuous: more spans.",
                kind="choice",
                choices=("simple", "continuous"),
                default="simple",
                default_reason="one span",
            ),
            positive("span", "Span of the beam.", "m", "l_0"),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth",
                "Distance from the compressed edge to the centre of the tension bars. Often 0.9 times the height in the span.",
                "mm",
                "h_0",
            ),
            CONCRETE_GRADE,
        ),
        outputs=(
            Output("crack_free_shear", "Largest shear force without inclined cracks.", "kN", "V_cr"),
            Output("utilization", "Shear force over this value.", "percent", "η"),
            Output("needed_width", "Width that keeps the beam free of cracks and stiff enough.", "mm", "b_req"),
            Output("slimness", "Height, or for a short span the span, over the width. At most 25.", "1", "λ_b"),
            Output("least_width", "Least width of G.0.7.", "mm", "b_min"),
            Output("span_ratio", "Span over the height.", "1", "r_l"),
        ),
        formulas=(
            "V_cr = 0.5·f_tk·b·h_0",
            "η = V_k/V_cr",
            "r_l = l_0/h",
            "r_l ≥ 1: λ_b = h/b, b_min = max(140 mm, h/25)",
            "r_l < 1: λ_b = l_0/b, b_min = max(140 mm, l_0/25)",
            "b_req = max(V_k/(0.5·f_tk·h_0), b_min)",
        ),
        assumptions=("If the shear force stays below V_cr, the code asks for no check of the shear strength.",),
        limitations=(
            SCOPE,
            "For deep beams: up to twice the height for one span and 2.5 times the height for more spans.",
            "The mesh of R-2304 is needed in every case.",
        ),
        sources=(
            gb50010("G.0.5", "Condition for no inclined cracks."),
            gb50010("G.0.7", "Least width."),
            gb50010("2.1.11", "Which beams are deep."),
        ),
        related=(
            "mechanical/R-2302",
            "mechanical/R-2304",
            "mechanical/R-2301",
        ),
        formula=_formula,
    )
)
