"""mechanical/G-7690 — steel beam under a blast pulse, after UFC 3-340-02, Chapter 5."""

from __future__ import annotations

from math import atan, degrees, pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._blast import average_factor, blast_manual, respond

CALC_ID = "mechanical/G-7690"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# Resistance r L^2/M_p, stiffness K L^4/(E I), greater support shear over r L, elastic and plastic load-mass factors
_CASES = {
    "simple": (8.0, 384.0 / 5.0, 0.5, 0.78, 0.66),
    "fixed_simple": (12.0, 160.0, 0.625, 0.78, 0.66),
    "fixed_fixed": (16.0, 307.0, 0.5, 0.77, 0.66),
}


def _formula(v, ctx):
    resist, stiff, share, elastic, plastic = _CASES[v["supports"]]
    if v["plastic_modulus"] < v["elastic_section_modulus"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plastic section modulus is below the elastic one. No result is returned.",
            hint="Take both section moduli about the bending axis from the same table.",
        )
    span = v["span"]
    strength = (
        v["dynamic_factor"] * average_factor(v["yield_strength"], v["average_strength_factor"]) * v["yield_strength"]
    )
    load = v["peak_pressure"] * v["spacing"]  # kN/m
    mass = v["beam_mass"] + v["carried_mass"] * v["spacing"]  # kg/m
    stiffness = stiff * v["elastic_modulus"] * v["inertia"] / 1.0e6 / span**4  # N/m per metre of beam
    period = 2.0 * pi * sqrt((elastic + plastic) / 2.0 * mass / stiffness) * 1000.0  # ms

    def run(modulus):
        moment = strength * modulus / 1.0e6
        resistance = resist * moment / span**2
        return moment, resistance, respond(CALC_ID, load / resistance, v["duration"] / period)

    moment, resistance, peak = run((v["elastic_section_modulus"] + v["plastic_modulus"]) / 2.0)
    if peak["ductility"] > 3.0:
        full = run(v["plastic_modulus"])
        if full[2]["ductility"] > 3.0:
            moment, resistance, peak = full
    limit = resistance * 1000.0 / stiffness * 1000.0  # mm
    move = peak["ductility"] * limit
    turn = degrees(atan(move / (span * 500.0)))
    turn_limit, stretch_limit = (2.0, 10.0) if v["protection"] == "personnel" else (12.0, 20.0)
    reached = min(1.0, peak["ductility"])
    web = 0.55 * strength * (v["depth"] - 2.0 * v["flange_thickness"]) * v["web_thickness"] / 1000.0
    if web <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the two flanges are thicker than the depth. No result is returned.",
            hint="Enter the full depth and the thickness of one flange.",
        )
    shear = share * resistance * reached * span
    yield_time = peak["yield_time"] or peak["peak_time"]
    out = {
        "deformation_use": max(turn / turn_limit, peak["ductility"] / stretch_limit),
        "shear_use": shear / web,
        "ductility": peak["ductility"],
        "rotation": turn,
        "peak_deflection": move,
        "moment": moment,
        "resistance": resistance,
        "load": load,
        "period": period,
        "peak_time": peak["peak_time"] * period,
        "strain_rate": strength * reached / v["elastic_modulus"] / (yield_time * period / 1000.0),
        "shear": shear,
        "shear_resistance": web,
        "rebound_resistance": peak["rebound"] * resistance,
        "dynamic_strength": strength,
        "elastic_limit": limit,
    }
    if out["deformation_use"] > 1.0:
        ctx.warn(
            "too_much_movement",
            "The rotation or the ductility is above the limit of this protection level. Use a stronger beam.",
        )
    if shear > web:
        ctx.warn(
            "shear_governs",
            "The support shear is above the shear strength of the web, so the beam cannot reach this bending resistance.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel beam under blast load: ductility, rotation and support shear",
        version="1.0.0",
        summary="Peak movement, ductility, end rotation, support shear and rebound of a purlin, girt or floor beam under a triangular blast pulse, with an elastic-plastic model of one degree of freedom.",
        keywords=(
            "blast resistant steel beam design",
            "steel purlin girt explosion pressure ductility",
            "elastic-plastic SDOF blast response",
            "UFC 3-340-02 steel beam support rotation",
            "抗爆 钢梁 延性比 支座转角",
            "爆炸荷载 钢檩条 设计",
            "爆炸 冲击波 钢梁 单自由度 弹塑性",
        ),
        inputs=(
            Param(
                "supports",
                "Supports of the beam: simple, fixed at one end, or fixed at both ends.",
                kind="choice",
                choices=("simple", "fixed_simple", "fixed_fixed"),
            ),
            Param(
                "protection",
                "personnel: people are protected, 2 degrees and ductility 10. collapse: collapse is prevented, 12 degrees and ductility 20.",
                kind="choice",
                choices=("personnel", "collapse"),
            ),
            Param("peak_pressure", "Peak pressure of the blast on the surface.", unit="kPa", symbol="p", **_POS),
            Param("duration", "Duration of the pressure, which falls linearly to zero.", unit="ms", symbol="T", **_POS),
            Param("span", "Span of the beam.", unit="m", symbol="L", **_POS),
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
            Param("elastic_section_modulus", "Elastic section modulus.", unit="mm^3", symbol="S", **_POS),
            Param("plastic_modulus", "Plastic section modulus.", unit="mm^3", symbol="Z", **_POS),
            Param("inertia", "Moment of inertia.", unit="mm^4", symbol="I", **_POS),
            Param("depth", "Depth of the section.", unit="mm", symbol="d", **_POS),
            Param("flange_thickness", "Flange thickness.", unit="mm", symbol="t_f", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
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
            Output("resistance", "Ultimate resistance per metre.", "kN/m", "r_u"),
            Output("load", "Peak load per metre.", "kN/m", "P"),
            Output("period", "Natural period.", "ms", "T_N"),
            Output("peak_time", "Time of the peak movement.", "ms", "t_m"),
            Output(
                "strain_rate",
                "Average strain rate up to yield, per second. Compare it with the one behind the dynamic increase factor.",
                "1/s",
                "ε_r",
            ),
            Output("shear", "Greater support shear.", "kN", "V"),
            Output("shear_resistance", "Shear strength of the web.", "kN", "V_p"),
            Output("rebound_resistance", "Resistance needed in the other direction for the rebound.", "kN/m", "r_r"),
            Output("dynamic_strength", "Dynamic design stress.", "MPa", "f_ds", intermediate=True),
            Output("elastic_limit", "Movement at the elastic limit.", "mm", "X_E", intermediate=True),
        ),
        formulas=(
            "f_ds = c·a·f_y; P = p·b",
            "μ ≤ 3: M_p = f_ds·(S + Z)/2; μ > 3: M_p = f_ds·Z",
            "r_u = k_r·M_p/L²; k_r = 8 simple, 12 fixed-simple, 16 fixed-fixed",
            "K_E = k_K·E·I/L⁴; k_K = 384/5, 160, 307",
            "T_N = 2·π·√(K_LM·(m_b + m_c·b)/K_E); K_LM = 0.72, 0.72, 0.715",
            "P/r_u and T/T_N give μ, t_m and t_E: exact response of an elastic-plastic system",
            "X_E = r_u/K_E; X_m = μ·X_E; tan Θ = 2·X_m/L",
            "V = k_V·r_u·min(1, μ)·L; k_V = 0.5, 0.625, 0.5",
            "V_p = 0.55·f_ds·(d − 2·t_f)·t_w",
            "ε_r = f_ds·min(1, μ)/(E·t_E)",
        ),
        assumptions=(
            "The beam acts as an elastic-plastic system of one degree of freedom without damping.",
            "The compression flange is braced and the section is stocky enough to turn plastically. Check this with G-7693.",
        ),
        limitations=(
            "The pressure jumps to its peak and falls in a straight line. A long gas pressure after it needs a step-by-step analysis.",
            "Permanent loads are not taken off the resistance.",
            "If the ductility is above 3 with the lower moment but not with the full one, the lower moment is kept.",
            "The rebound loads the other flange, which then needs bracing too.",
            "Connections, web crippling and fragments are not covered.",
            "This is the 2008 edition of the manual. A later change exists, so check the edition that your project uses.",
        ),
        sources=(
            blast_manual(
                "Sections 5-12 to 5-23 and Table 5-8, pages 1444 to 1496; Tables 3-1, 3-8, 3-9 and 3-12, pages 572 to 594"
            ),
        ),
        related=(
            "mechanical/G-7693",
            "mechanical/G-7691",
            "mechanical/L-9006",
        ),
        formula=_formula,
    )
)
