"""mechanical/G-7752 — slotted web moment joint, AISC 358-22 section 14.7."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7752"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    fy, ry, d, tbf, bf, web = (
        v["yield_strength"],
        v["ry"],
        v["beam_depth"],
        v["beam_flange_thickness"],
        v["beam_flange_width"],
        v["beam_web_thickness"],
    )
    if v["tensile_strength"] <= fy:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tensile strength is not above the yield stress. No result is returned.",
            hint="Exchange the two strengths.",
        )
    clear, width, plate, high, flat = (
        v["clear_span"] * 1e3,
        v["shear_plate_width"],
        v["shear_plate_thickness"],
        v["shear_plate_height"],
        v["flat_web_depth"],
    )
    if flat >= d or high > flat:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the shear plate does not fit into the flat depth of the web. No result is returned.",
            hint="Order of the depths: shear_plate_height, flat_web_depth, beam_depth.",
        )
    if clear <= 2.0 * width:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the clear span is not above twice the plate width. No result is returned.",
            hint="The span is in m, the plate width in mm.",
        )
    modulus = v["plastic_modulus"] * 1e3
    peak = min((fy + v["tensile_strength"]) / (2.0 * fy), 1.2)
    hinge = peak * ry * fy * modulus
    shear = 2.0 * hinge / (clear - 2.0 * width) + v["gravity_shear"] * 1e3
    slots = (1.5 * bf, 0.60 * tbf * sqrt(2e5 / (ry * fy)), d / 2.0, width + (clear / 2.0 - width) / 10.0)
    slot = min(slots)
    needed = max(2.0 / 3.0 * web, 10.0, peak * 6.0 / high**2 * modulus * width / (clear / 2.0 - width))
    share = plate / (plate + web)
    moment = peak * share * (high / flat) ** 2 * web * flat**2 / 4.0 * ry * fy
    force = shear * share
    out = {
        "slot_length": slot,
        "slot_length_least": 0.9 * slot,
        "slot_length_most": 1.1 * slot,
        "plate_thickness_required": needed,
        "plate_width_least": slot / 3.0,
        "plate_width_most": min(slot / 2.0, 150.0),
        "weld_moment": moment / 1e6,
        "weld_shear": force / 1e3,
        "weld_eccentricity": moment / force,
        "face_moment": (hinge + shear * width) / 1e6,
        "hinge_moment": hinge / 1e6,
        "hinge_shear": shear / 1e3,
        "peak_factor": peak,
        "plate_share": share,
    }
    if plate < needed - 1e-9:
        ctx.warn("shear_plate_too_thin", "The shear plate is thinner than the least thickness.")
    if not out["plate_width_least"] - 1e-9 <= width <= out["plate_width_most"] + 1e-9:
        ctx.warn(
            "shear_plate_width",
            "The width of the shear plate is outside its limits: one third to one half of the slot length, and at most 150 mm.",
        )
    if not 25.0 - 1e-9 <= flat - high <= 75.0 + 1e-9:
        ctx.warn("shear_plate_height", "The shear plate should be 25 to 75 mm lower than the flat depth of the web.")
    if clear / d < 6.4:
        ctx.warn(
            "short_span", "The clear span is below 6.4 times the beam depth. The joint is not prequalified for it."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slotted web moment joint: slot length, shear plate and weld forces (AISC 358-22)",
        version="1.0.0",
        summary="Length of the slots beside the beam flanges, size of the shear plate, and the moment and shear of the plate weld for a slotted web joint of a special moment frame, with the moment at the column face.",
        keywords=(
            "AISC 358",
            "prequalified moment connection",
            "抗震节点 美标 AISC 358",
            "slotted web connection",
            "slotted web beam moment connection",
            "SW connection special moment frame",
            "beam web slot length",
            "shear plate weld eccentricity",
            "腹板开缝节点",
            "梁腹板开缝 梁柱节点 抗震",
            "开缝长度 剪切板 AISC 358",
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
            Param("beam_depth", "Depth of the beam.", unit="mm", symbol="d", **_POS),
            Param("beam_flange_width", "Width of the beam flange.", unit="mm", symbol="b_f", **_POS),
            Param("beam_flange_thickness", "Thickness of the beam flange.", unit="mm", symbol="t_bf", **_POS),
            Param("beam_web_thickness", "Thickness of the beam web.", unit="mm", symbol="t_w", **_POS),
            Param("flat_web_depth", "Flat depth of the web between the fillets.", unit="mm", symbol="T", **_POS),
            Param("plastic_modulus", "Plastic modulus of the beam.", unit="cm^3", symbol="Z_b", **_POS),
            Param("clear_span", "Clear span of the beam between the column faces.", unit="m", symbol="L_cl", **_POS),
            Param(
                "gravity_shear",
                "Shear at the hinge from the gravity load.",
                unit="kN",
                symbol="V_g",
                default=0.0,
                default_reason="No gravity load.",
                hard_min=0.0,
            ),
            Param(
                "shear_plate_width",
                "Width of the shear plate along the beam. The plastic hinge is at its end.",
                unit="mm",
                symbol="l_p",
                **_POS,
            ),
            Param("shear_plate_height", "Height of the shear plate.", unit="mm", symbol="h", **_POS),
            Param("shear_plate_thickness", "Thickness of the shear plate.", unit="mm", symbol="t_p", **_POS),
        ),
        outputs=(
            Output("slot_length", "Length of the slots. A deviation of 10 % is allowed.", "mm", "l_s"),
            Output("slot_length_least", "Least length of the slots.", "mm", "l_s,min"),
            Output("slot_length_most", "Greatest length of the slots.", "mm", "l_s,max"),
            Output("plate_thickness_required", "Least thickness of the shear plate.", "mm", "t_p,req"),
            Output("plate_width_least", "Least width of the shear plate.", "mm", "l_p,min"),
            Output("plate_width_most", "Greatest width of the shear plate.", "mm", "l_p,max"),
            Output("weld_moment", "Moment for the weld between plate and beam web.", "kN*m", "M_w"),
            Output("weld_shear", "Shear for this weld.", "kN", "V_w"),
            Output("weld_eccentricity", "Eccentricity of the shear for this weld.", "mm", "e_x"),
            Output("face_moment", "Probable largest moment at the column face.", "kN*m", "M_f"),
            Output("hinge_moment", "Probable largest moment at the plastic hinge.", "kN*m", "M_pr", intermediate=True),
            Output("hinge_shear", "Shear at the plastic hinge.", "kN", "V_h", intermediate=True),
            Output("peak_factor", "Factor for the peak strength.", "1", "C_pr", intermediate=True),
            Output("plate_share", "Share of the shear plate in the web forces.", "1", "η_p", intermediate=True),
        ),
        formulas=(
            "C_pr = (F_y + F_u)/(2·F_y) ≤ 1.2, M_pr = C_pr·R_y·F_y·Z_b",
            "S_h = l_p, V_h = 2·M_pr/(L_cl − 2·l_p) + V_g, M_f = M_pr + V_h·l_p",
            "l_s = min(1.5·b_f, 0.60·t_bf·√(E/(R_y·F_y)), d/2, l_p + (L_cl/2 − l_p)/10)",
            "0.9·l_s ≤ slot length ≤ 1.1·l_s",
            "l_s/3 ≤ l_p ≤ min(l_s/2, 150 mm)",
            "25 mm ≤ T − h ≤ 75 mm",
            "t_p ≥ max(2/3·t_w, 10 mm, C_pr·6/h²·Z_b·l_p/(L_cl/2 − l_p))",
            "η_p = t_p/(t_p + t_w), M_w = C_pr·η_p·(h/T)²·t_w·T²/4·R_y·F_y",
            "V_w = V_h·η_p, e_x = M_w/V_w",
        ),
        assumptions=(
            "Both ends of the beam have this joint.",
            "The steel of the shear plate has a yield stress of 345 MPa, as the standard asks.",
        ),
        limitations=(
            "The joint must also be inside the tested ranges of the standard for its type, for the beam, the column, the bolts and the span. They are not checked here.",
            "The strength of the weld group is not checked. Use the eccentricity with a weld group calculation.",
            "The weld to the column flange needs the nominal strength of the weld to the beam web.",
            "Bolts in the plate: diameter at least the web thickness, spacing at most 150 mm.",
            "Lateral bracing, the protected zone, the panel zone, the continuity plate welds and the column-beam moment ratio need their own checks.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 358-22, Prequalified Connections for Special and Intermediate Steel Moment Frames for Seismic Applications, August 18, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section 14.7, equations 14.7-1 to 14.7-10; sections 14.3 and 2.4",
                note="Slots, shear plate, weld forces and the probable moments. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7729",
            "mechanical/G-7725",
            "mechanical/G-7724",
            "mechanical/G-7723",
        ),
        formula=_formula,
    )
)
