"""mechanical/F-8301 — oil spring stiffness and natural frequency of a cylinder with a mass."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import MECHANICS
from ._dynamics import ESPOSITO_SERVO, HAWE_FREQUENCY, MASS, POWER_MOTION_SERVO, UFL_SERVO
from ._oil import oil_modulus, positive

CALC_ID = "mechanical/F-8301"


def _line(name: str, side: str, symbol: str) -> Param:
    return Param(
        name,
        f"Oil volume of the line between the valve and the {side}, with the dead volume of the cylinder.",
        unit="L",
        symbol=symbol,
        required=False,
        default=0.0,
        default_reason="valve on the cylinder, no dead volume",
        hard_min=0.0,
    )


def _formula(v, ctx):
    # SI: m, m², m³, Pa
    a1, a2 = v["piston_side_area"] / 1e4, v["rod_side_area"] / 1e4
    stroke = v["stroke"] / 1e3
    l1, l2 = v["piston_side_line_volume"] / 1e3, v["rod_side_line_volume"] / 1e3
    k = v["bulk_modulus"] * 1e6

    def stiffness(x: float) -> float:
        v1, v2 = l1 + a1 * x, l2 + a2 * (stroke - x)
        return k * ((a1**2 / v1 if v1 > 0.0 else math.inf) + (a2**2 / v2 if v2 > 0.0 else math.inf))

    # Softest where A1³/V1² = A2³/V2², kept inside the stroke.
    r1, r2 = a1**1.5, a2**1.5
    soft = (r1 * (l2 + a2 * stroke) - r2 * l1) / (r2 * a1 + r1 * a2)
    soft = min(max(soft, 0.0), stroke)
    lowest = stiffness(soft)
    mass = v["mass"]
    out = {
        "softest_position": 1000.0 * soft,
        "lowest_stiffness": lowest / 1e6,
        "lowest_frequency": math.sqrt(lowest / mass) / (2.0 * math.pi),
        "lowest_angular_frequency": math.sqrt(lowest / mass),
    }
    if v["position"] is not None:
        here = stiffness(v["position"] / 1e3)
        if math.isfinite(here):
            out["stiffness_at_position"] = here / 1e6
            out["frequency_at_position"] = math.sqrt(here / mass) / (2.0 * math.pi)
        else:
            ctx.warn(
                "no_oil_on_one_side",
                "At the end of the stroke one side holds no oil without a line volume, so its stiffness has no limit.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Natural frequency and stiffness of a hydraulic cylinder",
        version="1.0.0",
        summary=(
            "Stiffness of the two oil columns of a cylinder closed off by its valve, and the natural frequency with "
            "the mass it moves. It finds the position with the lowest frequency, for equal and for single-rod "
            "cylinders, with the volume of the lines. This frequency limits how fast a servo drive can be."
        ),
        keywords=(
            "hydraulic natural frequency",
            "natural frequency of a cylinder",
            "oil spring",
            "hydraulic stiffness",
            "servo cylinder",
            "resonance",
            "motion control",
            "液压固有频率",
            "油缸固有频率",
            "液压弹簧刚度",
            "油弹簧",
            "伺服油缸",
        ),
        inputs=(
            positive("piston_side_area", "Area of the piston side.", "cm**2", "A_1"),
            positive(
                "rod_side_area",
                "Area of the rod side (annulus); the same area for a cylinder with two rods.",
                "cm**2",
                "A_2",
            ),
            positive("stroke", "Whole stroke of the cylinder.", "mm", "H"),
            MASS,
            oil_modulus(
                "Effective bulk modulus of the oil with air and container; 1400 MPa is a common value for design."
            ),
            _line("piston_side_line_volume", "piston side", "V_L1"),
            _line("rod_side_line_volume", "rod side", "V_L2"),
            Param(
                "position",
                "Position of the piston from the retracted end, for the values there.",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
        ),
        checks=(
            Check(
                "position_in_stroke",
                "hard",
                "The position must lie within the stroke.",
                lambda v: v["position"] is None or v["position"] <= v["stroke"],
                hint="Measure the position from the retracted end.",
            ),
        ),
        outputs=(
            Output("lowest_frequency", "Lowest natural frequency over the stroke.", "Hz", "f_min"),
            Output("lowest_stiffness", "Stiffness of the oil at that position.", "kN/mm", "c_min"),
            Output("softest_position", "Position with the lowest frequency, from the retracted end.", "mm", "x_min"),
            Output("lowest_angular_frequency", "Lowest natural angular frequency.", "rad/s", "ω_min"),
            Output("frequency_at_position", "Natural frequency at the given position.", "Hz", "f"),
            Output("stiffness_at_position", "Stiffness at the given position.", "kN/mm", "c"),
        ),
        formulas=(
            "V_1 = V_L1 + A_1·x, V_2 = V_L2 + A_2·(H − x)",
            "c = K·(A_1²/V_1 + A_2²/V_2)",
            "x_min = [A_1^1.5·(V_L2 + A_2·H) − A_2^1.5·V_L1]/(A_2^1.5·A_1 + A_1^1.5·A_2), within the stroke",
            "ω = √(c/m), f = ω/(2π)",
        ),
        assumptions=(
            "The valve closes both sides without leakage; the mass is rigid and rigidly fastened to the rod.",
            "The effective bulk modulus is the same on both sides.",
        ),
        limitations=(
            "The frame, the rod and the mounting are elastic too and lower the frequency.",
            "The damping is not calculated; it is small in most cylinder drives.",
        ),
        sources=(MECHANICS, UFL_SERVO, HAWE_FREQUENCY, ESPOSITO_SERVO, POWER_MOTION_SERVO),
        related=("mechanical/F-1205", "mechanical/F-4403", "mechanical/F-8303", "mechanical/F-3001"),
        formula=_formula,
    )
)
