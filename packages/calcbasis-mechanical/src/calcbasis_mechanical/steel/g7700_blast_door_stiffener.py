"""mechanical/G-7700 — stiffener of a built-up blast door that acts with its plate, after UFC 3-340-02, Appendix 5A."""

from __future__ import annotations

from math import atan, degrees, pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._blast import average_factor, blast_manual, flange_limit, respond

CALC_ID = "mechanical/G-7700"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _section(parts):
    """Area, centroid, inertia and plastic modulus of rectangles (width, bottom, top) stacked on one axis."""
    area = sum(b * (top - low) for b, low, top in parts)
    centre = sum(b * (top**2 - low**2) / 2.0 for b, low, top in parts) / area
    inertia = sum(b * ((top - centre) ** 3 - (low - centre) ** 3) / 3.0 for b, low, top in parts)
    below, axis = 0.0, 0.0
    for b, low, top in parts:
        piece = b * (top - low)
        if below + piece >= area / 2.0:
            axis = low + (area / 2.0 - below) / b
            break
        below += piece
    plastic = 0.0
    for b, low, top in parts:
        cut = min(max(axis, low), top)
        plastic += b * ((axis - low) ** 2 - (axis - cut) ** 2 + (top - axis) ** 2 - (cut - axis) ** 2) / 2.0
    return centre, inertia, axis, plastic


