"""mechanical/G-7717 — horizontal girder of a miter gate leaf as one half of a three-hinged arch."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7717"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    span, slope = v["leaf_length"], v["miter_slope"]
    load, wet, arm = v["line_load"], v["work_line_depth"], v["eccentricity"]
    if arm > wet:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the neutral axis lies outside the loaded face. No result is returned.",
            hint="Measure both distances from the work line towards the water. The eccentricity is the smaller one.",
        )
    shear = load * span / 2.0
    thrust = shear / slope
    push = load * wet  # water on the end faces between the skin plate and the work line
    axial = thrust + push
    moment = abs(shear * span / 4.0 - thrust * arm - push * (arm - wet / 2.0))
    fy, area = v["yield_strength"], v["area"]
    strong = span * 1e3 / v["radius_strong"]
    weak = v["weak_length_factor"] * v["brace_spacing"] * 1e3 / v["radius_weak"]
    slender = max(strong, weak)
    grade = slender / pi * sqrt(fy / v["elastic_modulus"])
    stress = 0.658 ** (grade**2) * fy if grade <= 1.5 else 0.877 / grade**2 * fy
    alpha = v["reliability_factor"]
    column = alpha * v["column_factor"] * stress * area / 1e3
    euler = pi**2 * v["elastic_modulus"] * area / strong**2 / 1e3
    if axial >= euler:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force reaches the Euler load of the girder. No result is returned.",
            hint="Take a deeper girder.",
        )
    grow = 1.0 / (1.0 - axial / euler)
    bending = alpha * v["resistance_factor"] * fy * v["plastic_modulus"] / 1e6
    first, second = axial / column, grow * moment / bending
    out = {
        "end_shear": shear,
        "axial_force": axial,
        "first_order_moment": moment,
        "moment": grow * moment,
        "miter_force": sqrt(shear**2 + thrust**2),
        "slenderness": slender,
        "column_strength": column,
        "bending_strength": bending,
        "amplifier": grow,
        "use": first + 8.0 / 9.0 * second if first >= 0.2 else first / 2.0 + second,
        "shear_use": shear / (alpha * v["resistance_factor"] * 0.6 * fy * v["web_area"] / 1e3),
    }
    if out["use"] > 1.0:
        ctx.warn(
            "girder_too_weak", "The girder is too weak for axial force and bending together. Take a larger section."
        )
    if out["shear_use"] > 1.0:
        ctx.warn("shear_too_large", "The web is too weak for the shear at the ends. Take a thicker web there.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal girder of a miter lock gate: thrust, bending and beam-column check, EM 1110-2-2105",
        version="1.1.0",
        summary="Girder of a closed miter gate leaf that presses against the other leaf and the lock wall like a three-hinged arch: axial force, bending moment, end shear and the check of the section.",
        keywords=(
            "miter gate girder design",
            "lock gate three-hinged arch thrust",
            "EM 1110-2-2105 miter gate",
            "miter gate leaf axial force",
            "人字闸门 主横梁 轴力",
            "船闸 人字门 三铰拱",
            "人字门 主梁 压弯",
            "horizontally framed miter gate",
        ),
        inputs=(
            Param("line_load", "Water load on the girder with its factors.", unit="kN/m", symbol="w", **_POS),
            Param(
                "leaf_length",
                "Length of the leaf between the contact points at the wall and at the miter.",
                unit="m",
                symbol="L",
                **_POS,
            ),
            Param(
                "miter_slope",
                "Slope of the closed leaf against a line across the lock, as a ratio.",
                unit="1",
                symbol="m",
                default=0.3333333333333333,
                default_reason="1 on 3, which gives the forces of the worked example.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "work_line_depth",
                "Distance from the work line, which joins the contact points, to the skin plate.",
                unit="m",
                symbol="d_w",
                **_POS,
            ),
            Param(
                "eccentricity",
                "Distance from the work line to the neutral axis of the girder, on the water side.",
                unit="m",
                symbol="e",
                hard_min=0.0,
            ),
            Param("area", "Area of the girder with the plate that works with it.", unit="mm^2", symbol="A", **_POS),
            Param("plastic_modulus", "Plastic section modulus.", unit="mm^3", symbol="Z", **_POS),
            Param(
                "radius_strong",
                "Radius of gyration for bending in the plane of the girder.",
                unit="mm",
                symbol="r_x",
                **_POS,
            ),
            Param("radius_weak", "Radius of gyration for the other axis.", unit="mm", symbol="r_y", **_POS),
            Param("web_area", "Area of the web for shear, depth times thickness.", unit="mm^2", symbol="A_w", **_POS),
            Param(
                "brace_spacing",
                "Spacing of the diaphragms that hold the girder sideways.",
                unit="m",
                symbol="L_b",
                **_POS,
            ),
            Param(
                "weak_length_factor",
                "Effective length factor between the diaphragms.",
                unit="1",
                symbol="K_y",
                default=0.65,
                default_reason="Value of the worked example.",
                **_POS,
            ),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "reliability_factor",
                "Reliability factor: 0.9, or 0.85 for gates that stay under water or stand in salt water, 1.0 for flood closure gates.",
                unit="1",
                symbol="α",
                default=0.9,
                default_reason="Common value of the manual.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "resistance_factor",
                "Resistance factor for bending.",
                unit="1",
                symbol="φ",
                default=0.9,
                default_reason="Value of the manual.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "column_factor",
                "Resistance factor for compression.",
                unit="1",
                symbol="φ_c",
                default=0.85,
                default_reason="Value of the manual.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("use", "Use of the section by axial force and bending.", "1", "η"),
            Output("shear_use", "End shear over the shear strength.", "1", "η_v"),
            Output("axial_force", "Axial compression of the girder.", "kN", "N"),
            Output("moment", "Bending moment at mid-length with the second-order effect.", "kN*m", "M"),
            Output("end_shear", "Shear at the ends.", "kN", "V"),
            Output(
                "miter_force",
                "Force at the miter contact and at the wall, without the water on the end faces.",
                "kN",
                "R",
            ),
            Output(
                "first_order_moment",
                "Bending moment at mid-length without that effect.",
                "kN*m",
                "M_1",
                intermediate=True,
            ),
            Output("slenderness", "Governing slenderness.", "1", "λ", intermediate=True),
            Output("column_strength", "Design strength in compression.", "kN", "N_d", intermediate=True),
            Output("bending_strength", "Design strength in bending.", "kN*m", "M_d", intermediate=True),
            Output("amplifier", "Factor of the second-order effect.", "1", "B_1", intermediate=True),
        ),
        formulas=(
            "V = w·L/2; H = V/m; N = H + w·d_w; R = √(V² + H²)",
            "M_1 = |w·L²/8 − H·e − w·d_w·(e − d_w/2)|",
            "λ = max(L/r_x, K_y·L_b/r_y); λ_c = λ/π·√(f_y/E)",
            "F_c = 0.658^(λ_c²)·f_y for λ_c ≤ 1.5, else 0.877/λ_c²·f_y",
            "N_d = α·φ_c·F_c·A; M_d = α·φ·f_y·Z",
            "N_e = π²·E·A/(L/r_x)²; B_1 = 1/(1 − N/N_e); M = B_1·M_1",
            "η = N/N_d + 8/9·M/M_d for N/N_d ≥ 0.2",
            "η = N/(2·N_d) + M/M_d for N/N_d < 0.2",
            "η_v = V/(α·φ·0.6·f_y·A_w)",
        ),
        assumptions=(
            "The gate is closed, both leaves are alike and carry the same load.",
            "The leaf touches the wall and the other leaf at one point each, on the work line.",
            "The section is compact, held sideways by the skin plate and the diaphragms, and reaches its plastic moment.",
        ),
        limitations=(
            "The manual prints the forces of its example, not their formulas. The forces here follow from statics and match its axial force, shear and moment.",
            "The moment is that at mid-length. Near the ends, where the thrust sits off the axis, the moment has the other sign.",
            "The web shear strength holds for a web that does not buckle. Check slender webs with a shear buckling rule.",
            "Barge impact, earthquake, gate torsion with the diagonals and fatigue are other load cases of the manual.",
            "Early design aid. The gate also needs its hinges, seals, fatigue details and operating loads checked by its designer.",
        ),
        sources=(
            Source(
                title="EM 1110-2-2105, Design of Hydraulic Steel Structures, with Change 1",
                publisher="US Army Corps of Engineers, 1993",
                url="https://apps.dtic.mil/sti/pdfs/ADA402910.pdf",
                license_status="public_domain",
                section="Appendix B, paragraphs B-2, B-4 and B-7, pages B-1 to B-4 and B-13 to B-16",
                note="Approved for public release. The forces are derived from statics and compared with the worked example.",
            ),
            Source(
                title="ANSI/AISC 360-22, Specification for Structural Steel Buildings",
                publisher="American Institute of Steel Construction",
                license_status="method_cited",
                section="Sections E3 and H1.1, equations E3-2, E3-3 and H1-1",
                note="Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7716",
            "mechanical/G-4401",
        ),
        formula=_formula,
    )
)
