"""mechanical/G-3301 — elastic critical moment for lateral-torsional buckling, three-factor formula."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3301"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

ENV_F = Source(
    title="ENV 1993-1-1:1992, Eurocode 3, Annex F (informative): lateral-torsional buckling; also given in "
    "Access Steel NCCI SN003, Elastic critical moment for lateral torsional buckling",
    publisher="CEN; Access Steel",
    license_status="method_cited",
    note="M_cr = C_1·π²·E·I_z/(k·L)²·{√[(k/k_w)²·I_w/I_z + (k·L)²·G·I_t/(π²·E·I_z) + (C_2·z_g − C_3·z_j)²] − "
    "(C_2·z_g − C_3·z_j)} for a uniform member bent about its major axis. EN 1993-1-1:2005 does not give a "
    "formula for M_cr. Method cited; text not reproduced. Written from memory.",
)


def critical_moment(e, g, iz, it, iw, length, c1, c2, zg, c3, zj, k, kw) -> float:
    """M_cr in N·mm for lengths in mm and moduli in MPa."""
    kl = k * length
    shift = c2 * zg - c3 * zj
    root = math.sqrt((k / kw) ** 2 * iw / iz + kl**2 * g * it / (math.pi**2 * e * iz) + shift**2)
    return c1 * math.pi**2 * e * iz / kl**2 * (root - shift)


def _formula(v, ctx):
    mcr = critical_moment(
        v["elastic_modulus"],
        v["shear_modulus"],
        v["inertia_z"],
        v["torsion_constant"],
        v["warping_constant"],
        v["length"],
        v["c1"],
        v["c2"],
        v["load_height"],
        v["c3"],
        v["monosymmetry_parameter"],
        v["k"],
        v["k_w"],
    )
    euler = math.pi**2 * v["elastic_modulus"] * v["inertia_z"] / (v["k"] * v["length"]) ** 2
    return {"critical_moment": mcr / 1.0e6, "euler_force_z": euler / 1000.0}


register(
    Calculation(
        id=CALC_ID,
        name="Elastic critical moment for lateral-torsional buckling (three-factor formula)",
        version="1.0.0",
        summary=(
            "Elastic critical moment M_cr of a uniform steel beam bent about its major axis, by the three-factor "
            "formula of ENV 1993-1-1 Annex F and NCCI SN003. It uses the minor-axis second moment of area, the "
            "torsion and warping constants, the length between lateral restraints, the factors C_1, C_2 and C_3 "
            "for the moment diagram, the height z_g of the load above the shear centre and the effective length "
            "factors k and k_w. M_cr feeds the slenderness λ̄_LT of EN 1993-1-1 clause 6.3.2 (G-3104)."
        ),
        keywords=(
            "elastic critical moment",
            "Mcr",
            "lateral-torsional buckling",
            "C1 C2 C3",
            "Eurocode 3",
            "NCCI SN003",
            "warping constant",
            "欧标",
            "弹性临界弯矩",
            "侧扭屈曲",
            "弯扭屈曲临界弯矩",
            "翘曲常数",
        ),
        inputs=(
            Param("inertia_z", "Second moment of area about the minor (z-z) axis.", unit="mm**4", symbol="I_z", **_POS),
            Param("torsion_constant", "St Venant torsion constant.", unit="mm**4", symbol="I_t", hard_min=0.0),
            Param("warping_constant", "Warping constant.", unit="mm**6", symbol="I_w", hard_min=0.0),
            Param("length", "Length between points of lateral restraint.", unit="mm", symbol="L", **_POS),
            Param(
                "c1",
                "Factor for the shape of the moment diagram: 1.0 for uniform moment, about 1.13 for uniform load "
                "and 1.35 for a central point load on a simply supported span (the values depend on the source).",
                symbol="C_1",
                default=1.0,
                default_reason="uniform moment, the most severe case",
                **_POS,
            ),
            Param(
                "c2",
                "Factor for the height of the load: about 0.45 for uniform load and 0.55 to 0.63 for a central "
                "point load. Only used when load_height is not zero.",
                symbol="C_2",
                default=0.0,
                default_reason="loads applied at the shear centre, or end moments only",
                hard_min=0.0,
            ),
            Param(
                "load_height",
                "z_g, height of the point of load application above the shear centre: positive for a load that "
                "acts towards the shear centre (on the top flange for gravity load), which is destabilising.",
                unit="mm",
                symbol="z_g",
                default=0.0,
                default_reason="loads applied at the shear centre",
            ),
            Param(
                "c3",
                "Factor for monosymmetric sections. Only used when monosymmetry_parameter is not zero.",
                symbol="C_3",
                default=0.0,
                default_reason="doubly symmetric section",
                hard_min=0.0,
            ),
            Param(
                "monosymmetry_parameter",
                "z_j, the monosymmetry parameter of the section: zero for doubly symmetric sections, positive when "
                "the larger flange is in compression.",
                unit="mm",
                symbol="z_j",
                default=0.0,
                default_reason="doubly symmetric section",
            ),
            Param(
                "k",
                "Effective length factor for rotation of the ends in plan: 1.0 free, 0.5 fully fixed.",
                symbol="k",
                default=1.0,
                default_reason="ends free to rotate in plan, the usual and safe assumption",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "k_w",
                "Effective length factor for warping of the ends: 1.0 free, 0.5 fully prevented.",
                symbol="k_w",
                default=1.0,
                default_reason="ends free to warp, the usual and safe assumption",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="the value EN 1993-1-1 gives for steel",
                **_POS,
            ),
            Param(
                "shear_modulus",
                "Shear modulus.",
                unit="MPa",
                symbol="G",
                default=80770.0,
                default_reason="E/(2·(1 + 0.3)) for steel, about 81,000 MPa",
                **_POS,
            ),
        ),
        outputs=(
            Output("critical_moment", "Elastic critical moment for lateral-torsional buckling.", "kN*m", "M_cr"),
            Output("euler_force_z", "π²·E·I_z/(k·L)².", "kN", "N_cr,z", intermediate=True),
        ),
        formulas=(
            "M_cr = C_1·π²·E·I_z/(k·L)²·{√[(k/k_w)²·I_w/I_z + (k·L)²·G·I_t/(π²·E·I_z) + s²] − s}",
            "s = C_2·z_g − C_3·z_j",
            "doubly symmetric, load at the shear centre, k = k_w = 1: M_cr = C_1·π²·E·I_z/L²·√[I_w/I_z + L²·G·I_t/(π²·E·I_z)]",
        ),
        assumptions=(
            "Uniform member, restrained against lateral movement and twist at both ends of the length L.",
            "Elastic behaviour; the section does not distort.",
        ),
        limitations=(
            "The factors C_1, C_2 and C_3 are inputs: they depend on the moment diagram and the end restraint "
            "and differ slightly between sources.",
            "Cantilevers and beams with intermediate elastic restraints need other methods.",
        ),
        sources=(ENV_F,),
        related=("mechanical/G-3104", "mechanical/G-3105", "mechanical/G-1201"),
        formula=_formula,
    )
)
