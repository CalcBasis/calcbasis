"""mechanical/V-2208 — forged reducing closure head: bending check of the longitudinal section (GB/T 150.3 7.10)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2208"
STRESS_SHARE = 0.8  # formula (7-49)
TOL = 1e-9

GB1503_710 = Source(
    title="GB/T 150.3-2024, Pressure vessels, Part 3: Design, clause 7.10 (forged reducing closure heads): "
    "formulas (7-46) to (7-49)",
    publisher="SAC (Standardization Administration of China)",
    license_status="method_cited",
    note="Read from the standard: the bending moment on the longitudinal section through the axis from the pull "
    "of the shell, the bolt load at the small end, the gasket load and the pressure on the cavity (7-46); the "
    "section modulus at the fibre farther from the centroid (7-47, 7-48); and the limit of 0.8 times the "
    "allowable stress (7-49). Each term of (7-46) was checked here against the equilibrium of half the head. "
    "Our reading: the stress is taken from the magnitude of the moment, whose sign only says which face is in "
    "tension; the cavity area is that of the whole cavity in the section, both sides of the axis, which is "
    "what the equilibrium of the half head needs. The properties of the section (centroid, second moment, cavity area) are inputs; the standard "
    "builds them from simple parts whose properties are elementary geometry. The reducer of clause 7.8 is not "
    "a separate method: the standard sends it to the cone rules (V-2207, V-2211). The straight flange is a "
    "cylinder to clause 5 and is not checked here. No published worked example was found; the verification "
    "cases are separate arithmetic.",
)


def section_moment(p, d_i, t_e, d_b, d_g, gasket_width, gasket_factor, cavity_area, offset):
    """Formula (7-46): moment on the longitudinal section, N·mm, with the three forces it uses."""
    f_d = math.pi / 4.0 * d_i**2 * p
    f = math.pi / 4.0 * d_g**2 * p
    f_p = 2.0 * math.pi * d_g * gasket_width * gasket_factor * p
    moment = ((t_e + d_i / 3.0) * f_d - (d_b - 2.0 * d_g / 3.0) * f - (d_b - d_g) * f_p) / (
        2.0 * math.pi
    ) - p * cavity_area * offset
    return moment, f_d, f, f_p


def _formula(v, ctx):
    d_i, d_b, d_g, height = v["inside_diameter"], v["bolt_circle_diameter"], v["gasket_diameter"], v["head_height"]
    l_c, l_n = v["section_centroid"], v["cavity_centroid"]
    if d_g >= d_b:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the gasket reaction diameter ({d_g:g} mm) is not inside "
            f"the bolt circle ({d_b:g} mm).",
            hint="The gasket sits inside the bolts at the small end.",
        )
    if l_c >= height or l_n >= height:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: a centroid distance ({max(l_c, l_n):g} mm) is not "
            f"inside the head height ({height:g} mm).",
            hint="Both centroids are measured from the Y-Y axis at the top of the head and lie within its height.",
        )
    offset = l_c - l_n
    moment, f_d, f, f_p = section_moment(
        v["design_pressure"],
        d_i,
        v["shell_thickness"],
        d_b,
        d_g,
        v["gasket_width"],
        v["gasket_factor"],
        v["cavity_area"],
        offset,
    )
    inertia = 2.0 * v["side_inertia"]
    far = l_c if l_c >= height / 2.0 else height - l_c
    modulus = inertia / far
    stress = abs(moment) / modulus
    limit = STRESS_SHARE * v["allowable_stress"]
    if stress > limit * (1.0 + TOL):
        ctx.warn(
            "bending_stress_above_limit",
            f"The bending stress of the section ({stress:.4g} MPa) is above 0.8 times the allowable stress "
            f"({limit:.4g} MPa).",
        )
    return {
        "bending_stress": stress,
        "stress_ratio": stress / limit,
        "moment": moment,
        "section_modulus": modulus,
        "section_inertia": inertia,
        "axis_offset": offset,
        "shell_end_force": f_d,
        "hydrostatic_end_force": f,
        "gasket_load": f_p,
    }


def _positive(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Forged reducing closure head: bending check of the section (GB/T 150.3)",
        version="1.0.0",
        summary=(
            "Bending moment, section modulus and bending stress of the longitudinal section of a forged "
            "reducing closure head with a bolted small end, against 0.8 times the allowable stress, to GB/T "
            "150.3-2024 clause 7.10."
        ),
        keywords=(
            "forged reducing head",
            "reducing closure",
            "forged closure head",
            "necked-in head",
            "longitudinal section bending",
            "GB/T 150.3 7.10",
            "锻制紧缩口封头",
            "紧缩口封头",
            "紧缩口",
            "高压容器端部",
            "纵向截面弯曲应力",
        ),
        inputs=(
            _positive("design_pressure", "Calculation pressure.", "MPa", "p_c"),
            _positive("inside_diameter", "Inside diameter of the head at the shell.", "mm", "D_i"),
            _positive("shell_thickness", "Effective thickness of the head where it joins the shell.", "mm", "δ_e"),
            _positive("bolt_circle_diameter", "Bolt circle diameter at the small end.", "mm", "D_b"),
            _positive("gasket_diameter", "Diameter of the gasket reaction at the small end.", "mm", "D_G"),
            Param(
                "gasket_width",
                "Effective seating width of the gasket (chapter 9 of the standard).",
                unit="mm",
                symbol="b",
                hard_min=0.0,
            ),
            Param("gasket_factor", "Gasket factor m (chapter 9 of the standard).", unit="1", symbol="m", hard_min=0.0),
            _positive("head_height", "Height of the head without its straight flange.", "mm", "H"),
            _positive(
                "section_centroid",
                "Distance of the centroid of the metal section on one side of the axis from the Y-Y axis at the "
                "top of the head.",
                "mm",
                "L_c",
            ),
            _positive(
                "side_inertia",
                "Second moment of area of the metal section on one side of the axis about its centroidal axis "
                "(sum over the parts of their own value plus area times distance squared).",
                "mm**4",
                "I_s",
            ),
            _positive(
                "cavity_area",
                "Area of the whole cavity in the longitudinal section, both sides of the axis, over the head height.",
                "mm**2",
                "A_n",
            ),
            _positive(
                "cavity_centroid", "Distance of the centroid of that cavity area from the Y-Y axis.", "mm", "L_n"
            ),
            _positive("allowable_stress", "Allowable stress of the forging at design temperature.", "MPa", "[σ]^t"),
        ),
        outputs=(
            Output("bending_stress", "Bending stress of the longitudinal section.", "MPa", "σ_m"),
            Output("stress_ratio", "Bending stress over 0.8 times the allowable stress.", "1", "η"),
            Output("moment", "Moment on the longitudinal section; the sign shows its direction.", "N*mm", "M"),
            Output("section_modulus", "Section modulus at the fibre farther from the centroid.", "mm**3", "Z"),
            Output("section_inertia", "Second moment of area of the whole section.", "mm**4", "I", intermediate=True),
            Output(
                "axis_offset", "Distance between the centroids of metal and cavity.", "mm", "L_o", intermediate=True
            ),
            Output("shell_end_force", "Pressure force on the inside diameter.", "N", "F_D", intermediate=True),
            Output("hydrostatic_end_force", "Pressure force on the gasket circle.", "N", "F", intermediate=True),
            Output("gasket_load", "Gasket load needed in operation.", "N", "F_p", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "F_D = π/4·D_i²·p_c;   F = π/4·D_G²·p_c;   F_p = 2π·D_G·b·m·p_c;   L_o = L_c − L_n",
            "M = [(δ_e + D_i/3)·F_D − (D_b − 2·D_G/3)·F − (D_b − D_G)·F_p]/(2π) − p_c·A_n·L_o",
            "I = 2·I_s;   Z = I/L_c (L_c ≥ H/2) or I/(H − L_c) (L_c < H/2)",
            "σ_m = |M|/Z ≤ 0.8·[σ]^t",
        ),
        assumptions=(
            "The head is checked as half a ring bent about a diameter: the section is the cut through the axis.",
            "The section properties entered describe the metal on one side of the axis; both sides are alike.",
        ),
        limitations=(
            "The straight flange (a cylinder to clause 5, at least as thick as the shell) and the bolting and "
            "gasket of the small end are not checked here.",
            "Internal pressure only.",
        ),
        sources=(GB1503_710,),
        related=("mechanical/V-2207", "mechanical/V-2211", "mechanical/V-2308"),
        formula=_formula,
    )
)
