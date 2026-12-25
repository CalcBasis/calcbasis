"""mechanical/G-4503 — ductility requirements for members with plastic hinges, AISC 360 appendix 1.3.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1402_aisc_flexure_slenderness import COEFFICIENTS

CALC_ID = "mechanical/G-4503"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
E_STEEL = 200000.0  # MPa
PHI_C = 0.90
FY_MAX = 450.0  # MPa, appendix 1.3.2a

MEMBERS = ("i_shape", "box", "round_hss", "solid_bar")

AISC_APP1 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, appendix 1 (Design by advanced "
    "analysis), section 1.3.2 (Ductility requirements)",
    publisher="AISC",
    license_status="method_cited",
    section="Appendix 1.3.2a to 1.3.2d, equations A-1-1 to A-1-7; Table B4.1b",
    note="F_y ≤ 450 MPa. Cross section doubly symmetric with λ ≤ λ_pd = λ_p of Table B4.1b, except: webs of "
    "I-shapes, rectangular HSS and boxes in flexure and compression, λ_pd = 3.76·√(E/F_y)·(1 − "
    "2.75·P_u/(φ_c·P_y)) when P_u/(φ_c·P_y) ≤ 0.125, else 1.12·√(E/F_y)·(2.33 − P_u/(φ_c·P_y)) ≥ "
    "1.49·√(E/F_y); flanges of rectangular HSS and boxes 0.94·√(E/F_y); round HSS in flexure "
    "0.045·E/F_y; φ_c = 0.90, P_y = F_y·A_g. Unbraced length: I-shapes, major axis, L_pd = (0.12 − "
    "0.076·M1′/M2)·(E/F_y)·r_y; solid rectangular bars, rectangular HSS and boxes, major axis, L_pd = "
    "(0.17 − 0.10·M1′/M2)·(E/F_y)·r_y ≥ 0.10·(E/F_y)·r_y; M1′/M2 = +1 when the moment anywhere in the "
    "length exceeds M2, M1′ = M1 when M_mid ≤ (M1 + M2)/2, otherwise M1′ = 2·M_mid − M2 < M2. With "
    "axial compression L_b ≤ 4.71·r·√(E/F_y) about each axis. No L_pd limit for round or square "
    "sections without compression, minor-axis bending without compression, or tension only. Design "
    "compression strength ≤ 0.75·F_y·A_g. Method cited; text not reproduced. Checked against the text "
    "of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def web_limit(member: str, fy: float, axial_ratio: float) -> float:
    """λ_pd for h/t_w of an I-shape or box web (A-1-1, A-1-2; Table B4.1b without compression)."""
    root = math.sqrt(E_STEEL / fy)
    if axial_ratio <= 0.0:
        coeff = COEFFICIENTS["i_web"][0] if member == "i_shape" else COEFFICIENTS["hss_web"][0]
        return coeff * root
    if axial_ratio <= 0.125:
        return 3.76 * root * (1.0 - 2.75 * axial_ratio)
    return max(1.12 * root * (2.33 - axial_ratio), 1.49 * root)


def flange_limit(member: str, fy: float) -> float:
    """λ_pd for b/t of a flange: Table B4.1b for I-shapes, A-1-3 for HSS and boxes."""
    root = math.sqrt(E_STEEL / fy)
    return COEFFICIENTS["rolled_flange"][0] * root if member == "i_shape" else 0.94 * root


def moment_ratio(m1: float, m2: float, mid: float | None, exceeds: bool) -> float:
    """M1′/M2 by A-1-6a to A-1-6c. M2 > 0; M1 and M_mid positive when they compress the same flange as M2."""
    if exceeds or (mid is not None and abs(mid) > m2):
        return 1.0
    if mid is None or mid <= (m1 + m2) / 2.0:
        return m1 / m2
    return min(2.0 * mid - m2, m2) / m2


def lpd(member: str, fy: float, ry: float, ratio: float) -> float:
    """L_pd in the units of r_y (A-1-5 or A-1-7)."""
    k = E_STEEL / fy * ry
    if member == "i_shape":
        return (0.12 - 0.076 * ratio) * k
    return max((0.17 - 0.10 * ratio) * k, 0.10 * k)


def _need(v, names, why):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {', '.join(missing)} needed {why}. No result is returned.",
            hint=f"Give {', '.join(missing)}.",
        )


def _check(ctx, out, key, demand, limit, code, text):
    out[key] = demand / limit
    if out[key] > 1.0 + 1e-9:
        ctx.warn(code, text)


def _formula(v, ctx):
    member, fy, pu = v["member_type"], v["yield_strength"], v["axial_compression"]
    if member not in MEMBERS:
        raise CalcError("invalid_value", "member_type is not recognised.", hint="Use " + ", ".join(MEMBERS) + ".")
    if v["bending_axis"] not in ("major", "minor"):
        raise CalcError("invalid_value", "bending_axis must be major or minor.", hint="Use 'major' or 'minor'.")
    out: dict[str, float] = {}
    if fy > FY_MAX:
        ctx.warn(
            "yield_too_high",
            f"F_y = {fy:.0f} MPa exceeds 450 MPa: appendix 1.3.2a does not allow plastic hinges in this steel.",
        )
    axial_ratio = 0.0
    if pu > 0.0:
        _need(v, ["gross_area"], "when the member carries axial compression")
        py = fy * v["gross_area"] / 1000.0
        axial_ratio = pu / (PHI_C * py)
        out["axial_ratio"] = axial_ratio
        out["axial_cap"] = 0.75 * py
        _check(
            ctx,
            out,
            "axial_utilization",
            pu,
            out["axial_cap"],
            "axial_cap_exceeded",
            f"P_u = {pu:.1f} kN exceeds 0.75·F_y·A_g = {out['axial_cap']:.1f} kN (appendix 1.3.2d).",
        )
    # cross section
    if member in ("i_shape", "box"):
        _need(v, ["web_ratio", "flange_ratio"], f"for a {member} section")
        out["web_limit"] = web_limit(member, fy, axial_ratio)
        _check(
            ctx,
            out,
            "web_utilization",
            v["web_ratio"],
            out["web_limit"],
            "web_too_slender",
            f"h/t_w = {v['web_ratio']:.1f} exceeds λ_pd = {out['web_limit']:.1f}.",
        )
        out["flange_limit"] = flange_limit(member, fy)
        _check(
            ctx,
            out,
            "flange_utilization",
            v["flange_ratio"],
            out["flange_limit"],
            "flange_too_slender",
            f"b/t = {v['flange_ratio']:.1f} exceeds λ_pd = {out['flange_limit']:.1f}.",
        )
    elif member == "round_hss":
        _need(v, ["diameter_ratio"], "for a round HSS")
        out["diameter_limit"] = 0.045 * E_STEEL / fy
        _check(
            ctx,
            out,
            "diameter_utilization",
            v["diameter_ratio"],
            out["diameter_limit"],
            "diameter_too_slender",
            f"D/t = {v['diameter_ratio']:.1f} exceeds λ_pd = {out['diameter_limit']:.1f}.",
        )
    # unbraced length
    round_or_square = member == "round_hss" or v["square_section"] == "yes"
    if pu <= 0.0 and (round_or_square or v["bending_axis"] == "minor"):
        ctx.warn(
            "no_lpd_limit",
            "No L_pd limit applies: round or square section, or minor-axis bending, without axial compression.",
        )
    elif v["bending_axis"] == "major" and member != "round_hss":
        _need(v, ["unbraced_length", "minor_radius", "end_moment_small", "end_moment_large"], "to find L_pd")
        m1, m2 = v["end_moment_small"], v["end_moment_large"]
        if abs(m1) > m2 * (1 + 1e-12):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: |M1| = {abs(m1):.1f} kN·m exceeds M2 = {m2:.1f} kN·m. No result is returned.",
                hint="M2 is the larger end moment (positive); M1 is the smaller one, signed.",
            )
        ratio = moment_ratio(m1, m2, v["mid_moment"], v["moment_exceeds_end"] == "yes")
        out["moment_ratio"] = ratio
        out["lpd"] = lpd(member, fy, v["minor_radius"], ratio) / 1000.0
        _check(
            ctx,
            out,
            "unbraced_utilization",
            v["unbraced_length"],
            out["lpd"],
            "unbraced_too_long",
            f"L_b = {v['unbraced_length']:.2f} m exceeds L_pd = {out['lpd']:.2f} m (appendix 1.3.2c).",
        )
    if pu > 0.0:
        _need(v, ["unbraced_length", "minor_radius"], "for a member with axial compression")
        root = math.sqrt(E_STEEL / fy)
        out["minor_length_limit"] = 4.71 * v["minor_radius"] * root / 1000.0
        _check(
            ctx,
            out,
            "minor_length_utilization",
            v["unbraced_length"],
            out["minor_length_limit"],
            "minor_length_exceeded",
            f"L_b = {v['unbraced_length']:.2f} m exceeds 4.71·r_y·√(E/F_y) = {out['minor_length_limit']:.2f} m.",
        )
        if v["major_radius"] is not None and v["major_unbraced_length"] is not None:
            out["major_length_limit"] = 4.71 * v["major_radius"] * root / 1000.0
            _check(
                ctx,
                out,
                "major_length_utilization",
                v["major_unbraced_length"],
                out["major_length_limit"],
                "major_length_exceeded",
                f"L_bx = {v['major_unbraced_length']:.2f} m exceeds 4.71·r_x·√(E/F_y) = "
                f"{out['major_length_limit']:.2f} m.",
            )
        else:
            ctx.warn(
                "major_length_not_checked",
                "r_x and the major-axis unbraced length are not both given: the 4.71·r_x·√(E/F_y) limit is not checked.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Plastic hinge ductility requirements: steel, section and bracing (AISC 360 appendix 1.3.2)",
        version="1.1.0",
        summary=(
            "Checks a member where a plastic hinge forms against the ductility requirements of AISC 360 appendix "
            "1.3.2: yield stress at most 450 MPa, width-to-thickness ratios within λ_pd (reduced for webs that "
            "also carry compression), unbraced length within L_pd, the 4.71·r·√(E/F_y) limits under compression, "
            "and design compression strength at most 0.75·F_y·A_g."
        ),
        keywords=(
            "AISC 360",
            "appendix 1",
            "plastic hinge",
            "plastic design",
            "inelastic analysis",
            "lambda pd",
            "Lpd",
            "ductility requirements",
            "plastic hinge bracing",
            "美标",
            "塑性设计",
            "延性要求",
            "塑性铰宽厚比",
            "塑性铰侧向支撑长度",
        ),
        inputs=(
            Param("member_type", "Cross-section type.", kind="choice", choices=MEMBERS),
            Param(
                "yield_strength",
                "Specified minimum yield stress.",
                unit="MPa",
                symbol="F_y",
                **_POS,
            ),
            Param(
                "bending_axis",
                "Axis of bending at the hinge.",
                kind="choice",
                choices=("major", "minor"),
                default="major",
                default_reason="usual case for beams and frame members",
            ),
            Param(
                "axial_compression",
                "Required axial compression P_u (LRFD); 0 for flexure only or flexure with tension.",
                unit="kN",
                symbol="P_u",
                default=0.0,
                default_reason="flexure only",
                hard_min=0.0,
            ),
            Param(
                "gross_area",
                "Gross area, needed with axial compression.",
                unit="mm**2",
                symbol="A_g",
                required=False,
                **_POS,
            ),
            Param("web_ratio", "Web h/t_w (I-shape or box).", unit="1", symbol="h/t_w", required=False, **_POS),
            Param("flange_ratio", "Flange b/t (I-shape or box).", unit="1", symbol="b/t", required=False, **_POS),
            Param("diameter_ratio", "D/t of a round HSS.", unit="1", symbol="D/t", required=False, **_POS),
            Param(
                "square_section",
                "Square box, square HSS or square bar (no L_pd limit without compression).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="rectangular section",
            ),
            Param(
                "unbraced_length",
                "Unbraced length L_b of the segment with the hinge (lateral and twist bracing).",
                unit="m",
                symbol="L_b",
                required=False,
                **_POS,
            ),
            Param(
                "minor_radius",
                "Radius of gyration about the minor axis.",
                unit="mm",
                symbol="r_y",
                required=False,
                **_POS,
            ),
            Param(
                "end_moment_large",
                "Larger end moment of the unbraced length, magnitude.",
                unit="kN*m",
                symbol="M_2",
                required=False,
                **_POS,
            ),
            Param(
                "end_moment_small",
                "Smaller end moment; positive when it compresses the same flange as M2.",
                unit="kN*m",
                symbol="M_1",
                required=False,
            ),
            Param(
                "mid_moment",
                "Moment at mid-length, same sign rule; leave out for a straight moment diagram.",
                unit="kN*m",
                symbol="M_mid",
                required=False,
            ),
            Param(
                "moment_exceeds_end",
                "Does the moment anywhere in the length exceed M2?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="peak moment at an end",
            ),
            Param(
                "major_radius",
                "Radius of gyration about the major axis (compression members).",
                unit="mm",
                symbol="r_x",
                required=False,
                **_POS,
            ),
            Param(
                "major_unbraced_length",
                "Unbraced length about the major axis (compression members).",
                unit="m",
                symbol="L_bx",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("web_limit", "λ_pd for the web h/t_w.", "1", "λ_pd,w"),
            Output("web_utilization", "(h/t_w)/λ_pd.", "1"),
            Output("flange_limit", "λ_pd for the flange b/t.", "1", "λ_pd,f"),
            Output("flange_utilization", "(b/t)/λ_pd.", "1"),
            Output("diameter_limit", "λ_pd for D/t of a round HSS.", "1", "λ_pd,D"),
            Output("diameter_utilization", "(D/t)/λ_pd.", "1"),
            Output("lpd", "Largest unbraced length for the hinge segment.", "m", "L_pd"),
            Output("unbraced_utilization", "L_b/L_pd.", "1"),
            Output("moment_ratio", "M1′/M2 used for L_pd.", "1", "M_1'/M_2", intermediate=True),
            Output("minor_length_limit", "4.71·r_y·√(E/F_y), under compression.", "m"),
            Output("minor_length_utilization", "L_b over the minor-axis limit.", "1"),
            Output("major_length_limit", "4.71·r_x·√(E/F_y), under compression.", "m"),
            Output("major_length_utilization", "L_bx over the major-axis limit.", "1"),
            Output("axial_cap", "0.75·F_y·A_g, the cap on design compression strength.", "kN"),
            Output("axial_utilization", "P_u/(0.75·F_y·A_g).", "1"),
            Output("axial_ratio", "P_u/(φ_c·P_y).", "1", intermediate=True),
        ),
        formulas=(
            "P_u/(φ_c·P_y) ≤ 0.125: λ_pd = 3.76·√(E/F_y)·(1 − 2.75·P_u/(φ_c·P_y))",
            "P_u/(φ_c·P_y) > 0.125: λ_pd = 1.12·√(E/F_y)·(2.33 − P_u/(φ_c·P_y)) ≥ 1.49·√(E/F_y)",
            "box flange: λ_pd = 0.94·√(E/F_y);   round HSS: λ_pd = 0.045·E/F_y",
            "I-shape: L_pd = (0.12 − 0.076·M1′/M2)·(E/F_y)·r_y",
            "box, bar: L_pd = (0.17 − 0.10·M1′/M2)·(E/F_y)·r_y ≥ 0.10·(E/F_y)·r_y",
            "with compression: L_b ≤ 4.71·r·√(E/F_y);   P_u ≤ 0.75·F_y·A_g",
        ),
        assumptions=(
            "E = 200 000 MPa and φ_c = 0.90; the section is doubly symmetric, as appendix 1.3.2b requires.",
            "Without compression the web and flange limits are λ_p of Table B4.1b (3.76 or 2.42, and 0.38 for "
            "I-shape flanges).",
            "A missing mid-length moment means a straight moment diagram, so M1′ = M1.",
        ),
        limitations=(
            "Only the member requirements of appendix 1.3.2; the inelastic analysis itself (1.3.3) is not done here.",
            "Flange cover plates between lines of fasteners or welds (also 0.94·√(E/F_y)) are not listed "
            "separately; use flange_ratio.",
            "Members in seismic systems have further requirements, which are not checked.",
        ),
        sources=(AISC_APP1,),
        related=("mechanical/G-1402", "mechanical/G-4501", "mechanical/G-4502", "mechanical/G-4408"),
        formula=_formula,
    )
)
