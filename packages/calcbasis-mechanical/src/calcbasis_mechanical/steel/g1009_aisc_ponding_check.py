"""mechanical/G-1009 — ponding stability of a flat roof, AISC 360-16 Appendix 2 (simplified 2.1 and improved 2.2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1009"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_APP2 = Source(
    title="ANSI/AISC 360-16, Specification for Structural Steel Buildings, Appendix 2, Design for Ponding",
    publisher="AISC",
    license_status="method_cited",
    section="Appendix 2 introduction; 2.1, equations A-2-1, A-2-2M, A-2-3M, A-2-4M; 2.2, equations A-2-5 and A-2-6",
    note="Valid for flat roofs with rectangular bays, uniformly spaced beams and uniformly loaded girders. "
    "The roof is stable for ponding with no further investigation when C_p + 0.9·C_s ≤ 0.25 and I_d ≥ "
    "3940·S⁴ (mm⁴ per m, S in m), with C_p = 504·L_s·L_p⁴/I_p and C_s = 504·S·L_s⁴/I_s (lengths in m, I "
    "in mm⁴). For trusses and joists I_p and I_s include web member strain (user note: about 15 % below "
    "the chord-only value). A steel deck directly supported by the primary members is a secondary "
    "member. Improved method: stress indexes U = (0.8·F_y − f_o)/f_o for the primary and secondary "
    "members, used with Figures A-2.1 and A-2.2. Method cited; text not reproduced. Checked against the "
    "text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-20.",
)

AISC_COMM = Source(
    title="Commentary on ANSI/AISC 360-16, Appendix 2, Design for Ponding (after Marino, 1966)",
    publisher="AISC",
    license_status="method_cited",
    section="Commentary equations C-A-2-1 to C-A-2-6",
    note="Half-sine ponding deflections: primary Δ_w = α_p·Δ_o·[1 + 0.25πα_s + 0.25πρ(1 + α_s)]/(1 − 0.25πα_pα_s); "
    "secondary δ_w = α_s·δ_o·[1 + (π³/32)α_p + (π²/(8ρ))(1 + α_p) + 0.185α_sα_p]/(1 − 0.25πα_pα_s), with "
    "α_p = C_p/(1 − C_p), α_s = C_s/(1 − C_s), ρ = C_s/C_p. Deflections stay finite only if "
    "α_p·α_s < 4/π (C-A-2-4). The admissible ratios Δ_w/Δ_o and δ_w/δ_o are (0.8F_y − f_o)/f_o, and Figures "
    "A-2.1 and A-2.2 are based on this relationship. Read on 2026-12-20.",
)

OWN = Source(
    title="CalcBasis note: improved method evaluated directly",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Instead of reading Figures A-2.1 and A-2.2, the improved check compares Δ_w/Δ_o and δ_w/δ_o from "
    "C-A-2-1 and C-A-2-2 with U_p and U_s directly, the relationship the commentary says the figures are drawn "
    "from. With no primary member (C_p = 0) the primary ratio is not computed and the π²/(8ρ) term vanishes.",
)


def flexibility(span_other: float, span: float, inertia: float) -> float:
    """504·a·L⁴/I (SI form of A-2-3 and A-2-4): a and L in m, I in mm⁴."""
    return 504.0 * span_other * span**4 / inertia


def stress_index(fy: float, fo: float) -> float:
    """U = (0.8·F_y − f_o)/f_o (equations A-2-5, A-2-6)."""
    return (0.8 * fy - fo) / fo


def ponding_ratios(cp: float, cs: float) -> tuple[float | None, float, float]:
    """Δ_w/Δ_o, δ_w/δ_o (C-A-2-1, C-A-2-2) and α_p·α_s; Δ_w/Δ_o is None without a primary member."""
    ap, a_s = cp / (1.0 - cp), cs / (1.0 - cs)
    den = 1.0 - 0.25 * math.pi * ap * a_s
    prim = None
    if cp > 0.0:
        rho = cs / cp
        prim = ap * (1.0 + 0.25 * math.pi * a_s + 0.25 * math.pi * rho * (1.0 + a_s)) / den
    rho_term = math.pi**2 / (8.0 * (cs / cp)) * (1.0 + ap) if cp > 0.0 else 0.0
    sec = a_s * (1.0 + math.pi**3 / 32.0 * ap + rho_term + 0.185 * a_s * ap) / den
    return prim, sec, ap * a_s


def _formula(v, ctx):
    ls, s, i_s = v["secondary_length"], v["secondary_spacing"], v["secondary_inertia"]
    lp, ip = v.get("primary_length"), v.get("primary_inertia")
    if (lp is None) != (ip is None):
        raise CalcError(
            "missing_input",
            "The primary member needs both primary_length and primary_inertia.",
            hint="Give both, or neither for beams bearing on walls.",
        )
    cs = flexibility(s, ls, i_s)
    cp = flexibility(ls, lp, ip) if lp is not None else 0.0
    if lp is None:
        ctx.warn(
            "no_primary",
            "No primary member given: C_p = 0, as for beams bearing on walls or on an infinitely stiff primary member.",
        )
    if cp >= 1.0 or cs >= 1.0:
        raise CalcError(
            "invalid_value",
            "A flexibility coefficient of 1 or more means the framing cannot resist ponding at all.",
            hint="Check the spans and moments of inertia; stiffen the framing.",
        )
    combined = cp + 0.9 * cs
    out = {
        "primary_flexibility": cp,
        "secondary_flexibility": cs,
        "combined_flexibility": combined,
        "deck_inertia_required": 3940.0 * s**4,
    }
    ok = combined <= 0.25 + 1e-12
    di = v.get("deck_inertia")
    if di is not None:
        out["deck_ratio"] = di / out["deck_inertia_required"]
        ok = ok and di >= out["deck_inertia_required"] * (1 - 1e-12)
    else:
        ctx.warn("deck_not_checked", "I_d not given: condition A-2-2 (deck stiffness) is not checked.")
    out["simplified_satisfied"] = 1.0 if ok else 0.0
    prim, sec, product = ponding_ratios(cp, cs)
    out["stiffness_product"] = product
    out["secondary_ponding_ratio"] = sec
    if prim is not None:
        out["primary_ponding_ratio"] = prim
    if product >= 4.0 / math.pi:
        ctx.warn("ponding_unstable", "α_p·α_s ≥ 4/π: ponding deflections grow without limit (C-A-2-4).")
    fy = v.get("yield_strength")
    improved_ok = None
    if fy is not None:
        for key, ratio, fo_key in (
            ("primary_stress_index", prim, "primary_stress"),
            ("secondary_stress_index", sec, "secondary_stress"),
        ):
            fo = v.get(fo_key)
            if fo is None or ratio is None:
                continue
            u = stress_index(fy, fo)
            out[key] = u
            passed = u > 0.0 and ratio <= u and product < 4.0 / math.pi
            improved_ok = passed if improved_ok is None else improved_ok and passed
    if improved_ok is not None:
        out["improved_satisfied"] = 1.0 if improved_ok else 0.0
    if not ok and not improved_ok:
        ctx.warn(
            "ponding_check_failed",
            "The simplified conditions of 2.1 are not both met"
            + (", nor the improved check" if improved_ok is False else "; give F_y and f_o for the improved check")
            + ". Stiffen the framing.",
        )
    return out


def _p(name, description, unit, symbol, **k):
    return Param(name, description, unit=unit, symbol=symbol, **_POS, **k)


register(
    Calculation(
        id=CALC_ID,
        name="Roof ponding check, simplified and improved methods (AISC 360-16 Appendix 2)",
        version="1.1.0",
        summary=(
            "Checks a flat roof for ponding by the simplified method of AISC 360-16 Appendix 2.1: "
            "flexibility coefficients C_p of the girders and C_s of the beams, the condition C_p + 0.9·C_s ≤ "
            "0.25, and the least deck stiffness I_d ≥ 3940·S⁴. With F_y and f_o it also makes the improved "
            "check of 2.2, comparing the ponding deflection ratios of the commentary with the stress indexes "
            "U_p and U_s."
        ),
        keywords=(
            "AISC 360",
            "Appendix 2",
            "ponding",
            "roof ponding stability",
            "flexibility coefficient Cp Cs",
            "flat roof water",
            "美标",
            "积水稳定",
            "屋面积水",
            "积水校核",
        ),
        inputs=(
            _p(
                "secondary_length",
                "Span L_s of the secondary members (beams, joists, or deck spanning between primaries).",
                "m",
                "L_s",
            ),
            _p(
                "secondary_spacing",
                "Spacing S of the secondary members (1 m when the deck itself is the secondary member).",
                "m",
                "S",
            ),
            _p(
                "secondary_inertia",
                "Moment of inertia I_s of one secondary member (for joists, including web strain).",
                "mm**4",
                "I_s",
            ),
            _p(
                "primary_length",
                "Span L_p of the primary members (girders). Leave out for beams bearing on walls.",
                "m",
                "L_p",
                required=False,
            ),
            _p(
                "primary_inertia",
                "Moment of inertia I_p of one primary member (for trusses, including web strain).",
                "mm**4",
                "I_p",
                required=False,
            ),
            _p(
                "deck_inertia",
                "Moment of inertia I_d of the steel deck per metre of width, to check A-2-2. Optional.",
                "mm**4/m",
                "I_d",
                required=False,
            ),
            _p(
                "yield_strength",
                "F_y, for the stress indexes of the improved method. Optional.",
                "MPa",
                "F_y",
                required=False,
            ),
            _p(
                "primary_stress",
                "f_o in the primary member from impounded rain or snow and concurrent loads "
                "(excluding ponding). Optional.",
                "MPa",
                "f_o,p",
                required=False,
            ),
            _p("secondary_stress", "f_o in the secondary member. Optional.", "MPa", "f_o,s", required=False),
        ),
        outputs=(
            Output("simplified_satisfied", "1 when the Appendix 2.1 conditions are met, otherwise 0.", "1"),
            Output("combined_flexibility", "C_p + 0.9·C_s (limit 0.25).", "1", "C_p + 0.9C_s"),
            Output("deck_inertia_required", "Least deck stiffness 3940·S⁴.", "mm**4/m", "I_d,min"),
            Output("primary_flexibility", "C_p = 504·L_s·L_p⁴/I_p.", "1", "C_p", intermediate=True),
            Output("secondary_flexibility", "C_s = 504·S·L_s⁴/I_s.", "1", "C_s", intermediate=True),
            Output("deck_ratio", "I_d/I_d,min.", "1", intermediate=True),
            Output("improved_satisfied", "1 when Δ_w/Δ_o ≤ U_p and δ_w/δ_o ≤ U_s (improved check), otherwise 0.", "1"),
            Output("primary_ponding_ratio", "Δ_w/Δ_o of the primary member (C-A-2-1).", "1", "Δ_w/Δ_o"),
            Output("secondary_ponding_ratio", "δ_w/δ_o of the secondary member (C-A-2-2).", "1", "δ_w/δ_o"),
            Output("primary_stress_index", "U_p = (0.8F_y − f_o)/f_o of the primary member.", "1", "U_p"),
            Output("secondary_stress_index", "U_s of the secondary member.", "1", "U_s"),
            Output("stiffness_product", "α_p·α_s (limit 4/π).", "1", "α_pα_s", intermediate=True),
        ),
        formulas=(
            "C_p = 504·L_s·L_p⁴/I_p (L in m, I in mm⁴)",
            "C_s = 504·S·L_s⁴/I_s",
            "C_p + 0.9·C_s ≤ 0.25",
            "I_d ≥ 3940·S⁴ (mm⁴ per m, S in m)",
            "U = (0.8·F_y − f_o)/f_o (A-2-5, A-2-6)",
            "Δ_w/Δ_o ≤ U_p, δ_w/δ_o ≤ U_s by C-A-2-1 to C-A-2-3",
        ),
        assumptions=(
            "Flat roof with rectangular bays, uniformly spaced beams and uniformly loaded girders, as Appendix 2 "
            "requires.",
            "Without a primary member C_p = 0 (beams bearing on walls).",
        ),
        limitations=(
            "The improved check uses the commentary equations behind Figures A-2.1 and A-2.2 rather than reading "
            "the charts; results near a chart curve can differ slightly from a chart reading.",
            "Web member strain of trusses and joists must be included in I_p and I_s by the user.",
            "AISC 360-22 no longer has this method. Its section B3.10 asks for a structural analysis of "
            "ponding stability and strength, unless the roof is shaped so that water cannot collect; its "
            "Commentary says the old method fitted only a limited class of roofs and points to SJI Technical "
            "Digest 3. Use this check for reference or for work under the 2016 edition.",
        ),
        sources=(AISC_APP2, AISC_COMM, OWN),
        related=("mechanical/G-8006",),
        formula=_formula,
    )
)
