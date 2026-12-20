"""mechanical/G-7304 — purlins made continuous by overlaps or sleeves: moments with a rotational spring at each support."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7304"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

SPRING = Source(
    title="Three-moment equation with rotational springs at the internal supports",
    license_status="own_derivation",
    note="Equal spans under uniform load; the overlap or sleeve is a rotational spring k between the two spans: "
    "M_(i−1) + (4 + 6·E·I/(k·L))·M_i + M_(i+1) = −w·L²/2. For two spans M_sup = (w·L²/8)/(1 + 1.5·E·I/(k·L)). "
    "The stiffening of the overlapped length itself is ignored.",
)
EN_1993_1_3 = Source(
    title="EN 1993-1-3:2006 Eurocode 3 — Cold-formed members and sheeting",
    publisher="CEN",
    license_status="method_cited",
    section="10.1.3.4; 7.3(2)",
    note="Moments in purlins made continuous by overlaps or sleeves should account for the stiffness and "
    "moment-rotation characteristic of the overlap, its resistance to combined reaction and moment, and the "
    "resistance of the part outside it to combined shear and moment. The moment-rotation stiffness is obtained "
    "by test or from the maker. Slip in sleeves and overlaps is to be considered in deflections and moments.",
)


def support_moments(n: int, w: float, length: float, flex: float) -> list[float]:
    """Support moments (sagging positive); flex = 6·E·I/(k·L), 0 for full continuity."""
    m = n - 1
    a = [1.0] * m
    b = [4.0 + flex] * m
    c = [1.0] * m
    d = [-w * length**2 / 2.0] * m
    for i in range(1, m):
        k = a[i] / b[i - 1]
        b[i] -= k * c[i - 1]
        d[i] -= k * d[i - 1]
    x = [0.0] * m
    x[-1] = d[-1] / b[-1]
    for i in range(m - 2, -1, -1):
        x[i] = (d[i] - c[i] * x[i + 1]) / b[i]
    return [0.0, *x, 0.0]


def analyse(n, w, length, flex):
    ms = support_moments(n, w, length, flex)
    reactions = [0.0] * (n + 1)
    span_max = defl = 0.0
    shears = []
    for i in range(n):
        ml, mr = ms[i], ms[i + 1]
        vl = w * length / 2.0 + (mr - ml) / length
        shears.append((vl, vl - w * length))
        reactions[i] += vl
        reactions[i + 1] += w * length - vl
        x0 = vl / w
        if 0.0 < x0 < length:
            span_max = max(span_max, ml + vl * x0 - w * x0**2 / 2.0)
        for j in range(1, 400):
            x = length * j / 400.0
            defl = max(
                defl,
                w * x * (length**3 - 2 * length * x**2 + x**3) / 24.0
                + ml * x * (length - x) * (2 * length - x) / (6.0 * length)
                + mr * x * (length**2 - x**2) / (6.0 * length),
            )
    return ms, reactions, span_max, defl, shears


def _formula(v, ctx):
    n = int(v["number_of_spans"])
    length = v["span"]  # m
    w = v["load"]  # kN/m
    ei = v["elastic_modulus"] * v["second_moment"] * 1e-9  # kN·m²
    k = v.get("rotational_stiffness")
    flex = 0.0 if k is None else 6.0 * ei / (k * length)
    ms, reactions, span_m, _, shears = analyse(n, w, length, flex)
    ms_rigid = support_moments(n, w, length, 0.0)
    i_sup = min(range(n + 1), key=lambda i: ms[i])
    support_m = -ms[i_sup]
    out = {
        "support_moment": support_m,
        "span_moment": span_m,
        "end_reaction": reactions[0],
        "internal_reaction": max(reactions[1:-1]),
        "continuity_ratio": support_m / -min(ms_rigid),
    }
    lap = v.get("lap_length")
    if lap is not None:
        a = lap / 1000.0
        if a >= length / 2.0:
            raise CalcError(
                "invalid_value",
                "The overlap on each side reaches mid-span.",
                hint="Give the overlap length on one side of the support, less than half the span.",
            )
        # section at distance a to the left of the governing support (end of overlap in the span to its left)
        span_idx = i_sup - 1
        ml = ms[span_idx]
        vl = shears[span_idx][0]
        x = length - a
        out["lap_end_moment"] = -(ml + vl * x - w * x**2 / 2.0)
        out["lap_end_shear"] = abs(vl - w * x)
        mrd_out = v.get("moment_resistance_outside_lap")
        if mrd_out is not None:
            out["lap_end_moment_ratio"] = max(out["lap_end_moment"], 0.0) / mrd_out
    ws = v.get("service_load") or w
    _, _, _, unit_defl, _ = analyse(n, ws, length, flex)
    out["deflection"] = unit_defl / ei * 1000.0  # kN·m³/kN·m² → m → mm
    out["span_over_deflection"] = length * 1000.0 / out["deflection"]
    ratios = []
    for key, value, res in (
        ("support_moment_ratio", support_m, v.get("support_moment_resistance")),
        ("span_moment_ratio", span_m, v.get("span_moment_resistance")),
    ):
        if res is not None:
            out[key] = value / res
            ratios.append(value / res)
    if "lap_end_moment_ratio" in out:
        ratios.append(out["lap_end_moment_ratio"])
    if ratios and max(ratios) > 1.0:
        ctx.warn("resistance_exceeded", f"The largest moment ratio is {max(ratios):.2f}.")
    if k is None:
        ctx.warn("full_continuity", "No rotational stiffness given: the purlin is treated as fully continuous.")
    if v.get("deflection_limit") is not None:
        out["deflection_utilisation"] = out["deflection"] / (length * 1000.0 / v["deflection_limit"])
        if out["deflection_utilisation"] > 1.0:
            ctx.warn("deflection_exceeded", f"The deflection exceeds L/{v['deflection_limit']:g}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Semi-continuous purlins with overlaps or sleeves",
        version="1.0.0",
        summary=(
            "Moments, reactions and deflection of purlins over two to eight equal spans whose continuity comes "
            "from overlaps or sleeves, modelled as a rotational spring at each internal support. Shows how much "
            "of the fully continuous support moment the joint carries, and the moment and shear at the end of "
            "the overlap, where the single section must resist them (EN 1993-1-3 10.1.3.4)."
        ),
        keywords=(
            "purlin overlap",
            "sleeved purlin",
            "lapped purlin continuity",
            "semi-continuous purlin",
            "rotational stiffness overlap",
            "檩条搭接",
            "套管连续檩条",
            "檩条 半连续",
        ),
        inputs=(
            Param("span", "Span, equal for all spans.", unit="m", symbol="L", **_POS),
            Param(
                "number_of_spans", "Number of equal spans.", unit="1", symbol="n", hard_min=2, hard_max=8, whole=True
            ),
            Param("load", "Design uniform line load on the purlin.", unit="kN/m", symbol="w", **_POS),
            Param(
                "service_load",
                "Serviceability line load for the deflection; the design load if not given.",
                unit="kN/m",
                symbol="w_ser",
                required=False,
                **_POS,
            ),
            Param(
                "second_moment",
                "Second moment of area of the single purlin (effective at serviceability).",
                unit="mm**4",
                symbol="I",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                required=False,
                default=210000.0,
                default_reason="Structural steel.",
                **_POS,
            ),
            Param(
                "rotational_stiffness",
                "Moment-rotation stiffness of the overlap or sleeve, from tests or the maker.",
                unit="kN*m",
                symbol="k",
                required=False,
                **_POS,
            ),
            Param(
                "lap_length",
                "Overlap length on each side of the support.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "support_moment_resistance",
                "Moment resistance of the overlapped or sleeved part.",
                unit="kN*m",
                symbol="M_Rd,lap",
                required=False,
                **_POS,
            ),
            Param(
                "moment_resistance_outside_lap",
                "Moment resistance of the single purlin at the end of the overlap.",
                unit="kN*m",
                symbol="M_Rd",
                required=False,
                **_POS,
            ),
            Param(
                "span_moment_resistance",
                "Moment resistance in the span.",
                unit="kN*m",
                symbol="M_Rd,span",
                required=False,
                **_POS,
            ),
            Param(
                "deflection_limit",
                "Deflection limit as a span ratio.",
                unit="1",
                symbol="L/δ_lim",
                required=False,
                hard_min=1.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("support_moment", "Largest hogging moment at an internal support.", "kN*m", "M_sup"),
            Output("span_moment", "Largest sagging moment.", "kN*m", "M_span"),
            Output("end_reaction", "Reaction at an end support.", "kN", "R_end"),
            Output("internal_reaction", "Largest reaction at an internal support.", "kN", "R_int"),
            Output("continuity_ratio", "Support moment over the fully continuous value.", "1", "ρ"),
            Output("lap_end_moment", "Hogging moment at the end of the overlap (negative: sagging).", "kN*m", "M_a"),
            Output("lap_end_shear", "Shear at the end of the overlap.", "kN", "V_a"),
            Output("deflection", "Largest deflection under the serviceability load.", "mm", "δ"),
            Output("span_over_deflection", "L/δ.", "1", "L/δ"),
            Output("support_moment_ratio", "M_sup/M_Rd,lap.", "1", "η_sup"),
            Output("lap_end_moment_ratio", "M_a/M_Rd.", "1", "η_a"),
            Output("span_moment_ratio", "M_span/M_Rd,span.", "1", "η_span"),
            Output("deflection_utilisation", "Deflection over its limit.", "1", "δ/δ_lim"),
        ),  # fmt: skip
        formulas=(
            "M_(i−1) + (4 + 6·E·I/(k·L))·M_i + M_(i+1) = −w·L²/2",
            "n = 2:  M_sup = (w·L²/8)/(1 + 1.5·E·I/(k·L))",
            "M_a = M(x = L − a),   V_a = V(x = L − a)",
        ),
        assumptions=(
            "Equal spans, all fully loaded; linear rotational spring at every internal support; the extra "
            "stiffness of the double section in the overlap is ignored.",
        ),
        limitations=(
            "Non-linear moment-rotation behaviour, slip, pattern loading, unequal spans and lateral-torsional "
            "or free-flange stability are not covered; check them separately (G-7301, G-7302).",
        ),
        sources=(SPRING, EN_1993_1_3),
        related=("mechanical/G-7301", "mechanical/G-7302", "mechanical/G-7308"),
        formula=_formula,
    )
)
