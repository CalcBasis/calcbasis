"""mechanical/K-2505 — natural frequency of a crane girder with a load on its ropes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._common import GRAVITY, optional_zero, positive

CALC_ID = "mechanical/K-2505"


def _formula(v, ctx):
    girder = 48.0 * v["elastic_modulus"] * 1e6 * v["inertia"] * 1e-8 / v["span"] ** 3
    ropes = v["rope_parts"] * v["rope_modulus"] * 1e6 * v["rope_area"] * 1e-6 / v["rope_length"]
    moving = 17.0 / 35.0 * v["girder_mass"] + v["trolley_mass"]
    load = v["load_mass"]
    total = moving * ropes + load * (girder + ropes)
    root = math.sqrt(total**2 - 4.0 * moving * load * girder * ropes)
    high = (total + root) / (2.0 * moving * load)
    low = girder * ropes / (moving * load * high)
    both = 1.0 / (1.0 / girder + 1.0 / ropes)
    return {
        "frequency": math.sqrt(low) / (2.0 * math.pi),
        "second_frequency": math.sqrt(high) / (2.0 * math.pi),
        "empty_frequency": math.sqrt(girder / moving) / (2.0 * math.pi),
        "girder_stiffness": girder,
        "rope_stiffness": ropes,
        "moving_mass": moving,
        "girder_deflection": (load + v["trolley_mass"]) * GRAVITY / girder * 1000.0,
        "load_deflection": load * GRAVITY / both * 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crane girder with load on ropes: natural frequency",
        version="1.0.0",
        summary="Lowest natural frequency of a bridge crane with the load in the middle of the span, from the stiffness of girder and ropes.",
        keywords=(
            "crane girder natural frequency",
            "bridge crane vibration",
            "two mass model crane",
            "rope stiffness load bounce",
            "起重机 主梁 自振频率",
            "桥式起重机 振动 频率",
            "满载自振频率",
        ),
        inputs=(
            positive("span", "Span of the girders.", "m", "S"),
            positive(
                "inertia", "Second moment of area of all main girders together, for vertical bending.", "cm**4", "I"
            ),
            positive("elastic_modulus", "Elastic modulus of the girder steel.", "GPa", "E"),
            positive("girder_mass", "Mass of all main girders together, spread along the span.", "t", "m_g"),
            optional_zero("trolley_mass", "Mass of the trolley.", "t", "m_t", "no trolley"),
            positive("load_mass", "Mass of load and hook block.", "t", "m_Q"),
            positive("rope_parts", "Number of rope parts that carry the load.", None, "n"),
            positive("rope_area", "Metal area of one rope.", "mm**2", "A_r"),
            positive("rope_modulus", "Elastic modulus of the rope, from its maker.", "GPa", "E_r"),
            positive("rope_length", "Length of the rope parts between trolley and hook block.", "m", "l_r"),
        ),
        outputs=(
            Output("frequency", "Lowest natural frequency, load and girder swing together.", "Hz", "f_1"),
            Output(
                "second_frequency", "Second natural frequency, load and girder swing against each other.", "Hz", "f_2"
            ),
            Output("empty_frequency", "Natural frequency of the girder with the empty trolley.", "Hz", "f_0"),
            Output("girder_stiffness", "Stiffness of the girders at mid-span.", "kN/m", "k_g"),
            Output("rope_stiffness", "Stiffness of the ropes.", "kN/m", "k_r"),
            Output("moving_mass", "Part of the mass of girder and trolley that moves.", "t", "m_1"),
            Output("girder_deflection", "Deflection of the girders from trolley and load.", "mm", "δ_g"),
            Output("load_deflection", "Way that the hook sinks when it takes the load.", "mm", "δ_Q"),
        ),
        formulas=(
            "k_g = 48·E·I/S³, k_r = n·E_r·A_r/l_r",
            "m_1 = (17/35)·m_g + m_t",
            "(2·π·f)² = [B ± √(B² − 4·m_1·m_Q·k_g·k_r)]/(2·m_1·m_Q), B = m_1·k_r + m_Q·(k_g + k_r)",
            "f_0 = √(k_g/m_1)/(2·π)",
            "δ_g = (m_t + m_Q)·g/k_g, δ_Q = m_Q·g·(1/k_g + 1/k_r)",
        ),
        assumptions=(
            "The trolley stands in the middle of the span, and the girders rest on rigid supports.",
            "The girders have the same section over the whole span and bend as they do under a force at mid-span.",
        ),
        limitations=(
            "Only vertical movement. The swing of the load as a pendulum and side vibration are not covered.",
            "The rails, the end carriages and the runway girder are soft too and lower the frequency.",
            "The page gives no limit. The crane code or the buyer sets the lowest frequency that is accepted.",
        ),
        sources=(
            Source(
                title="Two masses on two springs",
                license_status="own_derivation",
                note="Equations of motion, with the mass of the girder reduced by the energy of its bent shape (17/35), derived for this page.",
            ),
        ),
        related=("mechanical/K-2501", "mechanical/K-3305"),
        formula=_formula,
    )
)
