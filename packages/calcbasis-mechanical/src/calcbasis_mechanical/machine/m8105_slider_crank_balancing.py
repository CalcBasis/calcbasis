"""mechanical/M-8105 — inertia forces of a slider crank and balancing with a counterweight."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._drive import positive
from ._linkage import OFFSET, RADIUS, ROD, SLIDER_ANGLE, SLIDER_CRANK, dead_centres, slider
from ._motion import RPM

CALC_ID = "mechanical/M-8105"


def _formula(v, ctx):
    r, rod, offset, phi = v["crank_radius"], v["rod_length"], v["offset"], math.radians(v["crank_angle"])
    dead_centres(CALC_ID, r, rod, offset)
    share = v["rod_centre"] / rod if v["rod_centre"] is not None else 1.0 / 3.0
    moving = v["slider_mass"] + v["rod_mass"] * share
    turning = v["rod_mass"] * (1.0 - share) + v["crank_mass"]
    omega = v["speed"] * RPM
    _, dx, ddx, _ = slider(r, rod, offset, phi)
    pull = r * omega**2 / 1000.0
    ratio = r / rod
    along = -moving * ddx * omega**2 / 1000.0
    weight = turning + v["balanced_share"] * moving
    result = {
        "oscillating_mass": moving,
        "rotating_mass": turning,
        "inertia_force": along,
        "inertia_torque": along * dx / 1000.0 + 0.0,
        "first_order_force": moving * pull,
        "rotating_force": turning * pull,
        "counterweight_moment": weight * r / 1000.0,
        "remaining_along": along + turning * pull * math.cos(phi) - weight * pull * math.cos(phi),
        "remaining_across": (turning - weight) * pull * math.sin(phi) + 0.0,
        "first_order_along": abs(1.0 - v["balanced_share"]) * moving * pull,
        "first_order_across": v["balanced_share"] * moving * pull,
    }
    if offset == 0.0:
        result["second_order_force"] = moving * pull * _second(ratio)
    if v["counterweight_radius"] is not None:
        result["counterweight"] = weight * r / v["counterweight_radius"]
    return result


def _second(ratio: float) -> float:
    """Second harmonic of the slider acceleration over r·ω², by the trapezoidal rule over one turn."""
    count = 720
    total = 0.0
    for k in range(count):
        angle = 2.0 * math.pi * k / count
        total += slider(ratio, 1.0, 0.0, angle)[2] * math.cos(2.0 * angle)
    return -2.0 * total / count / ratio


register(
    Calculation(
        id=CALC_ID,
        name="Slider crank: inertia forces and balancing",
        version="1.0.0",
        summary=(
            "Inertia force and torque of slider and rod, first and second order, and the counterweight for the rotating and a share "
            "of the oscillating mass."
        ),
        keywords=(
            "slider crank balancing",
            "inertia force piston",
            "counterweight crank",
            "second order inertia force",
            "shaking force",
            "曲柄滑块惯性力",
            "曲柄平衡",
            "平衡重",
            "二阶惯性力",
        ),
        inputs=(
            RADIUS,
            ROD,
            OFFSET,
            SLIDER_ANGLE,
            positive("speed", "Speed of the crank.", "rpm", "n"),
            positive("slider_mass", "Mass of the slider with its pin.", "kg", "m_K"),
            Param(
                "rod_mass",
                "Mass of the connecting rod.",
                unit="kg",
                symbol="m_S",
                default=0.0,
                default_reason="mass of the rod not counted",
                hard_min=0.0,
            ),
            Param(
                "rod_centre",
                "Distance of the centre of mass of the rod from the crank pin. Left out, a third of the rod length is used.",
                unit="mm",
                symbol="l_S",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "crank_mass",
                "Mass of crank pin and webs, reduced to the crank radius, without the counterweight.",
                unit="kg",
                symbol="m_C",
                default=0.0,
                default_reason="crank balanced in itself",
                hard_min=0.0,
            ),
            Param(
                "balanced_share",
                "Share of the oscillating mass that the counterweight takes over, 0 to 1.",
                symbol="k",
                default=0.5,
                default_reason="half of it, which gives the smallest first-order force with one crank",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "counterweight_radius",
                "Distance of the centre of mass of the counterweight from the shaft.",
                "mm",
                "r_G",
                required=False,
            ),
        ),
        outputs=(
            Output("oscillating_mass", "Mass that moves with the slider.", "kg", "m_o"),
            Output("rotating_mass", "Mass that turns with the crank pin.", "kg", "m_r"),
            Output("inertia_force", "Inertia force of the oscillating mass here, positive outwards.", "N", "F_o"),
            Output(
                "inertia_torque",
                "Torque of this force on the crank, positive in the direction of turning.",
                "N*m",
                "T_o",
            ),
            Output("first_order_force", "Amplitude of the first-order force m_o·r·ω².", "N", "F_1"),
            Output("second_order_force", "Amplitude at twice the speed (without offset).", "N", "F_2"),
            Output("rotating_force", "Force of the rotating mass.", "N", "F_r"),
            Output("counterweight_moment", "Mass times radius of the counterweight.", "kg*m", "U_G"),
            Output("counterweight", "Mass of the counterweight at the given radius.", "kg", "m_G"),
            Output("remaining_along", "Force on the frame along the slider line here.", "N", "F_x"),
            Output("remaining_across", "Force on the frame across the slider line here.", "N", "F_y"),
            Output("first_order_along", "Amplitude of the first order left along the slider line.", "N", "F_1x"),
            Output("first_order_across", "Amplitude of the first order added across it.", "N", "F_1y"),
        ),
        formulas=(
            "m_o = m_K + m_S·l_S/l, m_r = m_S·(1 − l_S/l) + m_C",
            "F_o = −m_o·x''·ω², T_o = F_o·x', with x', x'' as in M-8104, ω = π·n/30",
            "F_1 = m_o·r·ω², F_r = m_r·r·ω²",
            "F_2 = m_o·r·ω²·(λ + λ³/4 + 15·λ⁵/128 + …), λ = r/l",
            "U_G = (m_r + k·m_o)·r, m_G = U_G/r_G",
            "F_x = F_o − k·m_o·r·ω²·cos φ, F_y = −k·m_o·r·ω²·sin φ",
            "F_1x = (1 − k)·m_o·r·ω², F_1y = k·m_o·r·ω²",
        ),
        assumptions=(
            "The rod is replaced by two masses at its pins. The small extra torque from its real moment of inertia is left out.",
            "One cylinder; the counterweight sits opposite the crank pin.",
        ),
        limitations=(
            "A counterweight cannot remove the second-order force.",
            "Forces of several cranks on one shaft have to be added with their angles.",
        ),
        sources=(SLIDER_CRANK,),
        related=("mechanical/M-8104", "mechanical/M-7309", "mechanical/M-2116"),
        formula=_formula,
    )
)
