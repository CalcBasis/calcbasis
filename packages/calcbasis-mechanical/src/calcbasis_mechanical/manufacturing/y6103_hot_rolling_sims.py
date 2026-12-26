"""mechanical/Y-6103 — hot rolling force and torque with sticking friction (Sims)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DURHAM, STICKING_ROLL, scope_error

CALC_ID = "mechanical/Y-6103"


def _pass(v, radius):
    """Pressure factor, neutral angle and angle of contact for one radius of the arc."""
    thick, thin = v["entry_thickness"], v["exit_thickness"]
    slim = math.sqrt(radius / thin)
    arc = math.sqrt((thick - thin) / radius)
    turn = 0.5 * math.atan(slim * arc) - math.pi / 8.0 * math.log(thick / thin) / slim
    if turn <= 0.0:
        raise scope_error(CALC_ID, "there is no neutral point in the gap.", "Use larger rolls or a smaller reduction.")
    neutral = math.tan(turn) / slim
    middle = thin + radius * neutral**2
    ratio = math.sqrt(thin / (thick - thin))
    factor = (
        math.pi / 2.0 * ratio * math.atan(1.0 / ratio)
        - math.pi / 4.0
        - slim * ratio * math.log(middle / math.sqrt(thick * thin))
    )
    return factor, neutral, arc, middle


def _formula(v, ctx):
    draft = v["entry_thickness"] - v["exit_thickness"]
    if draft <= 0.0:
        raise scope_error(CALC_ID, "the strip does not get thinner.", "exit_thickness must be below entry_thickness.")
    strong = 2.0 / math.sqrt(3.0) * v["flow_stress"]
    soft = 16.0 * (1.0 - v["roll_poisson"] ** 2) / (math.pi * v["roll_modulus"] * 1000.0 * draft)

    def line(radius):
        return strong * math.sqrt(radius * draft) * _pass(v, radius)[0]

    radius = v["roll_radius"]
    for _ in range(200):
        fresh = v["roll_radius"] * (1.0 + soft * line(radius))
        if fresh > 5.0 * v["roll_radius"]:
            raise scope_error(CALC_ID, "the rolls flatten without end.", "Take a larger reduction or smaller rolls.")
        done = abs(fresh - radius) < 1.0e-13 * radius
        radius = fresh
        if done:
            break
    factor, neutral, arc, middle = _pass(v, radius)
    length = math.sqrt(radius * draft)
    force = strong * v["width"] * length * factor / 1000.0
    torque = strong * v["width"] * v["roll_radius"] * radius * (arc - 2.0 * neutral) / 1.0e6
    out = {
        "roll_force": force,
        "pressure_factor": factor,
        "mean_pressure": strong * factor,
        "flattened_radius": radius,
        "contact_length": length,
        "neutral_thickness": middle,
        "torque": torque,
        "lever_ratio": torque * 1000.0 / (2.0 * force * length),
    }
    if v["roll_speed"] is not None:
        out["power"] = torque * v["roll_speed"] / v["roll_radius"] * 1.0e6 / 1000.0
    if v["width"] < 5.0 * v["entry_thickness"]:
        ctx.warn("narrow", "The strip is narrow and will spread; the force is then lower than given here.")
    if 2.0 * length < v["entry_thickness"] + v["exit_thickness"]:
        ctx.warn("thick_slab", "The arc is shorter than the mean thickness: the slice method gives too low a force.")
    if arc > 0.5:
        ctx.warn("steep_bite", "The angle of contact is above 0.5 rad; the small angles of the method no longer hold.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hot rolling force and torque with sticking friction (Sims)",
        version="1.0.0",
        summary="Roll force, neutral point, torque and power of a hot rolling pass in which the metal sticks to the rolls, with the flattening of the rolls.",
        keywords=(
            "hot rolling",
            "roll force",
            "Sims",
            "sticking friction",
            "roll torque",
            "neutral point",
            "热轧",
            "轧制力",
            "轧制力矩",
            "粘着摩擦",
            "中性点",
        ),
        inputs=(
            Param(
                "entry_thickness",
                "Thickness before the pass.",
                unit="mm",
                symbol="h_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exit_thickness",
                "Thickness after the pass.",
                unit="mm",
                symbol="h_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("width", "Width of the strip.", unit="mm", symbol="w", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "roll_radius", "Radius of the work rolls.", unit="mm", symbol="R", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "flow_stress",
                "Mean flow stress in uniaxial compression.",
                unit="MPa",
                symbol="σ_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roll_modulus",
                "Elastic modulus of the rolls.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel rolls",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roll_poisson",
                "Poisson's ratio of the rolls.",
                symbol="ν",
                required=False,
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "roll_speed",
                "Speed of the roll surface.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("roll_force", "Force between the rolls.", "kN", "F"),
            Output("pressure_factor", "Mean pressure over the constrained flow stress.", "1", "Q_p"),
            Output("mean_pressure", "Mean pressure on the arc of contact.", "MPa", "p_m"),
            Output("flattened_radius", "Radius of the flattened roll.", "mm", "R'"),
            Output("contact_length", "Length of the arc of contact.", "mm", "l"),
            Output("neutral_thickness", "Thickness at the neutral point.", "mm", "h_n"),
            Output("torque", "Torque on both rolls together.", "kN*m", "M"),
            Output("lever_ratio", "Lever of the force over the length of contact.", "1", "a_l"),
            Output("power", "Power of the pass.", "kW", "P"),
        ),
        formulas=(
            "R' = R·(1 + 16·(1 − ν²)·F/(π·E·w·(h_1 − h_2)))",
            "2·k·atan(k·φ_n) = k·atan(k·α) − (π/4)·ln(h_1/h_2), k = √(R'/h_2)",
            "Q_p = (π/2)·√((1 − r)/r)·atan(√(r/(1 − r))) − π/4 − √((1 − r)/r)·k·ln(h_n/√(h_1·h_2))",
            "F = (2/√3)·σ_f·w·√(R'·(h_1 − h_2))·Q_p",
            "M = (2/√3)·σ_f·w·R·R'·(α − 2·φ_n)",
        ),
        assumptions=(
            "The metal sticks to the rolls over the whole arc, so the shear stress there equals the shear strength.",
            "The strip does not spread, and the flow stress is the mean over the pass.",
            "No tension acts on the strip.",
        ),
        limitations=(
            "For cold rolling with sliding friction use mechanical/Y-6102.",
            "Thick slabs with a short arc need a further factor for uneven deformation.",
        ),
        sources=(
            STICKING_ROLL,
            DURHAM,
        ),
        related=(
            "mechanical/Y-6101",
            "mechanical/Y-6102",
            "mechanical/Y-6108",
            "mechanical/Y-6011",
        ),
        formula=_formula,
    )
)
