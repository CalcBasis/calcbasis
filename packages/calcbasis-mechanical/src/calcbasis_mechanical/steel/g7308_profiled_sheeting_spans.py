"""mechanical/G-7308 — profiled sheeting over equal spans: moments, reactions, deflection and EN 1993-1-3 checks."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7308"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

BEAM = Source(
    title="Continuous beam on equal spans under uniform load: three-moment equation (Clapeyron)",
    license_status="public_domain",
    note="M_(i−1) + 4·M_i + M_(i+1) = −w·L²/2 with zero moment at the end supports; span moments, reactions and "
    "deflections follow from statics and the elastic curve of each span under its end moments.",
)
EN_1993_1_3 = Source(
    title="EN 1993-1-3:2006 Eurocode 3 — Cold-formed members and sheeting",
    publisher="CEN",
    license_status="method_cited",
    section="6.1.11 (6.28a) to (6.28c); 7.3",
    note="At an internal support M_Ed/M_c,Rd ≤ 1, F_Ed/R_w,Rd ≤ 1 and M_Ed/M_c,Rd + F_Ed/R_w,Rd ≤ 1.25. "
    "Deflections by elastic analysis with the effective section at serviceability (7.3). The resistances "
    "per metre width come from calculation (G-7007, G-7008) or from tests.",
)


def support_moments(n: int, w: float, length: float) -> list[float]:
    """Support moments (sagging positive) of n equal spans under w, by the three-moment equation."""
    if n == 1:
        return [0.0, 0.0]
    m = n - 1  # unknown internal support moments
    a = [1.0] * m
    b = [4.0] * m
    c = [1.0] * m
    d = [-w * length**2 / 2.0] * m
    for i in range(1, m):  # Thomas algorithm
        k = a[i] / b[i - 1]
        b[i] -= k * c[i - 1]
        d[i] -= k * d[i - 1]
    x = [0.0] * m
    x[-1] = d[-1] / b[-1]
    for i in range(m - 2, -1, -1):
        x[i] = (d[i] - c[i] * x[i + 1]) / b[i]
    return [0.0, *x, 0.0]


def analyse(n: int, w: float, length: float, ei: float = 1.0):
    """Largest span moment, support moments, reactions and largest deflection (deflection in units of w·L⁴/EI)."""
    ms = support_moments(n, w, length)
    reactions = [0.0] * (n + 1)
    span_max = 0.0
    defl = 0.0
    for i in range(n):
        ml, mr = ms[i], ms[i + 1]
        vl = w * length / 2.0 + (mr - ml) / length
        reactions[i] += vl
        reactions[i + 1] += w * length - vl
        x0 = vl / w
        if 0.0 < x0 < length:
            span_max = max(span_max, ml + vl * x0 - w * x0**2 / 2.0)
        for j in range(1, 400):
            x = length * j / 400.0
            d = (
                w * x * (length**3 - 2 * length * x**2 + x**3) / 24.0
                + ml * x * (length - x) * (2 * length - x) / (6.0 * length)
                + mr * x * (length**2 - x**2) / (6.0 * length)
            ) / ei
            defl = max(defl, d)
    return ms, reactions, span_max, defl


def _formula(v, ctx):
    n = int(v["number_of_spans"])
    length = v["span"]
    w = v["load"]
    ms, reactions, span_m, _ = analyse(n, w, length)
    support_m = -min(ms)
    end_r = reactions[0]
    int_r = max(reactions[1:-1]) if n > 1 else None
    out = {
        "span_moment": span_m,
        "support_moment": support_m if n > 1 else None,
        "end_reaction": end_r,
        "internal_reaction": int_r,
    }
    ws = v.get("service_load") or w
    # per metre width: q [kN/m² × 1 m = N/mm], L [mm], E·I [N·mm²]
    _, _, _, unit_defl = analyse(n, 1.0, 1.0)
    deflection = unit_defl * ws * (length * 1e3) ** 4 / (v["elastic_modulus"] * v["second_moment"])
    out["deflection"] = deflection
    out["span_over_deflection"] = length * 1e3 / deflection
    ratios = []
    if v.get("deflection_limit") is not None:
        r = deflection / (length * 1e3 / v["deflection_limit"])
        out["deflection_utilisation"] = r
        if r > 1.0:
            ctx.warn("deflection_exceeded", f"The deflection exceeds L/{v['deflection_limit']:g}.")
    mc_span = v.get("span_moment_resistance")
    if mc_span is not None:
        ratios.append(span_m / mc_span)
        out["span_moment_ratio"] = span_m / mc_span
    rw_end = v.get("end_bearing_resistance")
    if rw_end is not None:
        ratios.append(end_r / rw_end)
        out["end_bearing_ratio"] = end_r / rw_end
    if n > 1:
        mc_sup, rw_int = v.get("support_moment_resistance"), v.get("internal_bearing_resistance")
        if mc_sup is not None:
            out["support_moment_ratio"] = support_m / mc_sup
            ratios.append(support_m / mc_sup)
        if rw_int is not None:
            out["internal_bearing_ratio"] = int_r / rw_int
            ratios.append(int_r / rw_int)
        if mc_sup is not None and rw_int is not None:
            inter = support_m / mc_sup + int_r / rw_int
            out["interaction"] = inter
            ratios.append(inter / 1.25)
            if inter > 1.25:
                ctx.warn("interaction_fails", f"M/M_c,Rd + F/R_w,Rd = {inter:.2f} exceeds 1.25 (6.28c).")
    elif v.get("support_moment_resistance") is not None or v.get("internal_bearing_resistance") is not None:
        raise CalcError(
            "invalid_value",
            "A single span has no internal support.",
            hint="Leave out the internal support resistances, or give two or more spans.",
        )
    if ratios:
        out["utilisation"] = max(ratios)
        if max(ratios) > 1.0:
            ctx.warn("resistance_exceeded", f"The largest strength ratio is {max(ratios):.2f}.")
    else:
        ctx.warn("strength_not_checked", "No resistances given: only the action effects and deflection are reported.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Profiled sheeting on equal spans (EN 1993-1-3)",
        version="1.0.0",
        summary=(
            "Bending moments, support reactions and deflection of profiled steel sheeting or a deck over one to "
            "eight equal spans under a uniform load, by elastic continuous-beam analysis, with the checks of "
            "EN 1993-1-3: span and support moments against M_c,Rd, reactions against the web crippling "
            "resistance R_w,Rd, and the moment-reaction interaction (6.28c) at internal supports."
        ),
        keywords=(
            "profiled sheeting",
            "trapezoidal sheeting",
            "metal deck span",
            "continuous sheeting",
            "EN 1993-1-3",
            "压型钢板",
            "压型钢板 多跨 挠度",
            "屋面板 支座反力",
        ),
        inputs=(
            Param("span", "Span between support centres, equal for all spans.", unit="m", symbol="L", **_POS),
            Param(
                "number_of_spans", "Number of equal spans.", unit="1", symbol="n", hard_min=1, hard_max=8, whole=True
            ),
            Param(
                "load",
                "Design (ULS) uniform load per unit area, giving load per metre width.",
                unit="kN/m**2",
                symbol="q_Ed",
                **_POS,
            ),
            Param(
                "service_load",
                "Serviceability load for the deflection; the design load if not given.",
                unit="kN/m**2",
                symbol="q_ser",
                required=False,
                **_POS,
            ),
            Param(
                "second_moment",
                "Effective second moment of area per metre width at serviceability.",
                unit="mm**4/m",
                symbol="I_eff",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                required=False,
                default=210000.0,
                default_reason="E = 210 000 N/mm² for steel (EN 1993-1-1 3.2.6).",
                **_POS,
            ),
            Param(
                "span_moment_resistance",
                "Design moment resistance in sagging, per metre width.",
                unit="kN*m/m",
                symbol="M_c,Rd,span",
                required=False,
                **_POS,
            ),
            Param(
                "support_moment_resistance",
                "Design moment resistance in hogging at internal supports.",
                unit="kN*m/m",
                symbol="M_c,Rd,sup",
                required=False,
                **_POS,
            ),
            Param(
                "end_bearing_resistance",
                "Web crippling resistance at an end support, per metre width.",
                unit="kN/m",
                symbol="R_w,Rd,end",
                required=False,
                **_POS,
            ),
            Param(
                "internal_bearing_resistance",
                "Web crippling resistance at an internal support, per metre width.",
                unit="kN/m",
                symbol="R_w,Rd,int",
                required=False,
                **_POS,
            ),
            Param(
                "deflection_limit",
                "Deflection limit as a span ratio (200 means L/200).",
                unit="1",
                symbol="L/δ_lim",
                required=False,
                hard_min=1.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("span_moment", "Largest sagging moment per metre width.", "kN*m/m", "M_span"),
            Output("support_moment", "Largest hogging moment, at an internal support.", "kN*m/m", "M_sup"),
            Output("end_reaction", "Reaction at an end support per metre width.", "kN/m", "R_end"),
            Output("internal_reaction", "Largest reaction at an internal support per metre width.", "kN/m", "R_int"),
            Output("deflection", "Largest deflection under the serviceability load.", "mm", "δ"),
            Output("span_over_deflection", "L/δ.", "1", "L/δ"),
            Output("deflection_utilisation", "Deflection over its limit.", "1", "δ/δ_lim"),
            Output("span_moment_ratio", "M_span/M_c,Rd,span.", "1", "η_span"),
            Output("support_moment_ratio", "M_sup/M_c,Rd,sup (6.28a).", "1", "η_sup"),
            Output("end_bearing_ratio", "R_end/R_w,Rd,end.", "1", "η_end"),
            Output("internal_bearing_ratio", "R_int/R_w,Rd,int (6.28b).", "1", "η_int"),
            Output("interaction", "M_sup/M_c,Rd + R_int/R_w,Rd (6.28c), limit 1.25.", "1", "η_MF"),
            Output("utilisation", "Largest strength ratio, with (6.28c) divided by 1.25.", "1", "η"),
        ),  # fmt: skip
        formulas=(
            "M_(i−1) + 4·M_i + M_(i+1) = −q·L²/2",
            "R_i = Σ (q·L/2 ± ΔM/L)",
            "δ = δ(q_ser, E·I_eff) from the elastic curve of each span",
            "M_sup/M_c,Rd + R_int/R_w,Rd ≤ 1.25",
        ),
        assumptions=(
            "All spans are equal and fully loaded; elastic analysis with constant stiffness, no moment redistribution.",
            "The support moment is taken at the support centre line, which is conservative for (6.28c).",
        ),
        limitations=(
            "Pattern loading, unequal spans, point loads and the plastic redistribution allowed by testing "
            "(EN 1993-1-3 Annex A) are not covered.",
        ),
        sources=(BEAM, EN_1993_1_3),
        related=("mechanical/G-7007", "mechanical/G-7008", "mechanical/G-7009"),
        formula=_formula,
    )
)
