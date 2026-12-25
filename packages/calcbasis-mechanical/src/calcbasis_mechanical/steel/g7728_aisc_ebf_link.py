"""mechanical/G-7728 — link of an eccentrically braced frame, AISC 341-22 section F3."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7728"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d, bf, tf, tw, fy = v["depth"], v["flange_width"], v["flange_thickness"], v["web_thickness"], v["yield_strength"]
    box, length = v["shape"] == "box", v["link_length"]
    level = 1.5 if v["design_method"] == "ASD" else 1.0
    inner, clear = d - 2.0 * tf, bf - 2.0 * tw
    if min(inner, clear) <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plates do not leave a section. No result is returned.",
            hint="Check the dimensions of the link.",
        )
    axial = v["axial_force"] * 1e3 / (v["area"] * 1e2 * fy)
    stress = level * axial
    if stress >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force alone yields the link. No result is returned.",
            hint="Check the axial force and the area.",
        )
    web = (2.0 if box else 1.0) * inner * tw
    pure = 0.6 * fy * web / 1e3
    moment = fy * v["plastic_modulus"] / 1e3
    shear = pure
    if stress > 0.15:
        shear, moment = pure * sqrt(1.0 - stress**2), moment * (1.0 - stress) / 0.85
    unit = moment * 1e3 / shear
    nominal = min(shear, 2.0 * moment * 1e3 / length)
    ratio = length / unit
    allowed = 0.08 if ratio <= 1.6 else 0.02 if ratio >= 2.6 else 0.08 - 0.06 * (ratio - 1.6)
    adjusted = (1.4 if box else 1.25) * v["ry"] * nominal
    out = {
        "nominal_shear": nominal,
        "available_shear": 0.9 * nominal if level == 1.0 else nominal / 1.67,
        "length_ratio": ratio,
        "rotation_limit": allowed,
        "adjusted_shear": adjusted,
        "adjusted_moment": adjusted * length / 2e3,
        "beam_shear_demand": 0.88 * adjusted,
        "plastic_shear": shear,
        "plastic_moment": moment,
        "shear_link_length": 1.6 * unit,
        "axial_ratio": stress,
    }
    rotation = v["link_rotation"]
    if rotation is not None:
        out["rotation_use"] = rotation / allowed
        if rotation > allowed:
            ctx.warn("rotation_too_large", f"The link rotation is above {allowed:.3f} rad.")
    if v["shear"] is not None:
        out["shear_use"] = v["shear"] / out["available_shear"]
        if out["shear_use"] > 1.0:
            ctx.warn("link_too_weak", "The required shear is above the available strength of the link.")
    if stress > 0.15:
        if not v["shear"]:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the required shear is missing. No result is returned.",
                hint="With an axial force above 0.15 P_y the greatest link length depends on the shear. Enter shear.",
            )
        rho = axial / (v["shear"] / pure)
        out["length_limit"] = 1.6 * unit * (1.0 if rho <= 0.5 else 1.15 - 0.3 * rho)
        if length > out["length_limit"]:
            ctx.warn(
                "link_too_long",
                f"With this axial force the link may be at most {max(out['length_limit'], 0.0):.0f} mm long.",
            )
    used = min(max(allowed if rotation is None else rotation, 0.02), 0.08)
    if box:
        out |= {"end_stiffener_thickness": max(0.75 * tw, 13.0), "end_stiffener_width": clear / 2.0}
        if ratio <= 1.6 and inner / tw >= 0.67 * sqrt(200000.0 / (v["ry"] * fy)):
            out["stiffener_spacing"] = 20.0 * tw - inner / 8.0
        strong = (bf * d**3 - clear * inner**3) / 12.0
        weak = (d * bf**3 - inner * clear**3) / 12.0
        if weak <= 0.67 * strong:
            ctx.warn(
                "box_too_narrow",
                "The moment of inertia about the vertical axis must be above 0.67 times the other one.",
            )
    else:
        out |= {
            "end_stiffener_thickness": max(0.75 * tw, 10.0),
            "end_stiffener_width": clear / 2.0,
            "stiffener_thickness": max(tw, 10.0),
        }
        if ratio < 2.6:
            out["stiffener_spacing"] = (52.0 - 22.0 * (used - 0.02) / 0.06) * tw - d / 5.0
        if 1.6 < ratio <= 5.0:
            out["end_distance"] = 1.5 * bf
        if d >= 630.0 and ratio <= 5.0:
            ctx.warn(
                "stiffeners_both_sides",
                "The link is 630 mm deep or more. Intermediate stiffeners go on both sides of the web.",
            )
    if out.get("stiffener_spacing", 1.0) <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the web is too thin for any stiffener spacing. No result is returned.",
            hint="Use a thicker web.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Link of an eccentrically braced frame: strength, length class, rotation limit and stiffeners (AISC 341-22)",
        version="1.0.0",
        summary="Shear strength of an I-shaped or box link, whether it yields in shear or in bending, its largest rotation, the spacing of its web stiffeners and the shear for which braces, beams and columns are designed.",
        keywords=(
            "eccentrically braced frame link AISC 341",
            "EBF link shear strength",
            "link rotation angle 0.08 rad",
            "link length 1.6Mp/Vp",
            "link stiffener spacing 30tw",
            "adjusted link shear 1.25RyVn",
            "AISC 341 F3",
            "偏心支撑 消能梁段 美标",
            "消能梁段 AISC 341 转角 加劲肋",
            "EBF 耗能梁段",
        ),
        inputs=(
            Param(
                "shape",
                "i_shape: rolled or built-up I-section. box: built-up box section with two webs.",
                kind="choice",
                choices=("i_shape", "box"),
                default="i_shape",
                default_reason="The common link.",
            ),
            Param("depth", "Overall depth of the link.", unit="mm", symbol="d", **_POS),
            Param("flange_width", "Width of the flange. For a box its outer width.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Thickness of the flange.", unit="mm", symbol="t_f", **_POS),
            Param("web_thickness", "Thickness of one web.", unit="mm", symbol="t_w", **_POS),
            Param("plastic_modulus", "Plastic modulus of the link.", unit="cm^3", symbol="Z", **_POS),
            Param("area", "Gross area of the link.", unit="cm^2", symbol="A_g", **_POS),
            Param("link_length", "Clear length of the link.", unit="mm", symbol="e", **_POS),
            Param("yield_strength", "Specified minimum yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "ry",
                "Expected over specified minimum yield stress, from table A3.2 of AISC 341.",
                unit="1",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "axial_force",
                "Required axial force of the link.",
                unit="kN",
                symbol="P_r",
                hard_min=0.0,
                default=0.0,
                default_reason="No axial force.",
            ),
            Param(
                "shear",
                "Required shear of the link, from the analysis.",
                unit="kN",
                symbol="V_r",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "link_rotation",
                "Inelastic link rotation at the design earthquake displacement, in radians.",
                unit="1",
                symbol="γ_p",
                required=False,
                hard_min=0.0,
                hard_max=0.3,
            ),
            Param(
                "design_method",
                "LRFD or ASD. It sets the force level factor α_s, 1.0 or 1.5.",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="Strength design.",
            ),
        ),
        outputs=(
            Output("nominal_shear", "Nominal shear strength of the link.", "kN", "V_n"),
            Output("available_shear", "Design strength (LRFD) or allowable strength (ASD).", "kN", "V_c"),
            Output("shear_use", "Required over available shear.", "1", "U_V"),
            Output(
                "length_ratio",
                "Link length over M_p/V_p. Up to 1.6 the link yields in shear, from 2.6 in bending.",
                "1",
                "ρ",
            ),
            Output("rotation_limit", "Largest link rotation in radians.", "1", "γ_max"),
            Output("rotation_use", "Link rotation over its limit.", "1", "U_γ"),
            Output("stiffener_spacing", "Greatest distance between intermediate stiffeners.", "mm", "s"),
            Output("end_distance", "Distance of a stiffener from each end of the link.", "mm", "s_e"),
            Output("length_limit", "Greatest link length with a high axial force.", "mm", "e_max"),
            Output("adjusted_shear", "Link shear for the design of braces, columns and joints.", "kN", "V_a"),
            Output("adjusted_moment", "Link end moment with this shear.", "kN*m", "M_a"),
            Output("beam_shear_demand", "Link shear for the design of the beam outside the link.", "kN", "V_b"),
            Output("end_stiffener_thickness", "Least thickness of the stiffeners at the ends.", "mm", "t_es"),
            Output("end_stiffener_width", "Least width of each of these stiffeners.", "mm", "b_es"),
            Output("stiffener_thickness", "Least thickness of intermediate stiffeners on one side.", "mm", "t_is"),
            Output("plastic_shear", "Plastic shear strength.", "kN", "V_p", intermediate=True),
            Output("plastic_moment", "Plastic moment.", "kN*m", "M_p", intermediate=True),
            Output("shear_link_length", "Longest shear link.", "mm", "e_s", intermediate=True),
            Output("axial_ratio", "Axial force over the yield force, with α_s.", "1", "η", intermediate=True),
        ),
        formulas=(
            "A_lw = (d − 2·t_f)·t_w (I-shape), 2·(d − 2·t_f)·t_w (box)",
            "η = α_s·P_r/(F_y·A_g)",
            "V_p = 0.6·F_y·A_lw·√(1 − η²), M_p = F_y·Z·(1 − η)/0.85; η ≤ 0.15: without η",
            "V_n = min(V_p; 2·M_p/e), V_c = 0.90·V_n or V_n/1.67",
            "ρ = e/(M_p/V_p), e_s = 1.6·M_p/V_p",
            "γ_max = 0.08 (ρ ≤ 1.6), 0.02 (ρ ≥ 2.6), straight line between",
            "V_a = 1.25·R_y·V_n (I-shape), 1.4·R_y·V_n (box)",
            "M_a = V_a·e/2, V_b = 0.88·V_a",
            "I-shape, ρ < 2.6: s = (52 − 22·(γ_p − 0.02)/0.06)·t_w − d/5",
            "I-shape, 1.6 < ρ ≤ 5: s_e = 1.5·b_f",
            "box, ρ ≤ 1.6: s = 20·t_w − (d − 2·t_f)/8",
            "η > 0.15: e_max = e_s·(1.15 − 0.3·ρ′) ≤ e_s, ρ′ = (P_r/P_y)/(V_r/V_y)",
            "t_es = max(0.75·t_w; 10 mm), box 13 mm; b_es = (b_f − 2·t_w)/2; t_is = max(t_w; 10 mm)",
        ),
        assumptions=(
            "Without a link rotation the stiffener spacing uses the rotation limit, which is safe.",
            "Both ends of the link reach the same moment.",
        ),
        limitations=(
            "Hollow sections may not be used as links, and the web may have no doubler plates or holes.",
            "Width-to-thickness ratios are in G-1407. Both flanges need braces at the ends of the link.",
            "Short links at a column get a larger moment at the column. Joints of links to columns need tests or a reinforced end.",
            "Box links need no intermediate stiffeners when the web ratio is below 0.67·√(E/(R_y·F_y)) or the link is longer than e_s.",
            "Welds of the stiffeners must carry their yield force to the web.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections F3.3, F3.4a and F3.5b, equations F3-1 to F3-13; commentary equations C-F3-1 to C-F3-4",
                note="Strength, rotation, length and stiffeners of links and the adjusted link shear. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Moments of inertia of the box section.",
            ),
        ),
        related=(
            "mechanical/G-8506",
            "mechanical/G-1407",
            "mechanical/G-8508",
        ),
        formula=_formula,
    )
)
