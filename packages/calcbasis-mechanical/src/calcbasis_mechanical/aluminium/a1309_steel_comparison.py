"""mechanical/A-1309 — aluminium and steel compared by weight (mechanics)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Source, register

from ._en1999 import choice, load, positive

CALC_ID = "mechanical/A-1309"


def _formula(v, ctx):
    density = v["aluminium_density"] / v["steel_density"]
    stiff = v["steel_modulus"] / v["youngs_modulus"]
    strong = v["steel_strength"] / v["aluminium_strength"]
    scaled = {"tie": density * stiff, "beam": density * sqrt(stiff), "plate": density * stiff ** (1.0 / 3.0)}
    forced = {"tie": density * strong, "beam": density * strong ** (2.0 / 3.0), "plate": density * sqrt(strong)}
    kind = v["member"]
    out = {
        "specific_strength_aluminium": v["aluminium_strength"] / v["aluminium_density"] * 1.0e3,
        "specific_strength_steel": v["steel_strength"] / v["steel_density"] * 1.0e3,
        "specific_stiffness_aluminium": v["youngs_modulus"] / v["aluminium_density"],
        "specific_stiffness_steel": v["steel_modulus"] / v["steel_density"],
        "inertia_ratio": stiff,
        "size_ratio": {"tie": stiff**0.5, "beam": stiff**0.25, "plate": stiff ** (1.0 / 3.0)}[kind],
        "weight_ratio_stiffness": scaled[kind],
        "weight_ratio_strength": forced[kind],
        "weight_ratio": max(scaled[kind], forced[kind]),
        "weight_ratio_same_depth": density * stiff,
    }
    if v["steel_weight"] is not None:
        out["aluminium_weight"] = v["steel_weight"] * out["weight_ratio"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium or steel: weight for equal stiffness and strength",
        version="1.0.0",
        summary=(
            "Compares aluminium with steel by strength and stiffness per weight, and gives the weight of an "
            "aluminium tie, beam or plate that replaces a steel one."
        ),
        keywords=(
            "aluminium versus steel weight comparison",
            "specific strength specific stiffness aluminum steel",
            "replace steel beam with aluminium equal deflection",
            "铝合金 比强度 比刚度",
            "铝代钢 等挠度 重量",
        ),
        inputs=(
            choice(
                "member",
                (
                    "tie for tension, beam for a profile scaled in both directions, plate for a flat plate in "
                    "bending that gets thicker."
                ),
                "tie",
                "beam",
                "plate",
            ),
            positive(
                "aluminium_strength",
                "Strength of the aluminium, with softening by welds if there are any.",
                "MPa",
                "f_a",
            ),
            positive("steel_strength", "Strength of the steel, of the same kind.", "MPa", "f_s"),
            load(
                "steel_weight", "Mass of the steel part, for the mass of its replacement.", "kg", "m_s", required=False
            ),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
            positive(
                "steel_modulus",
                "Elastic modulus of the steel.",
                "MPa",
                "E_s",
                default=210000.0,
                default_reason="Value of EN 1993-1-1.",
            ),
            positive(
                "aluminium_density",
                "Density of the aluminium.",
                "kg/m**3",
                "ρ_a",
                default=2700.0,
                default_reason="Value of GB 50429 and EN 1999-1-1.",
            ),
            positive(
                "steel_density",
                "Density of the steel.",
                "kg/m**3",
                "ρ_s",
                default=7850.0,
                default_reason="Value of EN 1991-1-1 for structural steel, rounded.",
            ),
        ),
        outputs=(
            Output("weight_ratio", "Aluminium weight over steel weight for both demands.", "1", "r"),
            Output("weight_ratio_stiffness", "The same for equal stiffness.", "1", "r_E"),
            Output("weight_ratio_strength", "The same for equal strength.", "1", "r_f"),
            Output("weight_ratio_same_depth", "The same for equal stiffness at the same depth.", "1", "r_d"),
            Output("inertia_ratio", "Second moment of area needed, over that of the steel section.", "1", "k_E"),
            Output(
                "size_ratio",
                ("Width and depth (beam, tie) or thickness (plate) over that of steel, for equal stiffness."),
                "1",
                "k_h",
            ),
            Output("specific_strength_aluminium", "Strength per density of the aluminium.", "kN*m/kg", "s_a"),
            Output("specific_strength_steel", "Strength per density of the steel.", "kN*m/kg", "s_s"),
            Output("specific_stiffness_aluminium", "Modulus per density of the aluminium.", "MN*m/kg", "e_a"),
            Output("specific_stiffness_steel", "Modulus per density of the steel.", "MN*m/kg", "e_s"),
            Output("aluminium_weight", "Mass of the aluminium part.", "kg", "m_a"),
        ),
        formulas=(
            "s_a = f_a/ρ_a, s_s = f_s/ρ_s, e_a = E/ρ_a, e_s = E_s/ρ_s",
            "k_E = E_s/E, k_f = f_s/f_a, k_ρ = ρ_a/ρ_s",
            "r_E = k_ρ·k_E (tie), k_ρ·√k_E (beam), k_ρ·k_E^(1/3) (plate)",
            "r_f = k_ρ·k_f (tie), k_ρ·k_f^(2/3) (beam), k_ρ·√k_f (plate)",
            "r_d = k_ρ·k_E",
            "k_h = √k_E (tie), k_E^(1/4) (beam), k_E^(1/3) (plate)",
            "r = max(r_E, r_f), m_a = r·m_s",
        ),
        assumptions=(
            "The aluminium part has the same length, supports and load as the steel part.",
            "Beams keep their shape: width, depth and wall thickness grow by the same factor.",
        ),
        limitations=("Buckling, fatigue, joints and the smaller own weight are not in the comparison.",),
        sources=(
            Source(
                title="Weight of ties, beams and plates of equal stiffness and strength (own derivation)",
                license_status="own_derivation",
                note=(
                    "Area, section modulus and second moment of area grow with the second, third and fourth power "
                    "of the size of a section; for a plate with the first, second and third power of its thickness."
                ),
            ),
        ),
        related=(
            "mechanical/A-1301",
            "mechanical/A-3704",
        ),
        formula=_formula,
    )
)
