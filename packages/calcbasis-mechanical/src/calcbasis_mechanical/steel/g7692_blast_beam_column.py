"""mechanical/G-7692 — steel beam-column under blast, after UFC 3-340-02, Sections 5-37 to 5-39."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._blast import average_factor, blast_manual

CALC_ID = "mechanical/G-7692"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    static = v["yield_strength"]
    strength = v["dynamic_factor"] * average_factor(static, v["average_strength_factor"]) * static
    modulus, area = v["elastic_modulus"], v["area"]
    slender_x = v["length_x"] * 1000.0 / v["radius_x"]
    slender_y = v["length_y"] * 1000.0 / v["radius_y"]
    effective_x, effective_y = v["length_factor_x"] * slender_x, v["length_factor_y"] * slender_y
    limit = sqrt(2.0 * pi**2 * modulus / strength)
    worst = max(effective_x, effective_y, slender_x, slender_y if v["moment_y"] > 0.0 else 0.0)
    if worst > limit:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slenderness of {worst:.0f} is above the limit of {limit:.0f} for plastic design under blast. No result is returned.",
            hint="Brace the member at closer points or choose a stockier section.",
        )
    ratio = max(effective_x, effective_y) / limit
    allowable = (1.0 - ratio**2 / 2.0) * strength / (5.0 / 3.0 + 3.0 * ratio / 8.0 - ratio**3 / 8.0)
    axial, buckling, squash = v["axial_load"], 1.7 * area * allowable / 1000.0, area * strength / 1000.0
    plastic_x, plastic_y = strength * v["plastic_modulus_x"] / 1.0e6, strength * v["plastic_modulus_y"] / 1.0e6
    bend_x, bend_y = plastic_x, plastic_y
    if v["weak_axis"] == "unbraced":
        root = sqrt(strength / 6.894757293168361)  # the constant 3160 belongs to ksi
        bend_x *= min(1.0, 1.07 - slender_y * root / 3160.0)
        bend_y *= min(1.0, 1.07 - slender_x * root / 3160.0)
    euler_x = pi**2 * modulus * area / effective_x**2 / 1000.0
    euler_y = pi**2 * modulus * area / effective_y**2 / 1000.0
    if axial >= min(euler_x, euler_y):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial load is above the elastic buckling load. No result is returned.",
            hint="Choose a stockier section.",
        )
    moment_x, moment_y = v["moment_x"], v["moment_y"]
    member = (
        axial / buckling
        + v["moment_shape_x"] * moment_x / ((1.0 - axial / euler_x) * bend_x)
        + v["moment_shape_y"] * moment_y / ((1.0 - axial / euler_y) * bend_y)
    )
    if axial / squash >= 0.15:
        section = axial / squash + moment_x / (1.18 * plastic_x) + moment_y / (1.18 * plastic_y)
    else:
        section = moment_x / plastic_x + moment_y / plastic_y
    out = {
        "use": max(member, section),
        "stability_use": member,
        "section_use": section,
        "axial_strength": buckling,
        "squash_load": squash,
        "bending_strength_x": bend_x,
        "bending_strength_y": bend_y,
        "euler_x": euler_x,
        "euler_y": euler_y,
        "slenderness": max(effective_x, effective_y),
        "slenderness_limit": limit,
        "dynamic_strength": strength,
    }
    if out["use"] > 1.0:
        ctx.warn("overloaded", "The member is overloaded under the dynamic forces. Choose a stronger section.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel column under blast: axial load with bending about both axes",
        version="1.0.0",
        summary="Plastic interaction check of a steel column or frame girder for the dynamic axial force and moments of a blast analysis, with the dynamic yield strength.",
        keywords=(
            "blast resistant steel column",
            "beam-column dynamic yield strength interaction",
            "steel frame blast axial load and biaxial bending",
            "UFC 3-340-02 beam column",
            "抗爆 钢柱 压弯",
            "爆炸荷载 钢柱 动力强度 双向弯曲",
            "抗爆钢框架 柱 验算",
        ),
        inputs=(
            Param("axial_load", "Dynamic axial compression.", unit="kN", symbol="P", **_POS),
            Param("moment_x", "Greatest dynamic moment about the strong axis.", unit="kN*m", symbol="M_x", **_POS),
            Param(
                "moment_y",
                "Greatest dynamic moment about the weak axis.",
                unit="kN*m",
                symbol="M_y",
                default=0.0,
                default_reason="Bending in one plane.",
                hard_min=0.0,
            ),
            Param("length_x", "Unbraced length for buckling about the strong axis.", unit="m", symbol="l_x", **_POS),
            Param("length_y", "Unbraced length for buckling about the weak axis.", unit="m", symbol="l_y", **_POS),
            Param(
                "length_factor_x",
                "Effective length factor, strong axis. The manual takes 1.5 for columns and 0.75 for girders of unbraced frames.",
                unit="1",
                symbol="K_x",
                default=1.0,
                default_reason="Braced frame.",
                **_POS,
            ),
            Param(
                "length_factor_y",
                "Effective length factor, weak axis.",
                unit="1",
                symbol="K_y",
                default=1.0,
                default_reason="Braced frame.",
                **_POS,
            ),
            Param(
                "weak_axis",
                "braced: held sideways closely enough to reach the plastic moment. unbraced: the moment strength is lowered.",
                kind="choice",
                choices=("braced", "unbraced"),
            ),
            Param(
                "moment_shape_x",
                "Factor for the shape of the moment line, strong axis.",
                unit="1",
                symbol="C_mx",
                default=1.0,
                default_reason="Safe value. The examples of the manual take 0.85 for frames.",
                **_POS,
            ),
            Param(
                "moment_shape_y",
                "Factor for the shape of the moment line, weak axis.",
                unit="1",
                symbol="C_my",
                default=1.0,
                default_reason="Safe value. The examples of the manual take 0.85 for frames.",
                **_POS,
            ),
            Param("yield_strength", "Minimum yield strength.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "dynamic_factor",
                "Dynamic increase factor of the yield strength. The examples take the value for bending, 1.29 for A36 steel. For axial load alone, the manual gives A36 1.19 at low and 1.24 at high pressure.",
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
            Param("area", "Area of the section.", unit="mm^2", symbol="A", **_POS),
            Param("radius_x", "Radius of gyration, strong axis.", unit="mm", symbol="r_x", **_POS),
            Param("radius_y", "Radius of gyration, weak axis.", unit="mm", symbol="r_y", **_POS),
            Param("plastic_modulus_x", "Plastic section modulus, strong axis.", unit="mm^3", symbol="Z_x", **_POS),
            Param("plastic_modulus_y", "Plastic section modulus, weak axis.", unit="mm^3", symbol="Z_y", **_POS),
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
            Output("use", "Greater of the two checks. At most 1.", "1", "η"),
            Output("stability_use", "Check with buckling.", "1", "η_1"),
            Output("section_use", "Check of the plastic section.", "1", "η_2"),
            Output("axial_strength", "Buckling strength for axial load alone.", "kN", "P_u"),
            Output("squash_load", "Plastic axial load.", "kN", "P_p"),
            Output("bending_strength_x", "Moment strength without axial load, strong axis.", "kN*m", "M_mx"),
            Output("bending_strength_y", "Moment strength without axial load, weak axis.", "kN*m", "M_my"),
            Output("euler_x", "Elastic buckling load, strong axis.", "kN", "P_ex", intermediate=True),
            Output("euler_y", "Elastic buckling load, weak axis.", "kN", "P_ey", intermediate=True),
            Output("slenderness", "Greater effective slenderness.", "1", "λ"),
            Output("slenderness_limit", "Greatest slenderness for plastic design.", "1", "C_c"),
            Output("dynamic_strength", "Dynamic design stress.", "MPa", "f_ds", intermediate=True),
        ),
        formulas=(
            "f_ds = c·a·f_y; C_c = √(2·π²·E/f_ds) ≥ λ = max(K·l/r)",
            "s = λ/C_c; F_a = (1 − s²/2)·f_ds/(5/3 + 3·s/8 − s³/8)",
            "P_u = 1.7·A·F_a; P_p = A·f_ds; P_e = π²·E·A/(K·l/r)² per axis",
            "M_p = f_ds·Z; braced: M_m = M_p",
            "Unbraced: M_mx = (1.07 − (l_y/r_y)·√f_ds/3160)·M_px ≤ M_px, f_ds in ksi; M_my with l_x/r_x",
            "η_1 = P/P_u + C_mx·M_x/((1 − P/P_ex)·M_mx) + C_my·M_y/((1 − P/P_ey)·M_my)",
            "P/P_p ≥ 0.15: η_2 = P/P_p + M_x/(1.18·M_px) + M_y/(1.18·M_py)",
            "P/P_p < 0.15: η_2 = M_x/M_px + M_y/M_py",
        ),
        assumptions=(
            "The forces come from a dynamic analysis, and their peaks are taken at the same time.",
            "Flanges and web are stocky enough for plastic design. Check them with G-7693.",
        ),
        limitations=(
            "The manual prints the last term of the allowable stress as (K·l/r)³/C_c³. Its own examples need 1/8 of that, so 1/8 is used here.",
            "The examples scale an allowable stress from a table for 36 ksi. The formula with the dynamic strength gives a lower buckling strength, on the safe side.",
            "The plain slenderness l/r may not exceed the limit either, about the strong axis and, with bending about both axes, about the weak one.",
            "Check the shear of the web, the sidesway of at most 1/25 of the height, and the member rotation of at most 2 degrees as well.",
            "This is the 2008 edition of the manual. A later change exists, so check the edition that your project uses.",
        ),
        sources=(
            blast_manual("Sections 5-37 to 5-39, pages 1507 to 1510; examples 5A-4 (A) and (B), pages 1564 to 1571"),
        ),
        related=(
            "mechanical/G-7690",
            "mechanical/G-7693",
        ),
        formula=_formula,
    )
)
