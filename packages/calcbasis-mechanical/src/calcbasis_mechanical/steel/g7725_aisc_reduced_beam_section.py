"""mechanical/G-7725 — reduced beam section joint, AISC 358-22 chapter 5."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7725"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d, bf, tf = v["beam_depth"], v["flange_width"], v["flange_thickness"]
    a, b, c = v["cut_start"], v["cut_length"], v["cut_depth"]
    fy, ry, special = v["yield_strength"], v["ry"], v["frame"] == "SMF"
    if c > 0.25 * bf * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cut is deeper than a quarter of the flange width. No result is returned.",
            hint="Use at most 0.25 b_f. If this is not enough, use a heavier column or a longer span.",
        )
    if c < 0.1 * bf * (1.0 - 1e-9) or not (
        0.5 * bf * (1 - 1e-9) <= a <= 0.75 * bf * (1 + 1e-9) and 0.65 * d * (1 - 1e-9) <= b <= 0.85 * d * (1 + 1e-9)
    ):
        ctx.warn(
            "cut_outside_limits",
            "The joint is prequalified for a from 0.5 to 0.75 b_f, b from 0.65 to 0.85 d and c from 0.1 to 0.25 b_f.",
        )
    gross = v["plastic_modulus"] * 1e3
    reduced = gross - 2.0 * c * tf * (d - tf)
    if reduced <= 0.0 or 2.0 * tf >= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plastic modulus does not fit the beam. No result is returned.",
            hint="Check the plastic modulus and the dimensions of the beam.",
        )
    away = a + b / 2.0
    clear = v["clear_span"] * 1e3
    between = clear - 2.0 * away
    if between <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no beam is left between the plastic hinges. No result is returned.",
            hint="Check the clear span and the cut.",
        )
    peak = min((fy + v["tensile_strength"]) / (2.0 * fy), 1.2)
    hinge = peak * ry * fy * reduced
    shear = 2.0 * hinge / between + v["gravity_load"] * between / 2.0
    face = hinge + shear * away
    expected = ry * fy * gross
    radius = (4.0 * c**2 + b**2) / (8.0 * c)
    width = bf - 2.0 * (c - radius + sqrt(radius**2 - (b / 3.0) ** 2))
    limit = (0.30 if special else 0.38) * sqrt(200000.0 / (ry * fy))
    slender = width / (2.0 * tf)
    if face > expected:
        ctx.warn(
            "face_moment_too_high",
            "The moment at the column face is above the expected plastic moment of the beam. Cut deeper, up to 0.25 b_f, or move the cut closer.",
        )
    if slender > limit:
        ctx.warn("flange_too_slender", f"The flange ratio {slender:.2f} is above the limit {limit:.2f}.")
    if tf > 54.0:
        ctx.warn("flange_too_thick", "The joint is prequalified for flanges up to 54 mm (2 1/8 in).")
    if clear / d < (7.0 if special else 5.0):
        ctx.warn(
            "beam_too_short",
            "The clear span is below 7 beam depths (special frame) or 5 beam depths (intermediate frame).",
        )
    return {
        "face_moment_ratio": face / expected,
        "hinge_moment": hinge / 1e6,
        "hinge_distance": away,
        "hinge_shear": shear / 1e3,
        "face_moment": face / 1e6,
        "face_shear": (shear + v["gravity_load"] * away) / 1e3,
        "reduced_modulus": reduced / 1e3,
        "cut_radius": radius,
        "drift_factor": 1.0 + 0.4 * c / bf,
        "protected_length": a + b,
        "brace_limit": a + b + d / 2.0,
        "flange_ratio": slender,
        "flange_limit": limit,
        "expected_moment": expected / 1e6,
        "peak_factor": peak,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reduced beam section (RBS, dog bone) moment joint: cut, hinge moment and column face moment (AISC 358-22)",
        version="1.0.0",
        summary="Checks the cut of a reduced beam section joint and gives the probable moment and shear at the plastic hinge and at the column face, for special and intermediate moment frames.",
        keywords=(
            "reduced beam section AISC 358",
            "RBS connection design",
            "dogbone connection",
            "AISC 358 chapter 5",
            "plastic hinge location RBS",
            "Zrbs",
            "prequalified moment connection",
            "削弱式梁 美标",
            "狗骨式 AISC 358",
            "RBS 节点 塑性铰 弯矩",
            "梁翼缘削弱",
        ),
        inputs=(
            Param(
                "frame",
                "SMF: special moment frame. IMF: intermediate moment frame.",
                kind="choice",
                choices=("SMF", "IMF"),
                default="SMF",
                default_reason="Special moment frame.",
            ),
            Param("beam_depth", "Depth of the beam.", unit="mm", symbol="d", **_POS),
            Param("flange_width", "Width of the beam flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Thickness of the beam flange.", unit="mm", symbol="t_f", **_POS),
            Param("plastic_modulus", "Plastic modulus of the full beam.", unit="cm^3", symbol="Z_x", **_POS),
            Param("cut_start", "Distance from the column face to the start of the cut.", unit="mm", symbol="a", **_POS),
            Param("cut_length", "Length of the cut.", unit="mm", symbol="b", **_POS),
            Param(
                "cut_depth",
                "Depth of the cut at its middle, on each side of the flange.",
                unit="mm",
                symbol="c",
                **_POS,
            ),
            Param("clear_span", "Clear span between the column faces.", unit="m", symbol="L_cl", **_POS),
            Param(
                "gravity_load",
                "Uniform load of the combination 1.2D + f_1L + 0.15S.",
                unit="kN/m",
                symbol="w",
                hard_min=0.0,
                default=0.0,
                default_reason="No gravity load.",
            ),
            Param("yield_strength", "Specified minimum yield stress of the beam.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "tensile_strength", "Specified minimum tensile strength of the beam.", unit="MPa", symbol="F_u", **_POS
            ),
            Param(
                "ry",
                "Expected over specified minimum yield stress of the beam, from table A3.2 of AISC 341.",
                unit="1",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output(
                "face_moment_ratio",
                "Moment at the column face over the expected plastic moment of the beam. At most 1.",
                "1",
                "M_f/M_pe",
            ),
            Output("hinge_moment", "Probable maximum moment at the plastic hinge.", "kN*m", "M_pr"),
            Output("hinge_distance", "Distance from the column face to the plastic hinge.", "mm", "S_h"),
            Output("hinge_shear", "Shear at the plastic hinge.", "kN", "V_h"),
            Output("face_moment", "Probable maximum moment at the column face.", "kN*m", "M_f"),
            Output("face_shear", "Shear at the column face, for the beam and the web joint.", "kN", "V_u"),
            Output("reduced_modulus", "Plastic modulus at the middle of the cut.", "cm^3", "Z_RBS"),
            Output("cut_radius", "Radius of the cut.", "mm", "R"),
            Output("drift_factor", "Factor on the elastic drift of the frame without cuts.", "1", "k_d"),
            Output("protected_length", "Protected zone, from the column face.", "mm", "L_pz"),
            Output("brace_limit", "Farthest place of the brace next to the cut, from the column face.", "mm", "L_br"),
            Output("flange_ratio", "Flange ratio at the ends of the middle two thirds of the cut.", "1", "b/2t"),
            Output("flange_limit", "Limit of this ratio.", "1", "λ"),
            Output("expected_moment", "Expected plastic moment of the full beam.", "kN*m", "M_pe", intermediate=True),
            Output("peak_factor", "Factor for the peak strength.", "1", "C_pr", intermediate=True),
        ),
        formulas=(
            "0.5·b_f ≤ a ≤ 0.75·b_f, 0.65·d ≤ b ≤ 0.85·d, 0.1·b_f ≤ c ≤ 0.25·b_f",
            "Z_RBS = Z_x − 2·c·t_f·(d − t_f)",
            "C_pr = (F_y + F_u)/(2·F_y) ≤ 1.2, M_pr = C_pr·R_y·F_y·Z_RBS",
            "S_h = a + b/2, L_h = L_cl − 2·S_h",
            "V_h = 2·M_pr/L_h + w·L_h/2, V_u = V_h + w·S_h",
            "M_f = M_pr + V_h·S_h",
            "M_pe = R_y·F_y·Z_x, M_f/M_pe ≤ 1",
            "R = (4·c² + b²)/(8·c)",
            "b_e = b_f − 2·(c − R + √(R² − (b/3)²)), b/2t = b_e/(2·t_f)",
            "λ = 0.30·√(E/(R_y·F_y)) (SMF), 0.38·√(E/(R_y·F_y)) (IMF)",
            "k_d = 1 + 0.4·c/b_f",
            "L_pz = a + b, L_br = a + b + d/2",
        ),
        assumptions=(
            "Both ends of the beam have the same joint, and the gravity load is uniform.",
            "The cut is one arc of a circle.",
            "E is 200 000 MPa (29 000 ksi).",
        ),
        limitations=(
            "The beam must not be deeper than a W44 (W1100) or heavier than 610 kg/m (408 lb/ft), and rolled columns not deeper than a W40 (W1000).",
            "Welds, the web joint, continuity plates, panel zone and column strength need their own checks: G-7724 and G-7723.",
            "A heavy gravity load can move the hinge away from the cut.",
            "With 0.7S instead of 0.15S for roofs that hold their snow, enter the larger load.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 358-22, Prequalified Connections for Special and Intermediate Steel Moment Frames for Seismic Applications, August 18, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections 2.4, 5.3 and 5.7, equations 2.4-1 to 2.4-4 and 5.7-1 to 5.7-7",
                note="Limits of the cut, probable moment, shear, column face moment and the limits of the beam. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Tables D1.1b",
                note="Limits of the flange ratio. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Radius of the cut, flange width inside the cut and the shear of the uniform load.",
            ),
        ),
        related=(
            "mechanical/G-6107",
            "mechanical/G-7724",
            "mechanical/G-7723",
            "mechanical/G-8508",
            "mechanical/G-7729",
        ),
        formula=_formula,
    )
)
