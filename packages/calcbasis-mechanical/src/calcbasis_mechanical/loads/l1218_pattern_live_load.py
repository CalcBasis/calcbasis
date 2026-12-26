"""mechanical/L-1218 — pattern (checkerboard) arrangement of imposed load on a continuous beam, EN 1991-1-1 6.2."""

from __future__ import annotations

from itertools import product

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_live_sources import en1991_1_1

CALC_ID = "mechanical/L-1218"
MAX_SPANS = 8


def support_moments(spans: list[float], loads: list[float]) -> list[float]:
    """Support moments (hogging negative) of a continuous beam on pinned supports, constant EI, uniform loads.

    Clapeyron's three-moment equation, solved with the Thomas algorithm; the end supports carry no moment.
    """
    n = len(spans)
    m = [0.0] * (n + 1)
    if n == 1:
        return m
    a, b, c, d = [], [], [], []
    for i in range(1, n):
        li, lj = spans[i - 1], spans[i]
        a.append(li)
        b.append(2.0 * (li + lj))
        c.append(lj)
        d.append(-(loads[i - 1] * li**3 + loads[i] * lj**3) / 4.0)
    k = len(b)
    for i in range(1, k):
        f = a[i] / b[i - 1]
        b[i] -= f * c[i - 1]
        d[i] -= f * d[i - 1]
    x = [0.0] * k
    x[-1] = d[-1] / b[-1]
    for i in range(k - 2, -1, -1):
        x[i] = (d[i] - c[i] * x[i + 1]) / b[i]
    m[1:n] = x
    return m


def span_max(length: float, w: float, m_left: float, m_right: float) -> float:
    """Largest bending moment along one span (sagging positive)."""
    best = max(m_left, m_right)
    if w > 0.0:
        x0 = length / 2.0 + (m_right - m_left) / (w * length)
        if 0.0 < x0 < length:
            best = max(best, m_left * (1 - x0 / length) + m_right * x0 / length + w * x0 * (length - x0) / 2.0)
    return best


def envelope(spans: list[float], g: float, q: float):
    """Max sagging per span and max hogging per interior support over all 2^n imposed-load patterns."""
    n = len(spans)
    sag = [(-1e300, ())] * n
    hog = [(1e300, ())] * (n + 1)
    for pattern in product((0, 1), repeat=n):
        w = [g + q * p for p in pattern]
        m = support_moments(spans, w)
        for j in range(n):
            s = span_max(spans[j], w[j], m[j], m[j + 1])
            if s > sag[j][0] + 1e-12:
                sag[j] = (s, pattern)
        for i in range(1, n):
            if m[i] < hog[i][0] - 1e-12:
                hog[i] = (m[i], pattern)
    return sag, hog


def _loaded(pattern) -> str:
    return ", ".join(str(i + 1) for i, p in enumerate(pattern) if p) or "none"


def _relieved(spans: list[float], v, q: float, sag, hog) -> list[str]:
    """Reported moments that are larger with γ_G = 1.0 than with the factor given: the permanent load relieves them."""
    n = len(spans)
    sag_low, hog_low = envelope(spans, v["dead_load"], q)
    pairs = [("the largest span moment", max(s for s, _ in sag), max(s for s, _ in sag_low))]
    if n > 1:
        pairs.append(
            ("the largest support moment", -min(h for h, _ in hog[1:n]), -min(h for h, _ in hog_low[1:n]))
        )  # fmt: skip
    if v["target_span"] is not None:
        j = int(v["target_span"])
        pairs.append((f"the moment in span {j}", sag[j - 1][0], sag_low[j - 1][0]))
    if v["target_support"] is not None:
        i = int(v["target_support"])
        pairs.append((f"the moment at support {i}", -hog[i][0], -hog_low[i][0]))
    return [f"{name} is {low:.4g} kN·m" for name, high, low in pairs if low > high + 1e-9 * max(1.0, abs(low))]


