"""mechanical/L-9109 — impact force of a falling object by the energy method."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._dynamics import GRAVITY, derivation, exactly_one

CALC_ID = "mechanical/L-9109"


def _formula(v, ctx):
    mass, height = v["mass"], v["drop_height"]
    weight = mass * GRAVITY  # N
    share = mass / (mass + v["struck_mass"])  # energy left after a plastic impact
    energy = weight * height * share  # J
    if exactly_one(v, CALC_ID, ("stiffness", "stopping_distance")) == "stiffness":
        static = weight / v["stiffness"]  # m
        factor = 1.0 + math.sqrt(1.0 + 2.0 * height * share / static)
        displacement = factor * static
    else:
        displacement = v["stopping_distance"] / 1000.0
        factor = 1.0 + height * share / displacement
    return {
        "impact_force": factor * weight / 1000.0,
        "impact_factor": factor,
        "displacement": 1000.0 * displacement,
        "impact_velocity": math.sqrt(2.0 * GRAVITY * height),
        "impact_energy": energy / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Impact force of a falling object (energy method)",
        version="1.0.0",
        summary="Largest force and displacement when an object falls on an elastic member of known stiffness, or the mean force when it is stopped over a known distance, with the energy lost to the mass of the member.",
        keywords=(
            "falling object",
            "dropped object",
            "drop impact",
            "impact factor",
            "impact force",
            "energy method",
            "落物冲击",
            "重物坠落",
            "冲击系数",
            "坠落冲击力",
            "能量法 冲击",
        ),
        inputs=(
            Param("mass", "Mass of the falling object.", unit="kg", symbol="m", hard_min=0.0, hard_min_exclusive=True),
            Param("drop_height", "Free fall height above the member.", unit="m", symbol="h", hard_min=0.0),
            Param(
                "stiffness",
                "Stiffness of the member at the point of impact.",
                unit="N/m",
                symbol="k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stopping_distance",
                "Distance over which the object is stopped by crushing or yielding, instead of the stiffness.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "struck_mass",
                "Equivalent mass of the member at the point of impact, for example 17/35 of a simply supported beam.",
                unit="kg",
                symbol="m_e",
                hard_min=0.0,
                default=0.0,
                default_reason="No energy lost in the impact, on the safe side.",
            ),
        ),
        outputs=(
            Output(
                "impact_force",
                "Largest force on an elastic member, or mean force over the stopping distance.",
                "kN",
                "F",
            ),
            Output("impact_factor", "Force over the weight of the object.", "1", "K"),
            Output("displacement", "Largest displacement of the member.", "mm", "δ"),
            Output("impact_velocity", "Velocity just before the impact.", "m/s", "v"),
            Output("impact_energy", "Energy left after the impact.", "kJ", "W_i"),
        ),
        formulas=(
            "v = √(2 g h), W_i = m g h · m/(m + m_e)",
            "elastic: K = 1 + √(1 + 2 h m/[(m + m_e) δ_st]), δ_st = m g/k",
            "stopped over s: K = 1 + h m/[(m + m_e) s]",
            "F = K m g, δ = K δ_st or s",
        ),
        assumptions=(
            "The object stays in contact with the member after the impact (plastic impact) and does not deform itself.",
            "The member stays elastic when the stiffness is used.",
        ),
        limitations=(
            "The force does not include the member's own weight and other loads.",
            "Local perforation, rebound and wave effects are not covered.",
        ),
        sources=(
            derivation(
                "Energy balance",
                "momentum is conserved in the plastic impact, which leaves the share m/(m + m_e) of the energy; this and the work of the weight over the displacement equal the strain energy k δ²/2 or F s.",
            ),
        ),
        related=(
            "mechanical/L-9006",
            "mechanical/L-9002",
            "mechanical/M-5109",
        ),
        formula=_formula,
    )
)
