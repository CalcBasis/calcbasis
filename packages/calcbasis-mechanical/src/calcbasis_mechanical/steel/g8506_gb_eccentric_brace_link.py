"""mechanical/G-8506 — link beam of an eccentrically braced frame, GB 50011 8.2.7 and GB 50017 17.2.8."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8506"
GAMMA_RE = 0.75
AXIAL_SHEAR_LIMIT = 0.15  # 8.2.7
AXIAL_LENGTH_LIMIT = 0.16  # 8.5.3 item 1
SHORT, LONG = 1.6, 2.6
NO_STIFFENER = 5.0

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50011 = Source(
    title="GB/T 50011-2010 (2024 edition), Standard for seismic design of buildings (建筑抗震设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.2.7 item 1, expressions (8.2.7-1) and (8.2.7-2); 8.5.3 items 1, 3 and 4",
    note="N ≤ 0.15·A·f: V ≤ φ·V_l/γ_RE, V_l = min(0.58·A_w·f_ay, 2·M_lp/a), A_w = (h − 2t_f)·t_w, M_lp = f·W_p. "
    "N > 0.15·A·f: V ≤ φ·V_lc/γ_RE, V_lc = min(0.58·A_w·f_ay·√(1 − (N/(A·f))²), 2.4·M_lp·[1 − N/(A·f)]/a). "
    "φ may be taken as 0.9 and γ_RE = 0.75. When N > 0.16·A·f the length is limited to a < 1.6·M_lp/V_l for "
    "ρ·A_w/A < 0.3 and a ≤ [1.15 − 0.5·ρ·A_w/A]·1.6·M_lp/V_l otherwise, ρ = N/V. Intermediate web stiffeners: "
    "spacing ≤ 30·t_w − h/5 for a ≤ 1.6·M_lp/V_l; ≤ 52·t_w − h/5, plus stiffeners 1.5·b_f from each end, for "
    "2.6 < a·V_l/M_lp ≤ 5; linear interpolation between; none above 5. End stiffeners each side at least b_f/2 − t_w "
    "wide and max(0.75·t_w, 10 mm) thick. Two readings of the clause: in the length rules V_l is taken as the web "
    "shear yield value 0.58·A_w·f_ay, since with the lesser value a·V_l/M_lp could never exceed 2 and the rules "
    "above 2.6 would be void; and the interpolation is applied to the spacing limit against a·V_l/M_lp. Method "
    "cited; text not reproduced. Checked against a public online copy of "
    "GB/T 50011-2010 (2024 edition) on 2026-12-21.",
)

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="17.2.8, expressions (17.2.8-1) to (17.2.8-4)",
    note="Shear capacity of the link for performance-based seismic design, with yield values: N_p,l ≤ 0.15·A·f_y: "
    "V_l = min(A_w·f_yv, 2·W_p,l·f_y/a); N_p,l > 0.15·A·f_y: V_lc = min(2.4·W_p,l·f_y·[1 − N_p,l/(A·f_y)]/a, "
    "A_w·f_yv·√(1 − [N_p,l/(A·f_y)]²)); f_yv may be taken as 0.58·f_y. Method cited; text not reproduced. Checked "
    "against a public online copy of GB 50017-2017 on 2026-12-21.",
)


def stiffener_spacing(length_ratio: float, tw: float, h: float) -> float | None:
    """Largest spacing of intermediate stiffeners by 8.5.3 item 4, or None where none are required."""
    short = 30.0 * tw - h / 5.0
    long_ = 52.0 * tw - h / 5.0
    if length_ratio <= SHORT:
        return short
    if length_ratio <= LONG:
        return short + (long_ - short) * (length_ratio - SHORT) / (LONG - SHORT)
    if length_ratio <= NO_STIFFENER:
        return long_
    return None


def _formula(v, ctx):
    h, tf, tw, a = v["depth"], v["flange_thickness"], v["web_thickness"], v["length"]
    if 2.0 * tf >= h:
        raise CalcError("invalid_value", "The flanges are thicker than half the depth.", hint="Check h and t_f.")
    area, fay = v["area"], v["yield_strength"]
    gb17 = v["code"] == "gb50017"
    if gb17:
        f = fay
    elif v["design_strength"] is None:
        raise CalcError(
            "missing_input", "GB 50011 needs the design strength f of the link steel.", hint="Enter design_strength."
        )
    else:
        f = v["design_strength"]
    aw = (h - 2.0 * tf) * tw
    mlp = f * v["plastic_modulus"] / 1e6  # kN·m
    vl_web = 0.58 * aw * fay / 1e3  # kN
    vl_flex = 2.0 * mlp * 1e3 / a
    vl = min(vl_web, vl_flex)
    n_ratio = v["axial_force"] * 1e3 / (area * f)
    if n_ratio >= 1.0:
        raise CalcError(
            "out_of_scope", f"N/(A·f) = {n_ratio:.2f}: the link is fully used in axial force.", hint="Check N and A."
        )
    if n_ratio <= AXIAL_SHEAR_LIMIT:
        capacity = vl
        governs = 1.0 if vl_web <= vl_flex else 2.0
    else:
        web = vl_web * math.sqrt(1.0 - n_ratio**2)
        flex = 2.4 * mlp * 1e3 * (1.0 - n_ratio) / a
        capacity = min(web, flex)
        governs = 1.0 if web <= flex else 2.0
    resistance = capacity if gb17 else v["phi"] * capacity / GAMMA_RE
    length_ratio = a * vl_web / (mlp * 1e3)
    out = {
        "shear_ratio": v["shear_force"] / resistance,
        "shear_resistance": resistance,
        "link_shear_capacity": capacity,
        "governing_mode": governs,
        "plastic_moment": mlp,
        "web_area": aw,
        "axial_ratio": n_ratio,
        "length_ratio": length_ratio,
        "end_stiffener_width": v["flange_width"] / 2.0 - tw if v["flange_width"] is not None else None,
        "end_stiffener_thickness": max(0.75 * tw, 10.0),
    }
    spacing = stiffener_spacing(length_ratio, tw, h)
    if spacing is not None:
        out["stiffener_spacing"] = spacing
    if LONG < length_ratio <= NO_STIFFENER:
        ctx.warn(
            "end_stiffeners_needed",
            "Long link: also fit intermediate stiffeners at 1.5·b_f from each end of the link (8.5.3 item 4).",
        )
    if n_ratio > AXIAL_LENGTH_LIMIT:
        rho_ratio = (v["axial_force"] / v["shear_force"]) * aw / area if v["shear_force"] > 0 else math.inf
        factor = 1.0 if rho_ratio < 0.3 else 1.15 - 0.5 * rho_ratio
        out["length_limit"] = factor * SHORT * mlp * 1e3 / vl_web
        if a > out["length_limit"] or (rho_ratio < 0.3 and a == out["length_limit"]):
            ctx.warn(
                "link_too_long",
                f"With N > 0.16·A·f the link length {a:g} mm exceeds the limit {out['length_limit']:.0f} mm (8.5.3).",
            )
    if out["shear_ratio"] > 1.0:
        ctx.warn("check_fails", f"The link shear is {out['shear_ratio']:.2f} times its seismic resistance.")
    if fay > 345.0:
        ctx.warn("steel_too_strong", "Clause 8.5.1 limits the yield strength of link steel to 345 MPa.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Link beam of an eccentrically braced frame: shear capacity, length and stiffeners (GB 50011, GB 50017)",
        version="1.1.0",
        summary=(
            "Checks the link (消能梁段) of a steel eccentrically braced frame by GB 50011: shear capacity as the lesser "
            "of web yield 0.58·A_w·f_ay and 2·M_lp/a, reduced when the axial force exceeds 0.15·A·f, with φ = 0.9 and "
            "γ_RE = 0.75 (8.2.7); the length limit under axial force above 0.16·A·f; and the spacing and size of web "
            "stiffeners from the length ratio a·V_l/M_lp (8.5.3). Option gb50017 takes the shear capacity of GB 50017 "
            "clause 17.2.8 instead, with the yield strength throughout and no φ or γ_RE, to compare with the shear of "
            "the performance combination."
        ),
        keywords=(
            "eccentrically braced frame link",
            "EBF link shear",
            "link beam length",
            "link stiffener spacing",
            "偏心支撑",
            "消能梁段",
            "耗能梁段 受剪承载力",
            "消能梁段 加劲肋",
            "GB 50017 17.2.8",
        ),
        inputs=(
            Param(
                "code",
                "Standard: GB 50011 clause 8.2.7, or GB 50017 clause 17.2.8 (performance-based seismic design).",
                kind="choice",
                choices=("gb50011", "gb50017"),
                default="gb50011",
                default_reason="the check of version 1.0.0",
            ),
            Param("depth", "Overall depth of the link section.", unit="mm", symbol="h", **_POS),
            Param("flange_thickness", "Flange thickness.", unit="mm", symbol="t_f", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param(
                "flange_width",
                "Flange width, for the end stiffener width.",
                unit="mm",
                symbol="b_f",
                required=False,
                **_POS,
            ),
            Param("area", "Section area of the link.", unit="mm**2", symbol="A", **_POS),
            Param("plastic_modulus", "Plastic section modulus of the link.", unit="mm**3", symbol="W_p", **_POS),
            Param("length", "Net length of the link.", unit="mm", symbol="a", **_POS),
            Param(
                "design_strength",
                "Design strength of the link steel; GB 50011 only.",
                unit="MPa",
                symbol="f",
                required=False,
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the link steel.", unit="MPa", symbol="f_ay", **_POS),
            Param(
                "shear_force",
                "Design shear force in the link; for GB 50017 the shear of the performance combination.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
            ),
            Param(
                "axial_force",
                "Design axial force in the link.",
                unit="kN",
                symbol="N",
                default=0.0,
                default_reason="no axial force",
                hard_min=0.0,
            ),
            Param(
                "phi",
                "Coefficient φ of expressions (8.2.7).",
                symbol="φ",
                default=0.9,
                default_reason="the value the clause says may be taken",
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("shear_ratio", "V over φ·V_l/γ_RE (or φ·V_lc/γ_RE); for GB 50017 over V_l or V_lc.", "1"),
            Output("shear_resistance", "φ·V_l/γ_RE or φ·V_lc/γ_RE; V_l or V_lc for GB 50017.", "kN", "V_Rd"),
            Output("link_shear_capacity", "V_l or V_lc.", "kN", "V_l"),
            Output("governing_mode", "1 web shear yield, 2 flexural yield at the link ends.", "1"),
            Output("length_ratio", "a·V_l/M_lp with V_l = 0.58·A_w·f_ay.", "1", "e"),
            Output("length_limit", "Length limit when N > 0.16·A·f.", "mm", "a_max"),
            Output("stiffener_spacing", "Largest spacing of intermediate web stiffeners.", "mm", "s_max"),
            Output("end_stiffener_width", "Least width of each end stiffener, b_f/2 − t_w.", "mm"),
            Output("end_stiffener_thickness", "Least end stiffener thickness, max(0.75·t_w, 10 mm).", "mm"),
            Output("plastic_moment", "M_lp = f·W_p (W_p·f_y for GB 50017).", "kN*m", "M_lp", intermediate=True),
            Output("web_area", "A_w = (h − 2t_f)·t_w.", "mm**2", "A_w", intermediate=True),
            Output("axial_ratio", "N/(A·f), or N_p,l/(A·f_y) for GB 50017.", "1", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "N ≤ 0.15·A·f:  V ≤ φ·V_l/γ_RE,   V_l = min(0.58·A_w·f_ay,  2·M_lp/a)",
            "N > 0.15·A·f:  V ≤ φ·V_lc/γ_RE",
            "V_lc = min(0.58·A_w·f_ay·√(1 − (N/(A·f))²),  2.4·M_lp·[1 − N/(A·f)]/a)",
            "A_w = (h − 2t_f)·t_w,   M_lp = f·W_p,   φ = 0.9,   γ_RE = 0.75",
            "N > 0.16·A·f:  a ≤ k·1.6·M_lp/V_l,   ρ = N/V",
            "k = 1 (ρ·A_w/A < 0.3),   1.15 − 0.5·ρ·A_w/A (otherwise)",
            "stiffener spacing ≤ 30·t_w − h/5 (a·V_l/M_lp ≤ 1.6),  52·t_w − h/5 (2.6 to 5)",
            "GB 50017:  V_l = min(A_w·f_yv,  2·W_p·f_y/a),   f_yv = 0.58·f_y",
            "N_p,l > 0.15·A·f_y:  V_lc = min(A_w·f_yv·√(1 − n²),  2.4·W_p·f_y·(1 − n)/a)",
            "n = N_p,l/(A·f_y),   V ≤ V_l or V_lc",
        ),
        assumptions=(
            "Between length ratios 1.6 and 2.6 the stiffener spacing limit is interpolated linearly in a·V_l/M_lp.",
            "The length and stiffener rules use V_l = 0.58·A_w·f_ay, the web shear yield value without axial reduction.",
            "With option gb50017 the length and stiffener rules of GB 50011 8.5.3 are still applied, with M_lp = "
            "W_p·f_y, since clause 17.2.8 gives only the shear capacity.",
        ),
        limitations=(
            "Doubly symmetric I sections only.",
            "Force amplification of the braces, beams and columns (8.2.3 item 5) and the width-to-thickness limits of "
            "table 8.5.1 are not covered.",
        ),
        sources=(GB_50011, GB_50017),
        related=("mechanical/G-8502", "mechanical/G-6008", "mechanical/G-8509"),
        formula=_formula,
    )
)
