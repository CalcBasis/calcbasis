"""mechanical/G-7754 — bolt holes in the beam flange at a plastic hinge, AISC 358-22 sections 9.7 and 13.5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7754"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    fy, fu, ry, rt = v["yield_strength"], v["tensile_strength"], v["ry"], v["rt"]
    if fu <= fy:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tensile strength is not above the yield stress. No result is returned.",
            hint="Exchange the two strengths.",
        )
    d, flange, wide, hole = v["beam_depth"], v["beam_flange_thickness"], v["beam_flange_width"], v["hole_diameter"]
    arm = d - flange
    if arm <= flange:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the flanges take the whole depth of the beam. No result is returned.",
            hint="Check the dimensions in mm.",
        )
    if 2.0 * (hole + 2.0) >= wide:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: two holes take the whole flange. No result is returned.",
            hint="Check hole_diameter in mm.",
        )
    gross = v["plastic_modulus"] * 1e3
    if gross <= wide * flange * arm * 0.999:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plastic modulus is below that of the two flanges alone. No result is returned.",
            hint="Enter the plastic modulus in cm^3 and the flange in mm.",
        )
    net = gross - 2.0 * (hole + 2.0) * flange * arm
    yielding, rupture = ry * fy * gross, rt * fu * net
    ratio = rupture / yielding
    room = 1.0 - ry * fy / (rt * fu)
    out = {
        "strength_ratio": ratio,
        "largest_hole": max(gross / (2.0 * flange * arm) * room - 2.0, 0.0),
        "net_plastic_modulus": net / 1e3,
        "rupture_moment": rupture / 1e6,
        "yield_moment": yielding / 1e6,
    }
    if ratio < 1.0 - 1e-9:
        ctx.warn(
            "holes_too_large",
            "The beam can break through the holes before it yields. Use smaller bolts, or a wider or thicker flange.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bolt holes in a beam flange at the plastic hinge: largest hole diameter (AISC 358-22)",
        version="1.0.0",
        summary="Checks that a beam of a moment frame yields before it breaks through the bolt holes of its flanges, and gives the largest hole, for double-tee and bolted bracket joints.",
        keywords=(
            "AISC 358",
            "prequalified moment connection",
            "抗震节点 美标 AISC 358",
            "beam flange net section seismic",
            "maximum bolt hole diameter beam flange",
            "net section fracture plastic hinge",
            "Zb net beam holes",
            "expected tensile strength Rt",
            "梁翼缘 螺栓孔 塑性铰",
            "翼缘 净截面 断裂 抗震",
            "最大孔径 梁翼缘 AISC 358",
        ),
        inputs=(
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
            Param(
                "rt",
                "Expected over specified minimum tensile strength, from Table A3.2 of AISC 341.",
                unit="1",
                symbol="R_t",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param("beam_depth", "Depth of the beam.", unit="mm", symbol="d", **_POS),
            Param("beam_flange_width", "Width of the beam flange.", unit="mm", symbol="b_f", **_POS),
            Param("beam_flange_thickness", "Thickness of the beam flange.", unit="mm", symbol="t_bf", **_POS),
            Param("plastic_modulus", "Plastic modulus of the beam without holes.", unit="cm^3", symbol="Z_b", **_POS),
            Param(
                "hole_diameter",
                "Nominal diameter of the holes in the beam flange. There are two in a row.",
                unit="mm",
                symbol="d_hole",
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "strength_ratio", "Moment at rupture over moment at yielding, both expected. It must reach 1.", "1", "R"
            ),
            Output("largest_hole", "Largest nominal hole diameter for this beam.", "mm", "d_max"),
            Output("net_plastic_modulus", "Plastic modulus with holes in both flanges.", "cm^3", "Z_net"),
            Output(
                "rupture_moment", "Expected moment at rupture of the net section.", "kN*m", "M_u", intermediate=True
            ),
            Output("yield_moment", "Expected plastic moment of the full section.", "kN*m", "M_p", intermediate=True),
        ),
        formulas=(
            "Z_net = Z_b − 2·(d_hole + 2)·t_bf·(d − t_bf)",
            "M_u = R_t·F_u·Z_net, M_p = R_y·F_y·Z_b",
            "R = M_u/M_p ≥ 1",
            "d_max = Z_b/(2·t_bf·(d − t_bf))·(1 − R_y·F_y/(R_t·F_u)) − 2",
        ),
        assumptions=(
            "Two holes in a row in each flange count, with 2 mm added to the diameter. This is the simple way of the standard.",
            "The beam is symmetric, and the net section is at the plastic hinge.",
        ),
        limitations=(
            "This only compares yielding with rupture of the whole section. Bolts, bearing, tearout and block shear need their own checks.",
            "Beams with a reduced section have the hinge away from the holes and do not need this check.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 358-22, Prequalified Connections for Special and Intermediate Steel Moment Frames for Seismic Applications, August 18, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section 13.5, step 2, equations 13.5-1 and 13.5-2M; section 9.7, step 10, equations 9.7-5 and 9.7-6M",
                note="Net section of the beam at the plastic hinge. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7750",
            "mechanical/G-7753",
            "mechanical/G-7729",
        ),
        formula=_formula,
    )
)
