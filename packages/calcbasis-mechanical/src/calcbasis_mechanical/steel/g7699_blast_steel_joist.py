"""mechanical/G-7699 — open-web steel joist under a blast pulse, after UFC 3-340-02, Section 5-33."""

from __future__ import annotations

from math import atan, degrees, pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._blast import KSI, average_factor, axial_stress, blast_manual, respond

CALC_ID = "mechanical/G-7699"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GRAVITY = 9.80665


def _formula(v, ctx):
    span = v["span"]
    raise_ = v["dynamic_factor"] * average_factor(v["yield_strength"], v["average_strength_factor"])
    strength = raise_ * v["yield_strength"]
    mass = v["joist_mass"] + v["carried_mass"] * v["spacing"]  # kg/m
    spare = v["safe_load"] - mass * GRAVITY / 1000.0
    if spare <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the weight of joist and deck uses up the whole safe load. No result is returned.",
            hint="Enter the total safe load from the joist table, with the dead load included.",
        )
    slender = {
        "the top chord": v["panel_length"] / v["top_radius"],
        "the bottom chord": v["panel_length"] / v["bottom_radius_x"],
        "the bottom chord sideways": v["bottom_brace_spacing"] / v["bottom_radius_y"],
    }
    limit = sqrt(2.0 * pi**2 * v["elastic_modulus"] / strength)
    for name, value in slender.items():
        if value > limit:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the slenderness of {name} is {value:.0f}, above the limit of {limit:.0f}. No result is returned.",
                hint="Brace the chord at closer points.",
            )
    flexure = v["joist_governed_by"] == "flexure"
    resistance = 1.7 * raise_ * spare  # kN/m
    load = v["peak_pressure"] * v["spacing"]
    stiffness = 384.0 / 5.0 * v["elastic_modulus"] * v["inertia"] / 1.0e6 / span**4  # N/m per metre
    period = 2.0 * pi * sqrt((0.72 if flexure else 0.78) * mass / stiffness) * 1000.0
    peak = respond(CALC_ID, load / resistance, v["duration"] / period)
    move = peak["ductility"] * resistance / stiffness * 1.0e6  # mm
    turn = degrees(atan(move / (span * 500.0)))
    turn_limit, stretch_limit = (2.0, 4.0) if flexure else (1.0, 1.0)
    if v["chords"] == "cold_formed":
        stretch_limit = 1.0
    reached = min(1.0, peak["ductility"])
    arm = v["chord_distance"] / 1000.0
    force = reached * resistance * span**2 / 8.0 / arm  # kN
    back = peak["rebound"] * resistance * span**2 / 8.0 / arm
    modulus = v["elastic_modulus"]
    top = 1.7 * v["top_area"] * axial_stress(strength, modulus, slender["the top chord"]) / 1000.0
    worst = max(slender["the bottom chord"], slender["the bottom chord sideways"])
    bottom = 1.7 * v["bottom_area"] * axial_stress(strength, modulus, worst) / 1000.0
    euler = pi**2 * modulus * v["top_area"] / slender["the top chord"] ** 2 / 1000.0
    out = {
        "deformation_use": max(turn / turn_limit, peak["ductility"] / stretch_limit),
        "rebound_use": back / bottom,
        "ductility": peak["ductility"],
        "rotation": turn,
        "peak_deflection": move,
        "resistance": resistance,
        "load": load,
        "period": period,
        "end_reaction": reached * resistance * span / 2.0,
        "chord_force": force,
        "rebound_chord_force": back,
        "top_chord_strength": top,
        "bottom_chord_strength": bottom,
        "dynamic_strength": strength,
    }
    use = force / top
    if v["top_plastic_modulus"] is not None:
        if force >= euler:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the force in the top chord is above its elastic buckling load. No result is returned.",
                hint="Choose a stronger joist.",
            )
        between = reached * resistance * (v["panel_length"] / 1000.0) ** 2 / 12.0  # kN m
        plastic = strength * v["top_plastic_modulus"] / 1.0e6
        plastic *= min(1.0, 1.07 - slender["the top chord"] * sqrt(strength / KSI) / 3160.0)
        use += 0.85 * between / ((1.0 - force / euler) * plastic)
        out |= {"panel_moment": between, "panel_moment_strength": plastic}
    out["top_chord_use"] = use
    if out["deformation_use"] > 1.0:
        ctx.warn(
            "too_much_movement",
            "The rotation or the ductility is above the limit for this kind of joist. Choose a stronger one.",
        )
    if use > 1.0:
        ctx.warn(
            "top_chord_overloaded",
            "The top chord is overloaded in compression. Choose a heavier joist or shorter panels.",
        )
    if back > bottom:
        ctx.warn(
            "rebound_buckling",
            "In the rebound, the bottom chord can buckle. Brace it at closer points or strengthen it.",
        )
    if v["top_plastic_modulus"] is None:
        ctx.warn(
            "panel_bending_left_out",
            "The bending of the top chord between its panel points is left out, because its plastic modulus is missing.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Open-web steel joist under blast: movement, chords and rebound",
        version="1.0.0",
        summary="Peak movement, ductility and end rotation of an open-web steel joist under a triangular blast pulse, from its table load, with the check of the top chord and of the bottom chord in the rebound.",
        keywords=(
            "open-web steel joist blast design",
            "bar joist explosion pressure",
            "steel joist rebound bottom chord bracing",
            "UFC 3-340-02 open web joist",
            "抗爆 空腹钢托梁",
            "钢托梁 爆炸荷载 回弹 下弦",
            "轻型钢桁架 檩条 抗爆 计算",
        ),
        inputs=(
            Param(
                "joist_governed_by",
                "What limits the load in the joist table: bending, or the greatest end reaction.",
                kind="choice",
                choices=("flexure", "end_reaction"),
            ),
            Param(
                "chords",
                "Chords of hot-rolled or of cold-formed steel. The latter must stay elastic.",
                kind="choice",
                choices=("hot_rolled", "cold_formed"),
                default="hot_rolled",
                default_reason="Usual for long joists.",
            ),
            Param("peak_pressure", "Peak pressure of the blast on the surface.", unit="kPa", symbol="p", **_POS),
            Param("duration", "Duration of the pressure, which falls linearly to zero.", unit="ms", symbol="T", **_POS),
            Param("span", "Clear span.", unit="m", symbol="L", **_POS),
            Param("spacing", "Spacing of the joists.", unit="m", symbol="b", **_POS),
            Param(
                "safe_load",
                "Total safe load of the joist from its table, dead load included.",
                unit="kN/m",
                symbol="w_s",
                **_POS,
            ),
            Param("joist_mass", "Mass of the joist per metre.", unit="kg/m", symbol="m_b", **_POS),
            Param(
                "carried_mass",
                "Mass of the deck.",
                unit="kg/m^2",
                symbol="m_c",
                default=0.0,
                default_reason="Joist alone.",
                hard_min=0.0,
            ),
            Param("yield_strength", "Minimum yield strength of the chords.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "dynamic_factor",
                "Dynamic increase factor of the yield strength. The example takes 1.19 for chords of 50 ksi steel.",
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
            Param("inertia", "Moment of inertia of the joist.", unit="mm^4", symbol="I", **_POS),
            Param("chord_distance", "Distance between the centroids of the chords.", unit="mm", symbol="d", **_POS),
            Param("panel_length", "Distance between panel points of the chords.", unit="mm", symbol="l", **_POS),
            Param("top_area", "Area of the top chord.", unit="mm^2", symbol="A_t", **_POS),
            Param(
                "top_radius",
                "Radius of gyration of the top chord, bending in the plane of the joist.",
                unit="mm",
                symbol="r_t",
                **_POS,
            ),
            Param(
                "top_plastic_modulus",
                "Plastic section modulus of the top chord. Entered: the bending between the panel points counts.",
                unit="mm^3",
                symbol="Z_t",
                required=False,
                **_POS,
            ),
            Param("bottom_area", "Area of the bottom chord.", unit="mm^2", symbol="A_b", **_POS),
            Param(
                "bottom_radius_x",
                "Radius of gyration of the bottom chord, bending in the plane of the joist.",
                unit="mm",
                symbol="r_x",
                **_POS,
            ),
            Param(
                "bottom_radius_y", "Radius of gyration of the bottom chord, sideways.", unit="mm", symbol="r_y", **_POS
            ),
            Param(
                "bottom_brace_spacing",
                "Distance between sideways braces of the bottom chord.",
                unit="mm",
                symbol="l_b",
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
            Output("top_chord_use", "Check of the top chord. At most 1.", "1", "η_t"),
            Output(
                "rebound_use",
                "Force in the bottom chord in the rebound over its buckling strength. At most 1.",
                "1",
                "η_b",
            ),
            Output("ductility", "Peak movement over the elastic limit.", "1", "μ"),
            Output("rotation", "Rotation at the supports.", "deg", "Θ"),
            Output("peak_deflection", "Peak movement at midspan.", "mm", "X_m"),
            Output("resistance", "Ultimate resistance.", "kN/m", "r_u"),
            Output("load", "Peak load.", "kN/m", "P"),
            Output("period", "Natural period.", "ms", "T_N"),
            Output("end_reaction", "End reaction at the peak.", "kN", "V"),
            Output("chord_force", "Greatest force in the chords.", "kN", "N"),
            Output("rebound_chord_force", "Compression in the bottom chord in the rebound.", "kN", "N_r"),
            Output("top_chord_strength", "Buckling strength of the top chord.", "kN", "N_t"),
            Output("bottom_chord_strength", "Buckling strength of the bottom chord.", "kN", "N_b"),
            Output("panel_moment", "Moment in the top chord between panel points.", "kN*m", "M_t", intermediate=True),
            Output("panel_moment_strength", "Moment strength of the top chord.", "kN*m", "M_m", intermediate=True),
            Output("dynamic_strength", "Dynamic design stress of the chords.", "MPa", "f_ds", intermediate=True),
        ),
        formulas=(
            "f_ds = c·a·f_y; m = m_b + m_c·b; P = p·b",
            "r_u = 1.7·a·c·(w_s − m·g)",
            "K_E = 384·E·I/(5·L⁴); T_N = 2·π·√(K_LM·m/K_E); K_LM = 0.72 or 0.78",
            "P/r_u and T/T_N give μ, t_m and t_E: exact response of an elastic-plastic system",
            "X_m = μ·r_u/K_E; tan Θ = 2·X_m/L; V = min(1; μ)·r_u·L/2",
            "N = min(1; μ)·r_u·L²/(8·d); N_r = r_r·L²/(8·d)",
            "C_c = √(2·π²·E/f_ds) ≥ λ; s = λ/C_c",
            "F_a = (1 − s²/2)·f_ds/(5/3 + 3·s/8 − s³/8); N_t = 1.7·A_t·F_a; N_b = 1.7·A_b·F_a",
            "λ_t = l/r_t; λ_b = max(l/r_x; l_b/r_y)",
            "M_t = min(1; μ)·r_u·l²/12; M_m = f_ds·Z_t·min(1; 1.07 − λ_t·√f_ds/3160), f_ds in ksi",
            "η_t = N/N_t + 0.85·M_t/((1 − N/N_e)·M_m); N_e = π²·E·A_t/λ_t²",
        ),
        assumptions=(
            "The joist is simply supported and carries an even load.",
            "The deck holds the top chord sideways.",
            "The joist follows the rules of its maker, so its web bars and joints carry the load that the table gives.",
        ),
        limitations=(
            "The pressure jumps to its peak and falls in a straight line. A long gas pressure after it needs a step-by-step analysis.",
            "Joists limited by bending may reach a ductility of 4 and 2 degrees, joists limited by the end reaction only 1 and 1 degree. Cold-formed chords stay elastic.",
            "The table load must hold for the same span. Its safety factor of 1.7 belongs to the older allowable stress tables.",
            "The example of the manual finds r_u = 1215 lb/ft and goes on with 1105. It also scales buckling stresses from a table for 50 ksi steel, which gives about 6 % more than the formula used here.",
            "Check the web bars near the supports for the reversed load as well.",
            "This is the 2008 edition of the manual. A later change exists, so check the edition that your project uses.",
        ),
        sources=(
            blast_manual(
                "Sections 5-33 and 5-35 to 5-39, pages 1479 to 1480 and 1507 to 1510, Table 5-8, page 1496; examples 5A-5 (A) and (B), pages 1572 to 1586"
            ),
        ),
        related=(
            "mechanical/G-7690",
            "mechanical/G-7694",
        ),
        formula=_formula,
    )
)