def _formula(v, ctx):
    spans = [r["length"] for r in v["spans"]]
    n = len(spans)
    g = v["dead_load"] * v["gamma_g"]
    q = v["imposed_load"] * v["gamma_q"]
    sag, hog = envelope(spans, g, q)
    full = support_moments(spans, [g + q] * n)
    out = {"max_span_moment": max(s for s, _ in sag)}
    if n > 1:
        out["max_support_moment"] = -min(h for h, _ in hog[1:n])
    if v["target_span"] is not None:
        j = int(v["target_span"])
        if j > n:
            raise CalcError("invalid_value", f"{CALC_ID}: span {j} is beyond the {n} listed.",
                            hint="target_span counts the spans from 1.")  # fmt: skip
        s, pat = sag[j - 1]
        out["span_moment"] = s
        out["span_moment_all_loaded"] = span_max(spans[j - 1], g + q, full[j - 1], full[j])
        if q > 0.0:
            ctx.warn("span_pattern", f"Largest moment in span {j}: imposed load on spans {_loaded(pat)}.")
    if v["target_support"] is not None:
        i = int(v["target_support"])
        if not 1 <= i <= n - 1:
            raise CalcError("invalid_value", f"{CALC_ID}: interior supports are numbered 1 to {n - 1}.",
                            hint="Support i lies between span i and span i + 1.")  # fmt: skip
        h, pat = hog[i]
        out["support_moment"] = -h
        out["support_moment_all_loaded"] = -full[i]
        if q > 0.0:
            ctx.warn("support_pattern", f"Largest hogging at support {i}: imposed load on spans {_loaded(pat)}.")
    if v["gamma_g"] > 1.0:
        relieved = _relieved(spans, v, q, sag, hog)
        if relieved:
            ctx.warn("permanent_load_relieves", f"With γ_G = 1.0, {' and '.join(relieved)}, more than with the "
                     f"γ_G = {v['gamma_g']:g} given. The permanent load relieves here: run again with the factor "
                     "for a favourable permanent load and use the larger moment.")  # fmt: skip
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pattern loading of imposed load on continuous beams",
        version="1.0.1",
        summary=(
            "Places the imposed load as a free action on the most unfavourable spans of a continuous beam (EN "
            "1991-1-1 6.2.1(1)P): every on/off pattern of up to 8 spans is solved with the three-moment equation "
            "to give the largest span and support moments, the governing pattern, and the all-spans-loaded value "
            "for comparison."
        ),
        keywords=(
            "pattern loading",
            "checkerboard",
            "continuous beam",
            "free action",
            "活荷载不利布置",
            "隔跨布置",
            "连续梁",
            "最不利布置",
        ),  # fmt: skip
        inputs=(
            Param(
                "spans",
                "Span lengths from left to right; pinned supports, constant EI.",
                kind="table",
                fields=(Param("length", "Span length.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),),
                min_rows=1,
                max_rows=MAX_SPANS,
            ),  # fmt: skip
            Param("dead_load", "Permanent load on every span.", unit="kN/m", symbol="g", hard_min=0.0),
            Param("imposed_load", "Imposed load placed span by span.", unit="kN/m", symbol="q", hard_min=0.0),
            Param(
                "gamma_g",
                "Partial factor on the permanent load.",
                unit="1",
                symbol="γ_G",
                default=1.0,
                default_reason="Characteristic effects unless a factor is given.",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "gamma_q",
                "Partial factor on the imposed load.",
                unit="1",
                symbol="γ_Q",
                default=1.0,
                default_reason="Characteristic effects unless a factor is given.",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "target_span", "Span to report (1 = leftmost).", unit="1", whole=True, required=False, hard_min=1.0
            ),  # fmt: skip
            Param(
                "target_support",
                "Interior support to report (support i between spans i and i + 1).",
                unit="1",
                whole=True,
                required=False,
                hard_min=1.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("max_span_moment", "Largest sagging moment in any span.", "kN*m", "M_{span,max}"),
            Output(
                "max_support_moment",
                "Largest hogging moment at any interior support (magnitude).",
                "kN*m",
                "M_{sup,max}",
            ),  # fmt: skip
            Output("span_moment", "Largest sagging moment in the target span.", "kN*m", "M_{span}"),
            Output(
                "support_moment", "Largest hogging moment at the target support (magnitude).", "kN*m", "M_{sup}"
            ),  # fmt: skip
            Output(
                "span_moment_all_loaded",
                "Target span moment with every span loaded.",
                "kN*m",
                "M_{span,all}",
                intermediate=True,
            ),  # fmt: skip
            Output(
                "support_moment_all_loaded",
                "Target support moment with every span loaded.",
                "kN*m",
                "M_{sup,all}",
                intermediate=True,
            ),  # fmt: skip
        ),
        formulas=(
            "M_{i−1} L_i + 2 M_i (L_i + L_{i+1}) + M_{i+1} L_{i+1} = −(w_i L_i³ + w_{i+1} L_{i+1}³)/4",
            "w_j = γ_G g + γ_Q q p_j, p_j ∈ {0, 1}; envelope over all 2^n patterns",
        ),
        assumptions=("Pinned end supports, no settlement, constant EI, uniform load over whole spans.",),
        limitations=(
            f"At most {MAX_SPANS} spans; cantilevers and fixed ends are not covered.",
            "One factor γ_G acts on the permanent load of every span. Where the permanent load relieves a moment, as "
            "it can in a short span beside a long one, a second run with the favourable factor (often 1.0) governs; "
            "a warning says so. Hogging within a span is not reported.",
        ),
        sources=(
            en1991_1_1(
                "6.2.1(1)P, (2), (3)P; 6.2.2(1)",
                "Imposed load is a free action at the most unfavourable part of the influence area; the "
                "concentrated load is checked separately; for columns and walls, at all unfavourable "
                "locations. The three-moment equation (Clapeyron) is standard structural analysis, "
                "derived here, not quoted from the standard.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-1107", "mechanical/L-1206"),
        formula=_formula,
    )
)
