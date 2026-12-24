"""mechanical/C-8005 — Moving mass and damping of a machine foundation on piles (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive, zero
from ._machine import SCOPE, embedment

CALC_ID = "mechanical/C-8005"


def _formula(v, ctx):
    a, b, mass = v["base_x"], v["base_y"], v["mass"]
    area = a * b
    length = v["pile_length"]
    share = min(max((length - 10.0) / 5.0, 0.0), 1.0)
    moving = min(1.8 + 0.6 * share, length)
    added = moving * area * v["pile_soil_density"]
    ratio = mass / (v["soil_density"] * area * math.sqrt(area))
    ends = v["pile_type"] == "end_bearing"
    if ends or v["cap_contact"] == "no":
        factor = 0.10
    else:
        factor = 0.20 if v["soil"] == "clay" else 0.14
    plain = factor / math.sqrt(ratio)
    depth = embedment(v["embedment_depth"], area)
    up = 1.0 + (1.0 if ends else 0.8) * depth
    side = 1.0 + (1.4 if ends else 1.6) * depth
    vertical, other = up * plain, side * 0.5 * plain
    if max(vertical, other) >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the damping comes out at or above critical. The foundation is too light for its base.",
            hint="Check mass and the sides of the base.",
        )
    turn = 1.0 + 0.4 * added / mass
    result = {
        "vertical_mass": mass + added,
        "horizontal_mass": mass + 0.4 * added,
        "added_mass": added,
        "moving_length": moving,
        "inertia_factor": turn,
        "vertical_damping": vertical,
        "coupled_damping": other,
        "torsional_damping": other,
        "mass_ratio": ratio,
        "embedment_ratio": depth,
    }
    for axis in ("x", "y", "z"):
        if v[f"inertia_{axis}"] is not None:
            result[f"total_inertia_{axis}"] = turn * v[f"inertia_{axis}"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Moving mass and damping of a machine foundation on piles (GB 50040)",
        version="1.0.0",
        summary="Mass of piles and soil that moves with a pile-supported machine foundation, and its damping ratios with the effect of embedment, to GB 50040-2020, 3.4.19 to 3.4.22.",
        keywords=(
            "桩上的机器基础",
            "土一起振动",
            "soil that moves with the piles",
            "machine foundation on piles",
            "participating mass",
            "added soil mass",
            "pile damping ratio",
            "embedment",
            "friction pile",
            "end-bearing pile",
            "GB 50040",
            "桩基参振质量",
            "桩基阻尼比",
            "桩间土",
            "折算长度",
            "承台埋深",
            "动力机器桩基",
            "端承桩",
            "摩擦桩",
        ),
        inputs=(
            positive(
                "mass", "Mass of the foundation with the machine and the soil on the base, without piles.", "t", "m"
            ),
            positive("base_x", "Side of the pile cap along x.", "m", "a"),
            positive("base_y", "Side of the pile cap along y.", "m", "b"),
            positive("pile_length", "Length of the piles.", "m", "l"),
            positive("pile_soil_density", "Mean density of piles and soil between them.", "t/m**3", "ρ_p"),
            positive("soil_density", "Density of the soil below the cap.", "t/m**3", "ρ"),
            Param(
                "pile_type",
                "How the piles carry: by friction or mostly at the tip.",
                kind="choice",
                choices=("friction", "end_bearing"),
            ),
            Param(
                "soil",
                "Soil just below the cap.",
                kind="choice",
                choices=("clay", "silt_or_sand"),
                default="silt_or_sand",
                default_reason="the lower damping",
            ),
            Param(
                "cap_contact",
                "Does the soil still touch the bottom of the cap? Soft soil may settle away from it.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="the lower damping",
            ),
            zero("embedment_depth", "Depth of the cap in well compacted soil.", "m", "h_t", "no gain from embedment"),
            positive("inertia_x", "Mass moment of inertia about x, without piles (C-8007).", "t*m**2", "J_θ", False),
            positive("inertia_y", "Mass moment of inertia about y, without piles.", "t*m**2", "J_φ", False),
            positive(
                "inertia_z", "Mass moment of inertia about the vertical axis, without piles.", "t*m**2", "J_ψ", False
            ),
        ),
        outputs=(
            Output("vertical_mass", "Mass for vertical vibration.", "t", "m_pz"),
            Output("horizontal_mass", "Mass for sliding and rocking.", "t", "m_px"),
            Output("added_mass", "Mass of piles and soil that moves in vertical vibration.", "t", "m_0"),
            Output("moving_length", "Length of the piles that counts.", "m", "l_t"),
            Output("inertia_factor", "Factor on the moments of inertia.", "1", "κ"),
            Output("total_inertia_x", "Moment of inertia about x with piles.", "t*m**2", "J_pθ"),
            Output("total_inertia_y", "Moment of inertia about y with piles.", "t*m**2", "J_pφ"),
            Output("total_inertia_z", "Moment of inertia about the vertical axis with piles.", "t*m**2", "J_pψ"),
            Output("vertical_damping", "Damping ratio of vertical vibration.", "1", "ζ_pz"),
            Output("coupled_damping", "Damping ratio of sliding with rocking, both modes.", "1", "ζ_ph"),
            Output("torsional_damping", "Damping ratio of twisting.", "1", "ζ_pψ"),
            Output("mass_ratio", "Mass ratio of the foundation.", "1", "m_r"),
            Output("embedment_ratio", "Depth ratio that counts.", "1", "δ_d"),
        ),
        formulas=(
            "l_t = 1.8 m for l ≤ 10 m, 2.4 m for l ≥ 15 m, between them on a line",
            "m_0 = l_t·a·b·ρ_p, m_pz = m + m_0, m_px = m + 0.4·m_0",
            "κ = 1 + 0.4·m_0/m, J_p = κ·J",
            "m_r = m/(ρ·A·√A), A = a·b",
            "ζ_pz = β_z·c_z/√m_r, c_z = 0.20 clay, 0.14 silt or sand, 0.10 end bearing or no contact",
            "ζ_ph = ζ_pψ = β·0.5·c_z/√m_r",
            "friction: β_z = 1 + 0.8·δ_d, β = 1 + 1.6·δ_d; end bearing: β_z = 1 + δ_d, β = 1 + 1.4·δ_d",
            "δ_d = h_t/√A ≤ 0.6",
        ),
        assumptions=(
            "Piles and soil between them move together with the cap over the length l_t.",
            "The mass ratio uses the mass without piles.",
        ),
        limitations=(
            SCOPE,
            "Tests on site come first. For driven and tube-driven piles the standard asks for them.",
            "Without contact below the cap, embedment helps only where the soil at the sides is dense.",
            "Use these masses with the pile stiffness from C-8004, not with the stiffness of natural ground.",
        ),
        sources=(
            gb50040(
                "3.4.19 to 3.4.22", "Moving mass, moments of inertia, damping ratios and embedment of pile foundations."
            ),
        ),
        related=(
            "mechanical/C-8004",
            "mechanical/C-8003",
            "mechanical/C-8101",
            "mechanical/C-8103",
        ),
        formula=_formula,
    )
)
