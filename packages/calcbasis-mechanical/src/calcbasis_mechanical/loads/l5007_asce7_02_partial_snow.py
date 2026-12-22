"""mechanical/L-5007 — partial snow loading of continuous beams, ASCE 7-02 7.5.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition
from .l1218_pattern_live_load import span_max

CALC_ID = "mechanical/L-5007"

MAX_SPANS = 10


def beam_moments(spans, loads, left, right):
    """Support moments (hogging negative) with known end moments; three-moment equation, constant EI."""
    n = len(spans)
    m = [left] + [0.0] * (n - 1) + [right]
    if n == 1:
        return m
    b, c, d = [], [], []
    for i in range(1, n):
        li, lj = spans[i - 1], spans[i]
        rhs = -(loads[i - 1] * li**3 + loads[i] * lj**3) / 4.0
        if i == 1:
            rhs -= li * left
        if i == n - 1:
            rhs -= lj * right
        diag = 2.0 * (li + lj)
        if b:
            f = li / b[-1]
            diag -= f * c[-1]
            rhs -= f * d[-1]
        b.append(diag)
        c.append(lj)
        d.append(rhs)
    for i in range(n - 1, 0, -1):
        m[i] = (d[i - 1] - (c[i - 1] * m[i + 1] if i < n - 1 else 0.0)) / b[i - 1]
    return m


def cases(n):
    """Load factors per span: balanced, then cases 1, 2 and 3 of Figure 7-4."""
    out = [("balanced", [1.0] * n)]
    if n == 1:
        return out
    for end in (0, n - 1):
        out.append(("1", [1.0 if i == end else 0.5 for i in range(n)]))
        out.append(("2", [0.5 if i == end else 1.0 for i in range(n)]))
    for j in range(n - 1):
        out.append(("3", [1.0 if i in (j, j + 1) else 0.5 for i in range(n)]))
    return out


def _formula(v, ctx):
    spans = [r["length"] for r in v["spans"]]
    left, right = v["left_cantilever"], v["right_cantilever"]
    total = ([left] if left > 0.0 else []) + spans + ([right] if right > 0.0 else [])
    if len(total) < 2:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a single span has no partial load cases.",
            hint="Give two or more spans, or a cantilever.",
        )
    w, first = v["snow_load"] * v["tributary_width"], 1 if left > 0.0 else 0
    sag, hog, reaction = {}, {}, 0.0
    for name, share in cases(len(total)):
        loads = [w * s for s in share]
        inner = loads[first : first + len(spans)]
        ml = -loads[0] * left**2 / 2.0
        mr = -loads[-1] * right**2 / 2.0
        m = beam_moments(spans, inner, ml, mr)
        top = max(span_max(a, q, m[i], m[i + 1]) for i, (a, q) in enumerate(zip(spans, inner, strict=True)))
        low = -min(m)
        for i in range(len(spans) + 1):
            r = loads[0] * left if i == 0 else 0.0
            if i == len(spans):
                r += loads[-1] * right
            if i > 0:
                r += inner[i - 1] * spans[i - 1] / 2.0 + (m[i - 1] - m[i]) / spans[i - 1]
            if i < len(spans):
                r += inner[i] * spans[i] / 2.0 + (m[i + 1] - m[i]) / spans[i]
            reaction = max(reaction, r)
        sag[name], hog[name] = max(top, sag.get(name, 0.0)), max(low, hog.get(name, 0.0))
    out = {
        "span_moment": max(sag.values()),
        "support_moment": max(hog.values()),
        "support_reaction": reaction,
        "span_moment_balanced": sag["balanced"],
        "support_moment_balanced": hog["balanced"],
        "line_load": w,
    }
    a, b = max(sag, key=sag.get), max(hog, key=hog.get)
    ctx.warn(
        "governing_cases",
        f"Largest span moment: {'balanced load' if a == 'balanced' else 'case ' + a}; largest support moment: {'balanced load' if b == 'balanced' else 'case ' + b}.",
    )
    warn_edition(ctx)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Partial snow loading of continuous roof beams (ASCE 7-02)",
        version="1.0.0",
        summary="Largest moments and support reaction of a continuous roof beam or purlin under the partial snow load cases of ASCE 7-02: full and half balanced snow on selected spans, with cantilevers.",
        keywords=(
            "ASCE 7-02",
            "partial loading snow",
            "continuous purlin snow",
            "half balanced snow load",
            "cantilever roof beam",
            "pattern snow load",
            "美标雪荷载",
            "局部加载",
            "连续檩条",
            "半跨雪",
            "悬挑",
        ),
        inputs=(
            Param(
                "snow_load",
                "Balanced snow load on the roof (mechanical/L-5005).",
                unit="kN/m^2",
                symbol="p_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tributary_width",
                "Width of roof carried by the beam.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spans",
                "Spans between supports from left to right; constant EI.",
                kind="table",
                fields=(Param("length", "Span length.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),),
                min_rows=1,
                max_rows=MAX_SPANS,
            ),
            Param(
                "left_cantilever",
                "Cantilever beyond the first support; it counts as a span.",
                unit="m",
                symbol="a_l",
                hard_min=0.0,
                default=0.0,
                default_reason="No cantilever.",
            ),
            Param(
                "right_cantilever",
                "Cantilever beyond the last support; it counts as a span.",
                unit="m",
                symbol="a_r",
                hard_min=0.0,
                default=0.0,
                default_reason="No cantilever.",
            ),
        ),
        outputs=(
            Output("span_moment", "Largest sagging moment over all cases.", "kN*m", "M_span"),
            Output("support_moment", "Largest hogging moment over all cases (magnitude).", "kN*m", "M_sup"),
            Output("support_reaction", "Largest support reaction over all cases.", "kN", "R_max"),
            Output("span_moment_balanced", "Largest sagging moment, balanced snow.", "kN*m", "M_span,b"),
            Output("support_moment_balanced", "Largest hogging moment, balanced snow.", "kN*m", "M_sup,b"),
            Output("line_load", "Balanced snow load per length of beam.", "kN/m", "w_s"),
        ),
        formulas=(
            "w_s = p_s b",
            "case 1: w_s on one exterior span, w_s/2 on all others",
            "case 2: w_s/2 on one exterior span, w_s on all others",
            "case 3: w_s on two adjacent spans, w_s/2 on all others (n − 1 combinations)",
            "M_{i−1} L_i + 2 M_i (L_i + L_{i+1}) + M_{i+1} L_{i+1} = −(w_i L_i³ + w_{i+1} L_{i+1}³)/4",
        ),
        assumptions=(
            "Supports do not settle and the bending stiffness is constant.",
            "The balanced load on all spans is compared as well.",
        ),
        limitations=(
            "Partial loading is not needed for members perpendicular to the ridge of gable roofs steeper than 70/W + 0.5 degrees (W in ft).",
            "Snow only: add the dead load separately.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "7.5, 7.5.1, Figure 7-4",
                "The three partial load cases; a cantilever counts as a span. The three-moment equation is standard structural analysis.",
            ),
        ),
        related=(
            "mechanical/L-5005",
            "mechanical/L-1218",
        ),
        formula=_formula,
    )
)
