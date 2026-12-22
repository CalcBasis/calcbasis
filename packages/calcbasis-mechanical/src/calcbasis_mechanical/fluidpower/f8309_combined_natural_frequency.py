"""mechanical/F-8309 — natural frequency of drive and structure together."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._dynamics import MASS
from ._oil import positive

CALC_ID = "mechanical/F-8309"

CHAIN = Source(
    title="CalcBasis derivation: load on a hydraulic spring that stands on an elastic frame",
    license_status="own_derivation",
    note="Two masses and two springs in a row, free vibration without damping.",
)


def _formula(v, ctx):
    mass, oil = v["mass"], 1e6 * v["hydraulic_stiffness"]
    attached = v["attachment_stiffness"]
    spring = oil if attached is None else 1.0 / (1.0 / oil + 1.0 / (1e6 * attached))
    alone = math.sqrt(oil / mass)
    if (v["frame_mass"] is None) != (v["frame_stiffness"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: frame_mass and frame_stiffness belong together.",
            hint="For a frame that is only elastic, add its stiffness to attachment_stiffness as springs in a row.",
        )
    out = {"hydraulic_frequency": alone / (2.0 * math.pi), "series_stiffness": spring / 1e6}
    if v["frame_mass"] is None:
        lowest = math.sqrt(spring / mass)
    else:
        frame, ground = v["frame_mass"], 1e6 * v["frame_stiffness"]
        half = (spring / mass + (spring + ground) / frame) / 2.0
        product = spring * ground / (mass * frame)
        high = half + math.sqrt(max(0.0, half**2 - product))
        lowest = math.sqrt(product / high)
        out["second_frequency"] = math.sqrt(high) / (2.0 * math.pi)
        out["frame_frequency"] = math.sqrt(ground / frame) / (2.0 * math.pi)
    out["natural_frequency"] = lowest / (2.0 * math.pi)
    out["frequency_share"] = lowest / alone
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Natural frequency of a hydraulic axis with an elastic frame and attachment",
        version="1.0.0",
        summary=(
            "Lowest natural frequency of a cylinder drive when not only the oil but also the attachment, the rod "
            "and the machine frame give, and how much of the frequency of the oil spring is left."
        ),
        keywords=(
            "combined natural frequency",
            "mechanical and hydraulic resonance",
            "machine frame stiffness servo",
            "elastic mounting cylinder",
            "two mass vibration axis",
            "综合固有频率",
            "机械固有频率",
            "机架刚度 伺服",
            "安装刚度",
            "两质量振动",
        ),
        inputs=(
            MASS,
            positive(
                "hydraulic_stiffness", "Stiffness of the oil in the cylinder, see mechanical/F-8301.", "kN/mm", "c_H"
            ),
            positive(
                "attachment_stiffness",
                "Stiffness of rod, eyes and brackets between frame and load, in a row.",
                "kN/mm",
                "c_A",
                required=False,
            ),
            positive("frame_mass", "Mass of the frame that moves along.", "kg", "m_F", required=False),
            positive(
                "frame_stiffness", "Stiffness of frame and foundation to the ground.", "kN/mm", "c_F", required=False
            ),
        ),
        outputs=(
            Output("natural_frequency", "Lowest natural frequency of the whole.", "Hz", "f_1"),
            Output("hydraulic_frequency", "Frequency with the oil spring alone.", "Hz", "f_H"),
            Output("frequency_share", "Lowest frequency over that of the oil alone.", "1", "x_f"),
            Output("second_frequency", "Second natural frequency, with a frame.", "Hz", "f_2"),
            Output("frame_frequency", "Frequency of the frame alone.", "Hz", "f_F"),
            Output("series_stiffness", "Stiffness of oil and attachment together.", "kN/mm", "c_1"),
        ),
        formulas=(
            "1/c_1 = 1/c_H + 1/c_A",
            "f_H = √(c_H/m)/(2·π), f_F = √(c_F/m_F)/(2·π)",
            "without a frame: f_1 = √(c_1/m)/(2·π)",
            "with a frame: ω⁴ − ω²·[c_1/m + (c_1 + c_F)/m_F] + c_1·c_F/(m·m_F) = 0",
            "f_1,2 = ω_1,2/(2·π), x_f = f_1/f_H",
        ),
        assumptions=(
            ("The cylinder pushes against the frame, and load and frame move along the same line."),
            ("No damping, and small movements."),
        ),
        limitations=(
            ("Take the stiffness of the oil at the worst position of the piston."),
            ("A soft frame also swings the position sensor: measure between the parts that matter."),
        ),
        sources=(CHAIN,),
        related=(
            "mechanical/F-8301",
            "mechanical/F-8303",
            "mechanical/F-8306",
            "mechanical/F-8308",
        ),
        formula=_formula,
    )
)
