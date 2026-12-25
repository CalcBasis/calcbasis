"""mechanical/G-7729 — beam shear and moments at plastic hinges, AISC 341-22 chapter E and AISC 358-22."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7729"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    fy, ry, frame = v["yield_strength"], v["ry"], v["frame"]
    away, clear = v["hinge_distance"], v["clear_span"] * 1e3
    if frame == "OMF" and away > 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: ordinary moment frames take the hinge at the column face. No result is returned.",
            hint="Use hinge_distance 0.",
        )
    if frame == "SMF":
        if v["tensile_strength"] is None and v["peak_factor"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the tensile strength is missing. No result is returned.",
                hint="Enter tensile_strength, or peak_factor for a joint with its own value.",
            )
        peak = v["peak_factor"] or min((fy + v["tensile_strength"]) / (2.0 * fy), 1.2)
    else:
        peak = 1.1
        if v["peak_factor"] is not None:
            ctx.warn("peak_factor_not_used", "Intermediate and ordinary moment frames use the factor 1.1.")
    hinge = peak * ry * fy * v["plastic_modulus"] / 1e3
    both = v["moment_ends"] == "both"
    between = clear - (2.0 if both else 1.0) * away
    if between <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no beam is left between the plastic hinges. No result is returned.",
            hint="Check the clear span and the hinge distance.",
        )
    quake = (2.0 if both else 1.0) * hinge * 1e3 / between
    # reaction at the hinge of the free body between the hinges (or between the hinge and the pinned end)
    gravity = v["gravity_load"] * between / 2e3
    if v["point_load"] > 0.0:
        place = clear / 2.0 if v["point_load_position"] is None else v["point_load_position"] * 1e3
        if not away < place < away + between:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the point load is not between the hinges. No result is returned.",
                hint="Enter its distance from the column face at the end that is checked.",
            )
        gravity += v["point_load"] * (away + between - place) / between
    shear = quake + gravity
    return {
        "hinge_shear": shear,
        "face_shear": shear + v["gravity_load"] * away / 1e3,
        "seismic_shear": quake,
        "gravity_shear": gravity,
        "hinge_moment": hinge,
        "face_moment": hinge + shear * away / 1e3,
        "hinge_spacing": between / 1e3,
        "peak_factor_used": peak,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam shear with plastic hinges at the ends: special, intermediate and ordinary moment frames (AISC 341-22)",
        version="1.0.0",
        summary="Shear of a moment frame beam when plastic hinges form at its ends, with the gravity load, and the moment and shear at the column face for the joint, the panel zone and the column.",
        keywords=(
            "beam shear capacity design AISC 341",
            "Ecl 2Mpr/Lh",
            "1.1RyMp beam shear",
            "probable maximum moment at plastic hinge",
            "Vh AISC 358",
            "moment at column face Mf",
            "OMF connection shear",
            "梁端剪力 塑性铰 美标",
            "1.1RyMp 梁端剪力",
            "抗弯框架 梁 强剪弱弯 AISC",
        ),
        inputs=(
            Param(
                "frame",
                "SMF, IMF or OMF: special, intermediate or ordinary moment frame.",
                kind="choice",
                choices=("SMF", "IMF", "OMF"),
            ),
            Param(
                "plastic_modulus",
                "Plastic modulus of the beam at the hinge. For a reduced beam section the reduced value.",
                unit="cm^3",
                symbol="Z_e",
                **_POS,
            ),
            Param("yield_strength", "Specified minimum yield stress of the beam.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "tensile_strength",
                "Specified minimum tensile strength of the beam. For special frames.",
                unit="MPa",
                symbol="F_u",
                required=False,
                **_POS,
            ),
            Param(
                "ry",
                "Expected over specified minimum yield stress of the beam, from table A3.2 of AISC 341.",
                unit="1",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "peak_factor",
                "Factor for the peak strength of the joint. Leave out for the general rule of AISC 358; 1.4 for WUF-W joints.",
                unit="1",
                symbol="C_pr",
                required=False,
                hard_min=1.0,
                hard_max=1.6,
            ),
            Param("clear_span", "Clear span between the column faces.", unit="m", symbol="L_cl", **_POS),
            Param(
                "hinge_distance",
                "Distance from the column face to the plastic hinge, from AISC 358 for the type of joint. 0 for ordinary frames and WUF-W joints.",
                unit="mm",
                symbol="S_h",
                hard_min=0.0,
                default=0.0,
                default_reason="Hinge at the column face.",
            ),
            Param(
                "moment_ends",
                "both: moment joints at both ends. one: the other end is pinned.",
                kind="choice",
                choices=("both", "one"),
                default="both",
                default_reason="The common beam.",
            ),
            Param(
                "gravity_load",
                "Uniform load of the combination 1.2D + f_1L + 0.15S.",
                unit="kN/m",
                symbol="w",
                hard_min=0.0,
                default=0.0,
                default_reason="No gravity load.",
            ),
            Param(
                "point_load",
                "Point load of the same combination.",
                unit="kN",
                symbol="P",
                hard_min=0.0,
                default=0.0,
                default_reason="No point load.",
            ),
            Param(
                "point_load_position",
                "Distance of the point load from the column face at the end that is checked. Leave out for the middle of the span.",
                unit="m",
                symbol="x_P",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("hinge_shear", "Shear at the plastic hinge.", "kN", "V_h"),
            Output("face_shear", "Shear at the column face, for the beam and its joint.", "kN", "V_u"),
            Output("face_moment", "Moment at the column face.", "kN*m", "M_f"),
            Output("hinge_moment", "Moment at the plastic hinge.", "kN*m", "M_pr"),
            Output("seismic_shear", "Part of the shear from the hinge moments.", "kN", "E_cl"),
            Output("gravity_shear", "Part of the shear from the gravity load.", "kN", "V_g"),
            Output(
                "hinge_spacing",
                "Distance between the hinges, or from the hinge to the pinned end.",
                "m",
                "L_h",
                intermediate=True,
            ),
            Output("peak_factor_used", "Factor on the expected plastic moment.", "1", "k", intermediate=True),
        ),
        formulas=(
            "SMF: k = C_pr = (F_y + F_u)/(2·F_y) ≤ 1.2; IMF, OMF: k = 1.1",
            "M_pr = k·R_y·F_y·Z_e",
            "both ends: L_h = L_cl − 2·S_h, E_cl = 2·M_pr/L_h",
            "one end: L_h = L_cl − S_h, E_cl = M_pr/L_h",
            "V_g = w·L_h/2 + P·(L_h + S_h − x_P)/L_h",
            "V_h = E_cl + V_g, V_u = V_h + w·S_h",
            "M_f = M_pr + V_h·S_h",
        ),
        assumptions=(
            "The gravity shear and the shear of the hinge moments add at the end that is checked.",
            "The forces are at the LRFD level. Divide the seismic part by 1.5 for ASD.",
        ),
        limitations=(
            "Joints from AISC 358 can have their own factor and hinge place, for example 1.4 for WUF-W. AISC 358 values are also permitted for intermediate frames.",
            "In ordinary frames the joint may also be designed for the largest moment that the frame can bring to it.",
            "The shear strength of the beam is not checked.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections E1.6b, E2.6d and E3.6d, equations E1-1, E2-1 and E3-5",
                note="Seismic shear of the beam in the three kinds of frame. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="ANSI/AISC 358-22, Prequalified Connections for Special and Intermediate Steel Moment Frames for Seismic Applications, August 18, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section 2.4, equations 2.4-1 to 2.4-4",
                note="Probable moment, shear and column face moment. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Shear from a point load and from a beam with one moment joint.",
            ),
        ),
        related=(
            "mechanical/G-7725",
            "mechanical/G-7724",
            "mechanical/G-7723",
            "mechanical/G-8509",
        ),
        formula=_formula,
    )
)
