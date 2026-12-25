"""mechanical/G-6006 — transverse column stiffeners (continuity plates), AISC 360 sections J10.8, J4.1 and J4.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2101_aisc_flexural_buckling import critical_stress
from .g5201_aisc_flange_local_bending import available

CALC_ID = "mechanical/G-6006"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J10_8 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter J, sections J10.8, J4.1 and J4.4",
    publisher="AISC",
    license_status="method_cited",
    section="J10.8 (a) to (c); J4.1(a), equation J4-1; J4.4, equation J4-6",
    note="Stiffeners for tensile forces by J4.1: R_n = F_y·A_g, φ = 0.90, Ω = 1.67. Stiffeners for "
    "compressive forces by J4.4: P_n = F_y·A_g when L_c/r ≤ 25 (φ = 0.90, Ω = 1.67), otherwise chapter "
    "E. Size limits: width of each stiffener plus half the column web thickness not less than one-third "
    "of the width of the flange or plate delivering the force; thickness not less than half that flange "
    "or plate thickness, nor less than the width divided by 16; stiffeners extend at least half the "
    "member depth except where J10.3 asks for three-quarters of the web depth and J10.5 or J10.7 for "
    "the full depth. Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-22 "
    "(August 1, 2022, as revised in January 2025) on 2026-12-25.",
)
DERIVED = Source(
    title="Section properties of the stiffener pair: area 2·b_s·t_s, moment of inertia about the web plane "
    "t_s·((2b_s + t_w)³ − t_w³)/12 (own arithmetic)",
    publisher="CalcBasis",
    license_status="public_domain",
    note="Plate arithmetic; the web between the stiffeners is not counted.",
)


def pair_properties(bs: float, ts: float, tw: float) -> tuple[float, float, float]:
    """(area, moment of inertia about the web plane, radius of gyration) of two stiffeners either side of the web."""
    area = 2.0 * bs * ts
    inertia = ts * ((2.0 * bs + tw) ** 3 - tw**3) / 12.0
    return area, inertia, math.sqrt(inertia / area)


def _formula(v, ctx):
    bs, ts, tw = v["stiffener_width"], v["stiffener_thickness"], v["web_thickness"]
    fy, e, basis = v["yield_strength"], v["elastic_modulus"], v["design_basis"]
    area, _, r = pair_properties(bs, ts, tw)
    out = {"stiffener_area": area, "radius_of_gyration": r}
    if v["force_type"] == "tension":
        rn = fy * area / 1000.0
    else:
        if v["effective_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a compression stiffener needs effective_length (L_c) for J4.4. No result is returned.",
                hint="Give L_c = K·L of the stiffener, for example its length.",
            )
        slender = v["effective_length"] / r
        out["slenderness"] = slender
        if slender <= 25.0:
            rn = fy * area / 1000.0
        else:
            _, fcr, _ = critical_stress(fy, e, slender)
            rn = fcr * area / 1000.0
            ctx.warn("chapter_e", f"L_c/r = {slender:.1f} is above 25: the stiffener is checked by chapter E.")
    out["nominal_strength"] = rn
    out["available_strength"] = available(rn, basis, 0.90, 1.67)
    out["utilization"] = v["stiffener_force"] / out["available_strength"]
    if out["utilization"] > 1.0:
        ctx.warn(
            "strength_exceeded",
            f"The stiffener force is {out['utilization']:.2f} times the available strength of the pair.",
        )

    min_width = v["plate_width"] / 3.0 - tw / 2.0
    min_thickness = max(v["plate_thickness"] / 2.0, bs / 16.0)
    min_length = v["depth"] / 2.0
    out.update({"min_width": min_width, "min_thickness": min_thickness, "min_length": min_length})
    failed = []
    if bs < min_width - 1e-9:
        failed.append(f"width b_s = {bs:g} mm < b_p/3 − t_w/2 = {min_width:.1f} mm")
    if ts < min_thickness - 1e-9:
        failed.append(f"thickness t_s = {ts:g} mm < {min_thickness:.1f} mm")
    if v["stiffener_length"] is not None and v["stiffener_length"] < min_length - 1e-9:
        failed.append(f"length {v['stiffener_length']:g} mm < d/2 = {min_length:.1f} mm")
    out["size_rules_met"] = 0.0 if failed else 1.0
    if failed:
        ctx.warn("size_rule_not_met", "J10.8 size limits not met: " + "; ".join(failed) + ".")
    return out


def _p(name, description, unit, symbol, **k):
    return Param(name, description, unit=unit, symbol=symbol, **_POS, **k)


register(
    Calculation(
        id=CALC_ID,
        name="Column transverse stiffeners at concentrated forces (AISC 360 J10.8)",
        version="1.1.0",
        summary=(
            "Checks a pair of transverse stiffeners (continuity plates) on a column web opposite a beam flange "
            "force, by AISC 360 section J10.8: the strength of the pair by J4.1 for tension or J4.4 for "
            "compression, and the J10.8 limits on width, thickness and length. The stiffener force usually comes "
            "from G-6009."
        ),
        keywords=(
            "AISC 360",
            "J10.8",
            "continuity plates",
            "column stiffeners",
            "transverse stiffener size",
            "moment connection",
            "LRFD",
            "ASD",
            "美标",
            "柱横向加劲肋",
            "连续板",
            "加劲肋尺寸",
        ),
        inputs=(
            Param(
                "force_type",
                "tension: the stiffeners carry a tensile force (J4.1). compression: a compressive force (J4.4).",
                kind="choice",
                choices=("tension", "compression"),
            ),
            _p(
                "stiffener_force",
                "Force the pair of stiffeners must carry, on the design basis chosen (from "
                "G-6009: required force less the column's available strength).",
                "kN",
                "R_st",
            ),
            _p(
                "stiffener_width",
                "Width of each stiffener, measured from the web (net of any corner clip at the flange).",
                "mm",
                "b_s",
            ),
            _p("stiffener_thickness", "Thickness of each stiffener.", "mm", "t_s"),
            _p("web_thickness", "Column web thickness.", "mm", "t_w"),
            _p("depth", "Column depth.", "mm", "d"),
            _p("plate_width", "Width of the beam flange or moment plate delivering the force.", "mm", "b_p"),
            _p("plate_thickness", "Thickness of the beam flange or moment plate delivering the force.", "mm", "t_p"),
            _p("yield_strength", "Specified minimum yield stress of the stiffeners. No default.", "MPa", "F_y"),
            Param(
                "design_basis",
                "LRFD: φ·R_n, to compare with factored loads. ASD: R_n/Ω, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            _p(
                "effective_length",
                "Effective length L_c of the stiffeners, for compression.",
                "mm",
                "L_c",
                required=False,
            ),
            _p(
                "stiffener_length",
                "Length of the stiffeners along the column depth, to check the half-depth rule. Optional.",
                "mm",
                "L_s",
                required=False,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
        ),
        outputs=(
            Output("available_strength", "φ·R_n (LRFD) or R_n/Ω (ASD) of the pair.", "kN", "R_c"),
            Output("utilization", "R_st/R_c.", "1"),
            Output("size_rules_met", "1 when the J10.8 size limits are met, otherwise 0.", "1"),
            Output("min_width", "Least width of each stiffener, b_p/3 − t_w/2.", "mm", intermediate=True),
            Output("min_thickness", "Least thickness, max(t_p/2, b_s/16).", "mm", intermediate=True),
            Output("min_length", "Least length, d/2.", "mm", intermediate=True),
            Output("nominal_strength", "Nominal strength of the pair.", "kN", "R_n", intermediate=True),
            Output("stiffener_area", "Area of the pair, 2·b_s·t_s.", "mm**2", "A_st", intermediate=True),
            Output(
                "radius_of_gyration",
                "Radius of gyration of the pair about the web plane.",
                "mm",
                "r",
                intermediate=True,
            ),
            Output("slenderness", "L_c/r (compression).", "1", "L_c/r", intermediate=True),
        ),
        formulas=(
            "A_st = 2·b_s·t_s, r = √(t_s·((2b_s + t_w)³ − t_w³)/(12·A_st))",
            "tension: R_n = F_y·A_st",
            "compression, L_c/r ≤ 25: R_n = F_y·A_st",
            "compression, L_c/r > 25: R_n = F_cr·A_st (chapter E)",
            "φ = 0.90, Ω = 1.67",
            "b_s + t_w/2 ≥ b_p/3",
            "t_s ≥ t_p/2 and t_s ≥ b_s/16",
            "length ≥ d/2 (3d/4 of the web where J10.3 governs, full depth where J10.5 or J10.7 require it)",
        ),
        assumptions=(
            "Two stiffeners, one each side of the web, share the force equally.",
            "For compression the radius of gyration is that of the stiffener pair about the plane of the web; "
            "the web itself is not counted.",
        ),
        limitations=(
            "Welds of the stiffeners to the flange and web are not designed here.",
            "Full-depth bearing stiffeners of beams and girders (J10.8 with a web strip) are in G-5301.",
            "Diagonal stiffeners and doubler plates (J10.9) are not covered.",
            "The length rule of J10.3 (at least three-quarters of the web depth) is not checked; choose the "
            "length yourself where web crippling governs.",
        ),
        sources=(AISC_J10_8, DERIVED),
        related=("mechanical/G-6009", "mechanical/G-5301", "mechanical/G-6001"),
        formula=_formula,
    )
)