def _formula(v, ctx):
    plate, width, height, web = v["plate_thickness"], v["plate_width"], v["web_height"], v["web_thickness"]
    across, thick = v["flange_width"], v["flange_thickness"]
    if (across is None) != (thick is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: an outer flange needs both its width and its thickness. No result is returned.",
            hint="Enter both, or neither for a flat bar.",
        )
    if width > v["spacing"] * 1000.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plate that acts with the stiffener is wider than the spacing. No result is returned.",
            hint="Enter at most the spacing of the stiffeners.",
        )
    parts = [(width, 0.0, plate), (web, plate, plate + height)]
    steel = height * web
    if across is not None:
        parts.append((across, plate + height, plate + height + thick))
        steel += across * thick
    centre, inertia, axis, plastic = _section(parts)
    total = parts[-1][2]
    elastic = inertia / max(centre, total - centre)
    strength = (
        v["dynamic_factor"] * average_factor(v["yield_strength"], v["average_strength_factor"]) * v["yield_strength"]
    )
    span = v["span"]
    load = v["peak_pressure"] * v["spacing"]
    mass = v["density"] * (steel / 1.0e6 + plate / 1000.0 * v["spacing"]) + v["attached_mass"] * v["spacing"]
    stiffness = 384.0 / 5.0 * v["elastic_modulus"] * inertia / 1.0e6 / span**4  # N/m per metre
    period = 2.0 * pi * sqrt(0.72 * mass / stiffness) * 1000.0

    def run(modulus):
        moment = strength * modulus / 1.0e6
        resistance = 8.0 * moment / span**2
        return moment, resistance, respond(CALC_ID, load / resistance, v["duration"] / period)

    moment, resistance, peak = run((elastic + plastic) / 2.0)
    if peak["ductility"] > 3.0:
        full = run(plastic)
        if full[2]["ductility"] > 3.0:
            moment, resistance, peak = full
    move = peak["ductility"] * resistance / stiffness * 1.0e6  # mm
    turn = degrees(atan(move / (span * 500.0)))
    turn_limit, stretch_limit = (2.0, 10.0) if v["protection"] == "personnel" else (12.0, 20.0)
    reached = min(1.0, peak["ductility"])
    shear, most = reached * resistance * span / 2.0, 0.55 * strength * height * web / 1000.0
    out = {
        "deformation_use": max(turn / turn_limit, peak["ductility"] / stretch_limit),
        "shear_use": shear / most,
        "ductility": peak["ductility"],
        "rotation": turn,
        "peak_deflection": move,
        "moment": moment,
        "resistance": resistance,
        "load": load,
        "period": period,
        "shear": shear,
        "shear_resistance": most,
        "weld_shear_flow": shear * width * plate * (centre - plate / 2.0) / inertia * 1000.0,
        "rebound_resistance": max(0.5 * reached, peak["rebound"]) * resistance,
        "inertia": inertia,
        "elastic_section_modulus": elastic,
        "plastic_modulus": plastic,
        "centroid": centre,
        "plastic_axis": axis,
        "dynamic_strength": strength,
    }
    most_ratio = flange_limit(CALC_ID, v["yield_strength"])
    if (width - web) / 2.0 > most_ratio * plate * (1.0 + 1.0e-9):
        ctx.warn(
            "plate_too_wide",
            f"The plate that acts with the stiffener is wide. The manual allows {most_ratio:.3g} times its thickness on each side.",
        )
    if out["deformation_use"] > 1.0:
        ctx.warn(
            "too_much_movement",
            "The rotation or the ductility is above the limit of this protection level. Use a deeper stiffener.",
        )
    if shear > most:
        ctx.warn("shear_governs", "The support shear is above the shear strength of the web.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stiffener of a built-up steel blast door, acting with the door plate",
        version="1.0.2",
        summary="Section values, peak movement, end rotation, support shear and weld shear flow of a flat bar, angle or tee that is welded to the plate of a blast door, under a triangular blast pulse.",
        keywords=(
            "built-up blast door stiffener",
            "blast door frame member composite plate angle",
            "stiffened steel plate door explosion",
            "weld shear flow stiffener blast",
            "抗爆门 加劲肋",
            "组合式 防爆门 骨架 角钢 钢板",
            "加劲钢板门 爆炸荷载",
        ),
        inputs=(
            Param(
                "protection",
                "personnel: people are protected, 2 degrees and ductility 10. collapse: collapse is prevented, 12 degrees and ductility 20.",
                kind="choice",
                choices=("personnel", "collapse"),
            ),
            Param("peak_pressure", "Peak pressure of the blast on the surface.", unit="kPa", symbol="p", **_POS),
            Param("duration", "Duration of the pressure, which falls linearly to zero.", unit="ms", symbol="T", **_POS),
            Param("span", "Span of the stiffener.", unit="m", symbol="L", **_POS),
            Param(
                "spacing",
                "Width of the door that loads the stiffener. For an edge member, half the plate span.",
                unit="m",
                symbol="b",
                **_POS,
            ),
            Param("plate_thickness", "Thickness of the door plate.", unit="mm", symbol="t_p", **_POS),
            Param("plate_width", "Width of the plate that acts with the stiffener.", unit="mm", symbol="b_p", **_POS),
            Param(
                "web_height",
                "Height of the bar or leg that stands on the plate, without the outer flange.",
                unit="mm",
                symbol="h",
                **_POS,
            ),
            Param("web_thickness", "Thickness of this bar or leg.", unit="mm", symbol="t_w", **_POS),
            Param(
                "flange_width",
                "Width of the outer flange or leg of an angle or tee.",
                unit="mm",
                symbol="b_f",
                required=False,
                **_POS,
            ),
            Param(
                "flange_thickness", "Thickness of the outer flange.", unit="mm", symbol="t_f", required=False, **_POS
            ),
            Param("yield_strength", "Minimum yield strength.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "dynamic_factor",
                "Dynamic increase factor of the yield strength. The manual gives A36 steel in bending 1.29 at low and 1.36 at high pressure, and A588 1.19 and 1.24.",
                unit="1",
                symbol="c",
                hard_max=2.0,
                **_POS,
            ),
            Param(
                "average_strength_factor",
                "Average over minimum yield strength. Left out: 1.1 up to 345 MPa (50 ksi), else 1.0.",
                unit="1",
                symbol="a",
                required=False,
                hard_max=1.5,
                **_POS,
            ),
            Param(
                "attached_mass",
                "Mass of other parts fixed to the door, per area.",
                unit="kg/m^2",
                symbol="m_c",
                default=0.0,
                default_reason="Plate and stiffener alone.",
                hard_min=0.0,
            ),
            Param(
                "density",
                "Density of steel.",
                unit="kg/m^3",
                symbol="ρ",
                default=7850.0,
                default_reason="Structural steel, 490 lb/ft³.",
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
            Output("deformation_use", "Greater of rotation and ductility over their limits. At most 1.", "1", "η_D"),
            Output("shear_use", "Support shear over the shear strength. At most 1.", "1", "η_V"),
            Output("ductility", "Peak movement over the elastic limit.", "1", "μ"),
            Output("rotation", "Rotation at the supports.", "deg", "Θ"),
            Output("peak_deflection", "Peak movement at midspan.", "mm", "X_m"),
            Output("moment", "Design plastic moment.", "kN*m", "M_p"),
            Output("resistance", "Ultimate resistance.", "kN/m", "r_u"),
            Output("load", "Peak load.", "kN/m", "P"),
            Output("period", "Natural period.", "ms", "T_N"),
            Output("shear", "Support shear at the peak.", "kN", "V"),
            Output("shear_resistance", "Shear strength of the web.", "kN", "V_p"),
            Output("weld_shear_flow", "Shear per length in the welds between stiffener and plate.", "kN/m", "q_w"),
            Output("rebound_resistance", "Load in the rebound, at least half of the peak response.", "kN/m", "r_r"),
            Output("inertia", "Moment of inertia of stiffener and plate.", "mm^4", "I"),
            Output("elastic_section_modulus", "Smaller elastic section modulus.", "mm^3", "S"),
            Output("plastic_modulus", "Plastic section modulus.", "mm^3", "Z"),
            Output(
                "centroid", "Distance of the centroid from the outer face of the plate.", "mm", "y", intermediate=True
            ),
            Output(
                "plastic_axis",
                "Distance of the plastic axis from the outer face of the plate.",
                "mm",
                "y_p",
                intermediate=True,
            ),
            Output("dynamic_strength", "Dynamic design stress.", "MPa", "f_ds", intermediate=True),
        ),
        formulas=(
            "A_i, y_i, I_i: area, centroid and inertia of plate, web and flange",
            "y = ΣA_i·y_i/ΣA_i; I = Σ(I_i + A_i·(y_i − y)²); S = I/max(y; h_t − y)",
            "Z = ∫|z − y_p| dA, with equal areas on both sides of y_p",
            "f_ds = c·a·f_y; μ ≤ 3: M_p = f_ds·(S + Z)/2; else M_p = f_ds·Z",
            "r_u = 8·M_p/L²; P = p·b",
            "m = ρ·(h·t_w + b_f·t_f + t_p·b) + m_c·b",
            "K_E = 384·E·I/(5·L⁴); T_N = 2·π·√(0.72·m/K_E)",
            "P/r_u and T/T_N give μ, t_m and t_E: exact response of an elastic-plastic system",
            "X_m = μ·r_u/K_E; tan Θ = 2·X_m/L; V = min(1; μ)·r_u·L/2",
            "V_p = 0.55·f_ds·h·t_w; q_w = V·b_p·t_p·(y − t_p/2)/I",
        ),
        assumptions=(
            "The stiffener is simply supported and welded to the plate along its length.",
            "Fillets and rounded corners are left out.",
        ),
        limitations=(
            "The pressure jumps to its peak and falls in a straight line. A long gas pressure after it needs a step-by-step analysis.",
            "An angle has no axis of symmetry, so it also wants to move sideways. The plate prevents this only at the weld.",
            "The run with (S + Z)/2 comes first. The plastic moment is used only if the ductility is above 3 with both moments, so near 3 the lower moment stays.",
            "In the rebound, the free edge or the outer flange is in compression. Check it for buckling sideways.",
            "Check the plate between the stiffeners with G-7691.",
            "The example of the manual takes the static load for the support shear. Here the load at the peak movement is used, which is higher.",
            "This is the 2008 edition of the manual. A later change exists, so check the edition that your project uses.",
        ),
        sources=(
            blast_manual("Sections 5-22 to 5-24 and 5-36, pages 1461 to 1501; example 5A-7 (A), pages 1598 to 1604"),
        ),
        related=(
            "mechanical/G-7690",
            "mechanical/G-7691",
        ),
        formula=_formula,
    )
)
