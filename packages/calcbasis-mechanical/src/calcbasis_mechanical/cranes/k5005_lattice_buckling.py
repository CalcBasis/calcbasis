"""mechanical/K-5005 — overall buckling of a lattice mast, jib or pole with four chords."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import optional_zero, positive

CALC_ID = "mechanical/K-5005"

THEORY = Source(
    title="Buckling of latticed columns with shear flexibility (Engesser)",
    license_status="own_derivation",
    note="Euler load of the four chords, reduced by the shear strain of the lacing, with amplified moments. Derived for this page.",
)


def _formula(v, ctx):
    width, length = v["width"], v["length"]
    young = v["elastic_modulus"] * 1e6  # kN/m²
    chord = v["chord_area"] * 1e-4
    inertia = chord * width**2
    reach = v["length_factor"] * length
    euler = math.pi**2 * young * inertia / reach**2
    panel = v["panel_height"]
    shear = 2.0 * young * v["diagonal_area"] * 1e-4 * width**2 * panel / math.hypot(width, panel) ** 3
    critical = 1.0 / (1.0 / euler + 1.0 / shear)
    axial = v["axial_force"] + v["weight_share"] * v["own_weight"]
    if axial >= critical:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is above the buckling load.",
            hint="Use a wider section, stronger lacing or a shorter buckling length.",
        )
    grow = 1.0 / (1.0 - axial / critical)
    moment = grow * (v["bending_moment"] + axial * v["bow"] / 1000.0)
    full = v["axial_force"] + v["own_weight"]
    arm = width * (math.sqrt(2.0) if v["direction"] == "diagonal" else 2.0)
    force = full / 4.0 + moment / arm
    least = full / 4.0 - moment / arm
    side = math.pi * moment / reach if v["shear_force"] is None else v["shear_force"] * grow
    out = {
        "buckling_load": critical,
        "safety": critical / axial,
        "amplification": grow,
        "design_moment": moment,
        "chord_force": force,
        "least_chord_force": least,
        "chord_stress": force / v["chord_area"] * 10.0,
        "slenderness": reach / (width / 2.0),
        "equivalent_slenderness": math.pi * math.sqrt(young * 4.0 * chord / critical),
        "euler_load": euler,
        "shear_stiffness": shear,
        "design_shear": side,
    }
    if v["chord_radius"] is not None:
        out["chord_slenderness"] = 100.0 * panel / v["chord_radius"]
        if out["chord_slenderness"] > out["equivalent_slenderness"]:
            ctx.warn(
                "slender_chord",
                "One chord between two nodes is more slender than the whole member. Shorten the panels.",
            )
    if v["chord_capacity"] is not None:
        out["utilization"] = 100.0 * force / v["chord_capacity"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", "The chord force is above the permissible force.")
    if grow > 1.33:
        ctx.warn("soft_member", "Deflection adds more than a third to the moment. Use an exact second order analysis.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Overall buckling of a lattice mast, jib or pole",
        version="1.0.0",
        summary="Buckling load of a square lattice member with four chords, including the soft lacing, the moment that grows with the deflection, and the largest chord force, for tower crane masts, jibs and derrick poles.",
        keywords=(
            "lattice mast overall buckling",
            "will the lattice mast of a tower crane buckle",
            "tower crane mast stability axial force and moment",
            "derrick mast buckling",
            "塔身 整体稳定 格构 压弯",
            "起重臂 整体稳定",
            "桅杆 格构 压弯 稳定",
        ),
        inputs=(
            positive("length", "Length of the member.", "m", "L"),
            positive(
                "length_factor",
                "Buckling length over length: 2 for a mast that is free at the top, 1 for a jib or pole held at both ends.",
                "1",
                "μ",
                default=2.0,
                default_reason="free standing mast",
            ),
            positive("width", "Distance between the chord axes. All four sides are equal.", "m", "b"),
            positive("chord_area", "Area of one chord.", "cm**2", "A_c"),
            positive("diagonal_area", "Area of one diagonal.", "cm**2", "A_d"),
            positive("panel_height", "Length that one diagonal covers, along the member.", "m", "p"),
            positive("axial_force", "Axial force at the top or end.", "kN", "N"),
            optional_zero("own_weight", "Weight of the member, if it stands upright.", "kN", "G", "left out"),
            Param(
                "weight_share",
                "Share of the weight that counts for buckling.",
                unit="1",
                symbol="k_G",
                default=0.315,
                default_reason="mast fixed at the foot and free at the top",
                hard_min=0.0,
                hard_max=1.0,
            ),
            optional_zero(
                "bending_moment",
                "Largest moment from loads and wind, without the effect of the deflection.",
                "kN*m",
                "M_1",
                "no moment",
            ),
            optional_zero("bow", "Bow or tilt of the axis from building tolerances.", "mm", "e_0", "straight member"),
            Param(
                "direction",
                "Bending along a side or along a diagonal of the section.",
                kind="choice",
                choices=("side", "diagonal"),
                default="diagonal",
                default_reason="gives the largest chord force",
            ),
            positive(
                "shear_force",
                "Shear force from the loads, without the effect of the deflection.",
                "kN",
                "V_1",
                required=False,
            ),
            positive("chord_radius", "Smallest radius of gyration of one chord.", "cm", "i_1", required=False),
            positive(
                "chord_capacity", "Permissible compression of one chord between two nodes.", "kN", "F_a", required=False
            ),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E", default=206.0, default_reason="steel"),
        ),
        outputs=(
            Output("buckling_load", "Buckling load of the member.", "kN", "N_cr"),
            Output("safety", "Buckling load over axial force.", "1", "ν"),
            Output("amplification", "Factor for the moment from the deflection.", "1", "φ"),
            Output("design_moment", "Moment with deflection.", "kN*m", "M"),
            Output("chord_force", "Largest compression in one chord.", "kN", "F_c"),
            Output("least_chord_force", "Force in the chord on the other side. Negative: tension.", "kN", "F_t"),
            Output("chord_stress", "Stress in the chord with the largest force.", "MPa", "σ_c"),
            Output("utilization", "Chord force in percent of the permissible one.", "percent", "η"),
            Output("slenderness", "Slenderness of the member with stiff lacing.", "1", "λ"),
            Output("equivalent_slenderness", "Slenderness with the real lacing.", "1", "λ_e"),
            Output("chord_slenderness", "Slenderness of one chord between two nodes.", "1", "λ_1"),
            Output("euler_load", "Buckling load with stiff lacing.", "kN", "N_E"),
            Output("shear_stiffness", "Shear stiffness of the lacing.", "kN", "S_V"),
            Output("design_shear", "Shear force for the lacing.", "kN", "V"),
        ),
        formulas=(
            "I = A_c·b², N_E = π²·E·I/(μ·L)²",
            "S_V = 2·E·A_d·b²·p/(b² + p²)^(3/2), N_cr = 1/(1/N_E + 1/S_V)",
            "N_k = N + k_G·G, ν = N_cr/N_k, φ = 1/(1 − N_k/N_cr)",
            "M = φ·(M_1 + N_k·e_0)",
            "F_c = (N + G)/4 + M/(√2·b) (diagonal), F_c = (N + G)/4 + M/(2·b) (side), F_t = (N + G)/4 − M/(√2·b) or M/(2·b)",
            "σ_c = F_c/A_c, η = F_c/F_a",
            "λ = 2·μ·L/b, λ_e = π·√(4·E·A_c/N_cr), λ_1 = p/i_1",
            "V = φ·V_1; without V_1: V = π·M/(μ·L)",
        ),
        assumptions=(
            "Four equal chords stand in a square, and each side has one diagonal per panel.",
            "The nodes work like hinges for the diagonals.",
            "The moment grows with the factor of the first buckling shape.",
        ),
        limitations=(
            "The weight share holds for a mast that is fixed at the foot and free at the top. Take 0.5 for a pole held at both ends.",
            "Codes for tower cranes ask for load factors and add limits. This page is mechanics only.",
            "Check one chord between two nodes on its own, with the bending from its panel load.",
            "A mast with ties to the building needs a frame analysis for its moments.",
        ),
        sources=(THEORY,),
        related=(
            "mechanical/K-5003",
            "mechanical/K-5009",
            "mechanical/K-2406",
            "mechanical/K-4002",
        ),
        formula=_formula,
    )
)
