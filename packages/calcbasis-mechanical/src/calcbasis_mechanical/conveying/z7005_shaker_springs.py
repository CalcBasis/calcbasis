"""mechanical/Z-7005 — leaf springs and natural frequency of a vibrating conveyor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LEAF_SPRING, scope_error

CALC_ID = "mechanical/Z-7005"


def _formula(v, ctx):
    length, thick = v["leaf_length"], v["leaf_thickness"]
    if thick * 10.0 > length:
        raise scope_error(
            CALC_ID, "such a short leaf does not bend like a thin beam.", "The length must be ten thicknesses."
        )
    stiffness = v["leaves"] * 1000.0 * v["youngs_modulus"] * v["leaf_width"] * thick**3 / length**3
    mass = v["trough_mass"]
    if v["counter_mass"] is not None:
        mass = mass * v["counter_mass"] / (mass + v["counter_mass"])
    natural = 30.0 / math.pi * math.sqrt(1000.0 * stiffness / mass)
    ratio = v["frequency"] / natural
    out = {
        "stiffness": stiffness,
        "natural_frequency": natural,
        "frequency_ratio": ratio,
        "bending_stress": 3000.0 * v["youngs_modulus"] * thick * v["amplitude"] / length**2,
        "spring_force": stiffness * v["amplitude"] / 1000.0,
    }
    if v["wanted_ratio"] is not None:
        out["needed_leaves"] = v["leaves"] * (ratio / v["wanted_ratio"]) ** 2
    if 0.95 < ratio < 1.05:
        ctx.warn(
            "at_resonance",
            "The drive runs within 5 % of the natural frequency: small changes of load alter the stroke a lot.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Leaf springs and natural frequency of a vibrating conveyor",
        version="1.0.0",
        summary="Stiffness and bending stress of the leaf springs of a vibrating trough, its natural frequency with or without a counter mass, and the number of leaves for a wanted tuning.",
        keywords=(
            "leaf spring conveyor",
            "natural frequency trough",
            "resonance conveyor",
            "tuning of vibratory feeder",
            "spring stiffness",
            "板弹簧",
            "固有频率",
            "共振输送机",
            "振动槽",
            "调谐",
        ),
        inputs=(
            Param(
                "trough_mass",
                "Mass of the trough with its share of the material.",
                unit="kg",
                symbol="m_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "counter_mass",
                "Mass of a base or counter trough that swings freely against it; left out, the springs stand on a rigid base.",
                unit="kg",
                symbol="m_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "leaves",
                "Number of leaves in all spring packs, each free to bend on its own.",
                symbol="z",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "leaf_length",
                "Free length between the clamps.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("leaf_width", "Width of a leaf.", unit="mm", symbol="w", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "leaf_thickness", "Thickness of a leaf.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "youngs_modulus",
                "Young's modulus; about 206 for spring steel, far lower for glass fibre leaves.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("frequency", "Working speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "amplitude",
                "Amplitude between both ends of the springs.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_ratio",
                "Working over natural frequency wanted, for the number of leaves.",
                symbol="r_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("stiffness", "Stiffness of all leaves.", "N/mm", "k"),
            Output("natural_frequency", "Natural frequency.", "rpm", "n_0"),
            Output("frequency_ratio", "Working over natural frequency.", "1", "r"),
            Output("bending_stress", "Alternating bending stress at the clamps.", "MPa", "σ"),
            Output("spring_force", "Peak force of all springs.", "kN", "F"),
            Output("needed_leaves", "Number of leaves for the wanted ratio, not rounded.", "1", "z_w"),
        ),
        formulas=(
            "k = z·E·w·t³/L³",
            "m = m_1·m_2/(m_1 + m_2), n_0 = 30/π·√(k/m), r = n/n_0",
            "σ = 3·E·t·a/L², F = k·a, z_w = z·(r/r_w)²",
        ),
        assumptions=(
            "Both ends of a leaf stay parallel; the clamps do not give.",
            "Trough and base are rigid, and the leaves have no mass.",
        ),
        limitations=(
            "Leaves that touch each other in a pack rub and are stiffer: use spacers.",
            "Compare the stress with the fatigue strength at the clamp, where fretting lowers it.",
            "The load on the trough changes the natural frequency: check it empty and full.",
        ),
        sources=(LEAF_SPRING,),
        related=(
            "mechanical/Z-7001",
            "mechanical/Z-7002",
            "mechanical/Z-7007",
        ),
        formula=_formula,
    )
)
