"""mechanical/C-3101 — Immediate settlement of a loaded area on elastic ground (IS 8009)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import is8009, positive
from ._ground import need

CALC_ID = "mechanical/C-3101"
RIGIDITY = 0.8  # IS 8009 (Part 1), 9.5.2


def _formula(v, ctx):
    b = v["width"]
    if v["shape"] == "circle":
        centre, edge, mean = 1.0, 2.0 / math.pi, 8.0 / (3.0 * math.pi)
    else:
        length = need(v["length"], "length", CALC_ID, "Give the second side of the rectangle.")
        b, length = min(b, length), max(b, length)
        m = length / b
        root = math.sqrt(1.0 + m * m)
        edge = (m * math.asinh(1.0 / m) + math.asinh(m)) / math.pi
        centre = 2.0 * edge
        mean = centre + 2.0 * (1.0 + m**3 - root**3) / (3.0 * math.pi * m)
    unit = v["pressure"] * b * (1.0 - v["poisson_ratio"] ** 2) / v["modulus"] * v["depth_factor"]
    return {
        "centre_settlement": unit * centre,
        "corner_settlement": unit * edge,
        "mean_settlement": unit * mean,
        "rigid_settlement": RIGIDITY * unit * centre,
        "centre_factor": centre,
        "corner_factor": edge,
        "mean_factor": mean,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Immediate settlement of a loaded area on elastic ground (IS 8009)",
        version="1.0.0",
        summary="Settlement of a flexible and of a rigid footing on deep uniform ground from the elastic modulus, at the centre, the corner and on average, to IS 8009 (Part 1), 9.2.3.2 and 9.5.",
        keywords=(
            "immediate settlement",
            "elastic settlement",
            "influence factor",
            "rigid footing",
            "即时沉降",
            "弹性沉降",
            "沉降影响系数",
            "刚性基础",
            "IS 8009",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the loaded area.",
                kind="choice",
                choices=("rectangle", "circle"),
                default="rectangle",
                default_reason="the usual footing",
            ),
            positive("pressure", "Pressure that the load adds at the base.", "kPa", "p"),
            positive("width", "Side of the base, or the diameter of the circle.", "m", "B"),
            positive("length", "Other side of the base. Not used for a circle.", "m", "L", False),
            positive("modulus", "Elastic modulus of the soil. For clay from undrained tests.", "MPa", "E"),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the soil.",
                unit="1",
                symbol="ν",
                default=0.5,
                default_reason="IS 8009 (Part 1), 9.2.3.2, for clay that keeps its volume",
                hard_min=0.0,
                hard_max=0.5,
            ),
            positive(
                "depth_factor",
                "Factor for a base below the ground, from Fig. 12 of IS 8009.",
                "1",
                "D_f",
                False,
                default=1.0,
                default_reason="base at the surface, on the safe side",
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("centre_settlement", "Settlement of the centre, flexible base.", "mm", "S_c"),
            Output("corner_settlement", "Settlement of a corner, or of the edge of a circle.", "mm", "S_k"),
            Output("mean_settlement", "Mean settlement, flexible base.", "mm", "S_m"),
            Output("rigid_settlement", "Settlement of a rigid base.", "mm", "S_r"),
            Output("centre_factor", "Influence factor of the centre.", "1", "I_c"),
            Output("corner_factor", "Influence factor of the corner or edge.", "1", "I_k"),
            Output("mean_factor", "Influence factor of the mean.", "1", "I_m"),
        ),
        formulas=(
            "S = p·B·(1 − ν²)/E·I·D_f, B the shorter side",
            "m = L/B: I_k = [m·asinh(1/m) + asinh(m)]/π, I_c = 2·I_k",
            "I_m = I_c + 2·[1 + m³ − (1 + m²)^(3/2)]/(3π·m)",
            "circle: I_c = 1, I_k = 2/π, I_m = 8/(3π)",
            "S_r = 0.8·S_c",
        ),
        assumptions=(
            "The ground is elastic and uniform down to a great depth.",
            "The rigidity factor of 0.8 is that of IS 8009.",
        ),
        limitations=(
            SCOPE,
            "A firm layer closer than about two widths makes the settlement smaller; the result is then too large.",
            "Clay goes on settling while water leaves it. Add the consolidation from mechanical/C-3105.",
        ),
        sources=(
            is8009(
                "9.2.3.2, Table 2, and 9.5.2",
                "Formula, influence factors and rigidity factor. The factors here come from the exact integrals and agree with Table 2.",
            ),
        ),
        related=(
            "mechanical/C-3102",
            "mechanical/C-3105",
            "mechanical/C-3001",
        ),
        formula=_formula,
    )
)
