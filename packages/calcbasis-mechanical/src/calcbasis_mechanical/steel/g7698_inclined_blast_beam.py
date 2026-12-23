"""mechanical/G-7698 — I-beam under a blast load that is inclined to its web, after UFC 3-340-02, Section 5-32."""

from __future__ import annotations

from math import atan, cos, degrees, hypot, pi, radians, sin, sqrt, tan

from calcbasis import CalcError, Calculation, Output, Param, register

from ._blast import average_factor, blast_manual, respond

CALC_ID = "mechanical/G-7698"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _first_moment(width: float, height: float, middle: float, c: float, s: float) -> float:
    """Integral of |c y - s x| over a rectangle centred at (0, middle)."""

    def g(x, y):
        return abs(c * y - s * x) ** 3 / 6.0

    x, low, high = width / 2.0, middle - height / 2.0, middle + height / 2.0
    return abs(g(x, high) - g(-x, high) - g(x, low) + g(-x, low)) / (c * s)


def _formula(v, ctx):
    depth, flange, thick, web = v["depth"], v["flange_width"], v["flange_thickness"], v["web_thickness"]
    if depth <= 2.0 * thick or web >= flange:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: these sizes do not form an I-section. No result is returned.",
            hint="Enter the full depth, the flange width and the two thicknesses.",
        )
    tilt = radians(v["load_angle"])
    strong, weak = v["strong_inertia"], v["weak_inertia"]
    axis = atan(strong / weak * tan(tilt))

    def work(angle):
        # Plastic work for bending about an axis at this angle, over the turn about the load axis
        c, s = cos(angle), sin(angle)
        total = 2.0 * _first_moment(flange, thick, (depth - thick) / 2.0, c, s)
        return (total + _first_moment(web, depth - 2.0 * thick, 0.0, c, s)) / cos(angle - tilt)

    # The load direction and the plastic axis belong together where this work is least
    low, high = 1.0e-4, pi / 2.0 - 1.0e-4
    for _ in range(100):
        first, second = low + (high - low) * 0.381966, low + (high - low) * 0.618034
        if work(first) < work(second):
            high = second
        else:
            low = first
    plastic_axis = (low + high) / 2.0
    plastic = work(plastic_axis)
    modulus_x, modulus_y = 2.0 * strong / depth, 2.0 * weak / flange
    elastic = modulus_x * modulus_y / (modulus_y * cos(tilt) + modulus_x * sin(tilt))
    strength = (
        v["dynamic_factor"] * average_factor(v["yield_strength"], v["average_strength_factor"]) * v["yield_strength"]
    )
    moment = strength * (elastic + plastic) / 2.0 / 1.0e6
    span = v["span"]
    resistance = 8.0 * moment / span**2
    softness = hypot(cos(tilt) / strong, sin(tilt) / weak)  # 1/mm^4
    stiffness = 384.0 / 5.0 * v["elastic_modulus"] / softness / 1.0e6 / span**4  # N/m per metre of beam
    mass = v["beam_mass"] + v["carried_mass"] * v["spacing"]
    period = 2.0 * pi * sqrt(0.72 * mass / stiffness) * 1000.0
    load = v["peak_pressure"] * v["spacing"]
    peak = respond(CALC_ID, load / resistance, v["duration"] / period)
    limit = resistance / stiffness * 1.0e6
    move = peak["ductility"] * limit
    turn = degrees(atan(move / (span * 500.0)))
    shear = resistance * min(1.0, peak["ductility"]) * span / 2.0
    resist = 0.55 * strength * (depth - 2.0 * thick) * web / 1000.0
    out = {
        "deformation_use": max(turn / v["rotation_limit"], peak["ductility"] / 10.0),
        "shear_use": shear / resist,
        "ductility": peak["ductility"],
        "rotation": turn,
        "peak_deflection": move,
        "neutral_axis_angle": degrees(axis),
        "plastic_axis_angle": degrees(plastic_axis),
        "elastic_modulus_inclined": elastic,
        "plastic_modulus_inclined": plastic,
        "moment": moment,
        "resistance": resistance,
        "load": load,
        "period": period,
        "shear": shear,
        "shear_resistance": resist,
        "rebound_resistance": peak["rebound"] * resistance,
        "elastic_limit": limit,
    }
    if out["deformation_use"] > 1.0:
        ctx.warn(
            "too_much_movement",
            "The rotation or the ductility is above the limit. Use a beam that is stiffer sideways, or turn it.",
        )
    if shear > resist:
        ctx.warn("shear_governs", "The support shear is above the shear strength of the web.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="I-beam under an inclined blast load: biaxial bending, ductility and rotation",
        version="1.0.0",
        summary="Inclined neutral axis, section moduli, peak movement, ductility and end rotation of a simply supported I-beam under a triangular blast pulse that acts at an angle to its web.",
        keywords=(
            "inclined blast load steel purlin",
            "unsymmetrical bending blast beam",
            "inclined neutral axis plastic modulus I-section",
            "purlin on sloped roof explosion",
            "斜向 爆炸荷载 钢檩条 双向弯曲",
            "工字钢 斜弯曲 塑性模量 中性轴",
            "坡屋面 檩条 抗爆",
        ),
        inputs=(
            Param(
                "load_angle",
                "Angle between the load and the plane of the web.",
                unit="deg",
                symbol="φ",
                hard_min=0.5,
                hard_max=89.0,
            ),
            Param("peak_pressure", "Peak pressure of the blast on the surface.", unit="kPa", symbol="p", **_POS),
            Param("duration", "Duration of the pressure, which falls linearly to zero.", unit="ms", symbol="T", **_POS),
            Param("span", "Span of the beam between simple supports.", unit="m", symbol="L", **_POS),
            Param("spacing", "Width of the surface that loads the beam.", unit="m", symbol="b", **_POS),
            Param("beam_mass", "Mass of the beam per metre.", unit="kg/m", symbol="m_b", **_POS),
            Param(
                "carried_mass",
                "Mass of the cladding or deck that moves with the beam.",
                unit="kg/m^2",
                symbol="m_c",
                default=0.0,
                default_reason="Beam alone.",
                hard_min=0.0,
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
            Param("depth", "Depth of the section.", unit="mm", symbol="d", **_POS),
            Param("flange_width", "Flange width.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Flange thickness.", unit="mm", symbol="t_f", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("strong_inertia", "Moment of inertia about the strong axis.", unit="mm^4", symbol="I_x", **_POS),
            Param("weak_inertia", "Moment of inertia about the weak axis.", unit="mm^4", symbol="I_y", **_POS),
            Param(
                "rotation_limit",
                "Greatest rotation at the supports.",
                unit="deg",
                symbol="Θ_m",
                default=2.0,
                default_reason="Limit of the manual for this kind of bending. Its example takes 1 degree for more than one blast.",
                hard_max=2.0,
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
            Output("peak_deflection", "Peak movement at midspan, in its own direction.", "mm", "X_m"),
            Output("neutral_axis_angle", "Angle between the elastic neutral axis and the strong axis.", "deg", "α"),
            Output("plastic_axis_angle", "Angle between the plastic neutral axis and the strong axis.", "deg", "ψ"),
            Output("elastic_modulus_inclined", "Elastic section modulus for this load direction.", "mm^3", "S"),
            Output("plastic_modulus_inclined", "Plastic section modulus for this load direction.", "mm^3", "Z"),
            Output("moment", "Design plastic moment.", "kN*m", "M_p"),
            Output("resistance", "Ultimate resistance per metre.", "kN/m", "r_u"),
            Output("load", "Peak load per metre.", "kN/m", "P"),
            Output("period", "Natural period.", "ms", "T_N"),
            Output("shear", "Support shear.", "kN", "V"),
            Output("shear_resistance", "Shear strength of the web.", "kN", "V_p"),
            Output("rebound_resistance", "Resistance needed in the other direction for the rebound.", "kN/m", "r_r"),
            Output("elastic_limit", "Movement at the elastic limit.", "mm", "X_E", intermediate=True),
        ),
        formulas=(
            "tan α = (I_x/I_y)·tan φ; S_x = 2·I_x/d; S_y = 2·I_y/b_f",
            "S = S_x·S_y/(S_y·cos φ + S_x·sin φ)",
            "Z = min over ψ of ∫|y·cos ψ − x·sin ψ| dA/cos(ψ − φ), over flanges and web",
            "M_p = c·a·f_y·(S + Z)/2; r_u = 8·M_p/L²; P = p·b",
            "K_E = 384·E/(5·L⁴)/√((cos φ/I_x)² + (sin φ/I_y)²)",
            "T_N = 2·π·√(0.72·(m_b + m_c·b)/K_E); X_E = r_u/K_E",
            "P/r_u and T/T_N give μ, t_m and t_E: exact response of an elastic-plastic system",
            "X_m = μ·X_E; tan Θ = 2·X_m/L",
            "V = r_u·min(1, μ)·L/2; V_p = 0.55·f_ds·(d − 2·t_f)·t_w; f_ds = c·a·f_y",
        ),
        assumptions=(
            "The load goes through the shear centre, so the beam does not twist, or the deck stops the twist.",
            "The beam acts as an elastic-plastic system of one degree of freedom without damping.",
        ),
        limitations=(
            "The pressure jumps to its peak and falls in a straight line. A long gas pressure after it needs a step-by-step analysis.",
            "The example of the manual finds Z = 56.5 in³ with the upper half of the section in compression, though its neutral axis is steep. That is on the unsafe side. Here the plastic axis follows from the load direction, which gives less.",
            "Rounded corners of the section are left out.",
            "If the beam can twist, the manual limits the ductility to 1.",
            "Permanent loads are not taken off. Bracing and local buckling need G-7693.",
            "This is the 2008 edition of the manual. A later change exists, so check the edition that your project uses.",
        ),
        sources=(blast_manual("Section 5-32, pages 1477 to 1479; example 5A-8, pages 1610 to 1617"),),
        related=(
            "mechanical/G-7690",
            "mechanical/G-7693",
        ),
        formula=_formula,
    )
)
