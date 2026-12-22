"""mechanical/F-4503 — pressure lost in drilled passages of a manifold."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import MECHANICS
from ._lines import IOWA_BLASIUS, KINEMATIC_VISCOSITY, line_loss
from ._oil import positive

BYU_MITRE = Source(
    title="Lecture 18, minor losses (ChE 374)",
    publisher="Brigham Young University",
    license_status="method_cited",
    url="https://ignite.byu.edu/cbe374/lectures/Lecture_18_notes.pdf",
    note="Read for the loss coefficient 1.1 of a 90° mitre bend, a turn with sharp corners.",
)
MANIFOLD_ELBOWS = Source(
    title="Study of pressure losses in the elbows of hydraulic manifolds",
    publisher="Energies 10 (2017) 310",
    license_status="method_cited",
    year=2017,
    url="https://core.ac.uk/download/84494482.pdf",
    note="Read for the finding that two turns stop to influence each other at a distance of about 13 bores, and for the "
    "range of the tests, Re from about 300 to 5000. It prints no coefficients.",
)

CALC_ID = "mechanical/F-4503"


def _formula(v, ctx):
    turns = v["turns"] * v["turn_k"]
    inner = {**v, "fittings_k": turns + v["other_k"]}
    loss = line_loss(inner, ctx)
    total = loss["friction"] + loss["fittings"]
    out = {
        "velocity": loss["velocity"],
        "reynolds_number": loss["reynolds_number"],
        "drilling_loss": loss["friction"],
        "turn_loss": turns * loss["dynamic"],
        "total_loss": total,
        "power_loss": total * v["flow"] / 600.0,
    }
    if loss["reynolds_number"] < 300.0 and turns > 0.0:
        ctx.warn("thick_oil_turns", "Below a Reynolds number of about 300 a turn loses more than its coefficient says.")
    if v["allowed_velocity"] is not None:
        out["least_bore"] = v["bore"] * math.sqrt(loss["velocity"] / v["allowed_velocity"])
        if loss["velocity"] > v["allowed_velocity"] * (1.0 + 1e-9):
            ctx.warn("passage_too_narrow", "The oil runs faster than allowed: drill a larger passage.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic manifold: velocity and loss in drilled passages",
        version="1.0.0",
        summary=(
            "Velocity of the oil and pressure lost in the drilled passages of a hydraulic manifold block, with "
            "the sharp turns where two holes meet, and the smallest bore for a given velocity."
        ),
        keywords=(
            "hydraulic manifold passage loss",
            "manifold block passage size",
            "cross drilled passages loss",
            "integrated circuit block velocity",
            "sharp turn in manifold oil",
            "集成块 孔道 流速",
            "油路块 孔径",
            "集成块 压力损失",
            "阀块 直角 孔道",
            "油路块 流道 设计",
        ),
        inputs=(
            positive("flow", "Flow in the passage.", "L/min", "Q"),
            positive("bore", "Diameter of the drilled holes.", "mm", "d"),
            Param("length", "Length of the passage along its middle line.", unit="m", symbol="L", hard_min=0.0),
            Param(
                "turns",
                "Turns by 90° where two holes meet.",
                symbol="n",
                required=False,
                default=1,
                default_reason="one turn",
                whole=True,
                hard_min=0,
            ),
            positive(
                "turn_k",
                "Loss coefficient of one turn.",
                "1",
                "K_b",
                required=False,
                default=1.1,
                default_reason="mitre bend with sharp corners",
            ),
            Param(
                "other_k",
                "Loss coefficients of other parts, such as entry and exit.",
                symbol="ΣK",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            KINEMATIC_VISCOSITY,
            positive("allowed_velocity", "Highest velocity you accept.", "m/s", "v_a", required=False),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("velocity", "Velocity of the oil.", "m/s", "v"),
            Output("reynolds_number", "Reynolds number.", "1", "Re"),
            Output("total_loss", "Pressure lost in the passage.", "bar", "Δp"),
            Output("drilling_loss", "Part of the straight holes.", "bar", "Δp_L"),
            Output("turn_loss", "Part of the turns.", "bar", "Δp_b"),
            Output("power_loss", "Power turned into heat.", "kW", "P"),
            Output("least_bore", "Smallest bore for the accepted velocity.", "mm", "d_min"),
        ),
        formulas=(
            "v = 4·Q/(π·d²), Re = v·d/ν",
            "f = 64/Re for Re ≤ 2300, f = 0.316/Re^0.25 above",
            "Δp_L = f·L/d·ρ·v²/2, Δp_b = n·K_b·ρ·v²/2",
            "Δp = Δp_L + Δp_b + ΣK·ρ·v²/2, P = Δp·Q",
            "d_min = d·√(v/v_a)",
        ),
        assumptions=(
            (
                "The holes have one diameter. Turns closer than about 13 bores influence each other; their "
                "coefficients are still added."
            ),
        ),
        limitations=(
            (
                "The coefficient of a turn holds for turbulent flow; the drilled pocket behind the corner and "
                "holes that miss each other raise it."
            ),
            ("The strength of the walls between the holes is not checked."),
        ),
        sources=(
            BYU_MITRE,
            MANIFOLD_ELBOWS,
            IOWA_BLASIUS,
            MECHANICS,
        ),
        related=(
            "mechanical/F-5003",
            "mechanical/F-5002",
            "mechanical/F-4501",
        ),
        formula=_formula,
    )
)
