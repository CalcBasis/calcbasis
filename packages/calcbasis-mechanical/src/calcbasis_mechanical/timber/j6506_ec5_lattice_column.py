"""mechanical/J-6506 — timber lattice column (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, column_factor, en1995, missing

CALC_ID = "mechanical/J-6506"


def _formula(v, ctx):
    area, distance = v["flange_width"] * v["flange_depth"], v["flange_distance"]
    length = 1000.0 * v["length"]
    if v["joints"] == "glued":
        if v["eccentricity"] is None:
            raise missing(CALC_ID, "glued joints need the eccentricity.", "Give 0 if the axes meet in one point.")
        inertia = area * v["flange_depth"] ** 2 / 12.0
        extra = (4.0 if v["lattice"] == "v" else 1.0) * v["eccentricity"] ** 2 * area / inertia
        extra *= (distance / length) ** 2
    else:
        if any(v[name] is None for name in ("nails", "slip_modulus", "modulus_mean")):
            raise missing(CALC_ID, "nailed joints need nails, slip_modulus and modulus_mean.", "Give all three values.")
        extra = (25.0 if v["lattice"] == "v" else 50.0) * distance * v["modulus_mean"] * area
        extra /= length**2 * v["nails"] * v["slip_modulus"] * math.sin(2.0 * math.radians(v["diagonal_angle"]))
        if v["nails"] < 4.0:
            ctx.warn("few_nails", "Each diagonal needs at least four nails in every shear plane at a node.")
    solid = 2.0 * length / distance
    slender = solid * max(math.sqrt(1.0 + extra), 1.05)
    flange = math.sqrt(12.0) * 1000.0 * v["node_distance"] / min(v["flange_depth"], v["flange_width"])
    if flange > 60.0 * (1.0 + 1e-9):
        ctx.warn("slender_flange", "The flange is too slender between the nodes. The method allows 60.")
    if 3.0 * v["node_distance"] > v["length"] * (1.0 + 1e-9):
        ctx.warn("few_bays", "The column needs at least three bays.")
    stiff = math.sqrt(v["compressive_strength_k"] / v["modulus_5"]) / math.pi
    factor = column_factor(slender * stiff, v["timber"])
    other = column_factor(math.sqrt(12.0) * length / v["flange_width"] * stiff, v["timber"])
    full = 2.0 * area * v["compressive_strength"] / 1000.0
    capacity = full * min(factor, other)
    if v["axial_force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The column buckles under this force.")
    return {
        "utilization": v["axial_force"] / capacity,
        "capacity": capacity,
        "capacity_z": full * factor,
        "capacity_y": full * other,
        "effective_slenderness": slender,
        "solid_slenderness": solid,
        "lattice_factor": extra,
        "flange_slenderness": flange,
        "buckling_factor": factor,
        "shear_force": v["axial_force"] * min(max(slender, 30.0), 60.0) / (3600.0 * factor),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber lattice column (Eurocode 5)",
        version="1.0.0",
        summary="Buckling of a timber column of two flanges with a V or N lattice between them, glued or nailed, and the shear force on the lattice.",
        keywords=(
            "lattice column",
            "laced column",
            "V-truss",
            "N-truss",
            "格构柱",
            "缀条",
            "换算长细比",
            "EN 1995-1-1",
            "Eurocode 5",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "timber",
                "solid: solid timber. glulam: glued laminated timber or LVL.",
                kind="choice",
                choices=("solid", "glulam"),
            ),
            Param("lattice", "v: diagonals only. n: diagonals and posts.", kind="choice", choices=("v", "n")),
            Param("joints", "Glued or nailed nodes.", kind="choice", choices=("glued", "nailed")),
            Param(
                "flange_width",
                "Width of a flange, at right angles to the lattice.",
                unit="mm",
                symbol="b_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_depth",
                "Depth of a flange, in the plane of the lattice.",
                unit="mm",
                symbol="h_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_distance",
                "Distance between the axes of the flanges.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length", "Buckling length of the column.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "node_distance",
                "Distance between the nodes of a flange.",
                unit="m",
                symbol="l_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity",
                "Distance by which the axes of the lattice miss each other at the flange. For glued joints.",
                unit="mm",
                symbol="e",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "diagonal_angle",
                "Angle between diagonal and flange.",
                unit="deg",
                symbol="θ",
                default=45.0,
                default_reason="usual slope",
                required=False,
                hard_min=10.0,
                hard_max=80.0,
            ),
            Param(
                "nails",
                "Nails in one diagonal, all pieces of it together. For nailed joints.",
                symbol="n",
                required=False,
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "slip_modulus",
                "Slip modulus of a nail in the ultimate limit state.",
                unit="N/mm",
                symbol="K_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus_mean",
                "Mean modulus of elasticity.",
                unit="MPa",
                symbol="E_mean",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength",
                "Design compressive strength along the grain.",
                unit="MPa",
                symbol="f_c,0,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength_k",
                "Characteristic compressive strength along the grain.",
                unit="MPa",
                symbol="f_c,0,k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus_5",
                "Modulus of elasticity along the grain, 5 % value.",
                unit="MPa",
                symbol="E_0,05",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_force", "Design axial force.", unit="kN", symbol="F_c,d", hard_min=0.0, hard_min_exclusive=True
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Smaller buckling load of both directions.", "kN", "F_R"),
            Output("capacity_z", "Buckling load in the plane of the lattice.", "kN", "F_Rz"),
            Output("capacity_y", "Buckling load the other way, sum of the flanges.", "kN", "F_Ry"),
            Output("effective_slenderness", "Slenderness with the give of the lattice.", "1", "λ_ef"),
            Output("solid_slenderness", "Slenderness as if the flanges were one piece.", "1", "λ_tot"),
            Output("lattice_factor", "Extra give of the lattice.", "1", "μ"),
            Output("flange_slenderness", "Slenderness of a flange between nodes, at most 60.", "1", "λ_f"),
            Output("buckling_factor", "Factor for buckling in the plane of the lattice.", "1", "k_c"),
            Output("shear_force", "Design shear force of the lattice.", "kN", "V_d"),
        ),
        formulas=(
            "λ_ef = max(λ_tot·√(1 + μ), 1.05·λ_tot), λ_tot = 2·l/h",
            "glued: μ = c·e²·A_f/I_f·(h/l)², c = 4 (V) or 1 (N)",
            "nailed: μ = c·h·E_mean·A_f/(l²·n·K_u·sin 2θ), c = 25 (V) or 50 (N)",
            "F_R = k_c·f_c,0,d·2·A_f",
            "V_d = F_c,d·λ_ef/(3600·k_c), with λ_ef from 30 to 60",
        ),
        assumptions=(
            "The column is symmetric, has two equal rectangular flanges and is braced at both ends.",
            "The slenderness of a flange between nodes uses its smaller side.",
        ),
        limitations=(
            EC5_SCOPE,
            "Lattices on both sides may be shifted by half of the distance of the nodes.",
            "The posts of an N lattice need at least n·sin θ nails.",
            "Check the diagonals, posts and nodes for the shear force.",
        ),
        sources=(en1995("C.2.2, C.4 and 6.3.2", "Equations C.5, C.14 to C.19 and the buckling factor."),),
        related=(
            "mechanical/J-6505",
            "mechanical/J-6504",
            "mechanical/J-6406",
            "mechanical/J-7208",
        ),
        formula=_formula,
    )
)
