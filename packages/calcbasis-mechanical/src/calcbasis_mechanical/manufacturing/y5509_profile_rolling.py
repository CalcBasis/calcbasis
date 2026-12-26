"""mechanical/Y-5509 — rolling a section to a ring: force and springback."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SECTION_BEND, scope_error

CALC_ID = "mechanical/Y-5509"


def _formula(v, ctx):
    moment = v["hardening_factor"] * v["yield_strength"] * v["plastic_modulus"] * 1000.0  # N·mm
    stiffness = 1000.0 * v["elastic_modulus"] * v["inertia"] * 1.0e4
    radius, span, edge = v["wanted_radius"], v["roll_span"], v["edge_distance"]
    if edge >= radius:
        raise scope_error(CALC_ID, "the section reaches the centre of the ring.", "Check radius and edge distance.")
    if stiffness / edge * (v["yield_strength"] / (1000.0 * v["elastic_modulus"])) > v["yield_strength"] * v[
        "plastic_modulus"
    ] * 1000.0 * (1.0 + 1e-6):
        raise scope_error(CALC_ID, "the elastic section modulus I/c is above the plastic one.", "Check Z, I and c.")
    loaded = 1.0 / (1.0 / radius + moment / stiffness)
    if span >= 2.0 * loaded:
        raise scope_error(CALC_ID, "the rolls stand too far apart for this radius.", "Move the outer rolls closer.")
    share = math.sqrt(1.0 - (span / (2.0 * loaded)) ** 2)
    strain = edge / loaded
    if strain < 3.0 * v["yield_strength"] / (1000.0 * v["elastic_modulus"]):
        ctx.warn(
            "partly_elastic", "The bend is so gentle that the core stays elastic: moment and springback are smaller."
        )
    out = {
        "moment": moment / 1.0e6,
        "middle_force": 4.0 * moment / span * share / 1000.0,
        "outer_force": 2.0 * moment / span / 1000.0,
        "loaded_radius": loaded,
        "roll_travel": loaded * (1.0 - share),
        "edge_strain": 100.0 * strain,
    }
    if v["speed"] is not None:
        out["power"] = moment / 1000.0 * v["speed"] / 60.0 / (loaded / 1000.0) / v["efficiency"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rolling a section to a ring: force and springback",
        version="1.0.0",
        summary="Bending moment, force on the middle roll, radius to roll under load for a wanted radius after springback, the edge strain and the drive power for angles, channels, beams and bars.",
        keywords=(
            "section bending",
            "profile rolling",
            "angle ring",
            "channel",
            "I-beam",
            "springback",
            "型材滚弯",
            "角钢圈",
            "槽钢",
            "工字钢",
            "滚弯力",
        ),
        inputs=(
            Param(
                "plastic_modulus",
                "Plastic section modulus about the axis of bending.",
                unit="cm**3",
                symbol="Z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inertia",
                "Second moment of area about the axis of bending.",
                unit="cm**4",
                symbol="I",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "edge_distance",
                "Largest distance from the neutral axis to an edge.",
                unit="mm",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="σ_y", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "hardening_factor",
                "Factor on the plastic moment for hardening.",
                symbol="k_h",
                required=False,
                default=1.0,
                default_reason="no hardening",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_radius",
                "Radius of the neutral axis wanted after rolling.",
                unit="mm",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roll_span",
                "Distance between the centres of the outer rolls.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Rolling speed, for the power.",
                unit="m/min",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency of the drive with rolling friction.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="no losses",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("moment", "Bending moment.", "kN*m", "M"),
            Output("middle_force", "Force on the middle roll in the last pass.", "kN", "F"),
            Output("outer_force", "Force on each outer roll.", "kN", "F_o"),
            Output("loaded_radius", "Radius to roll under load.", "mm", "R_l"),
            Output("roll_travel", "Travel of the middle roll from the straight bar.", "mm", "s"),
            Output("edge_strain", "Strain at the edge.", "percent", "ε_e"),
            Output("power", "Power to bend.", "kW", "P"),
        ),
        formulas=(
            "M = k_h·σ_y·Z",
            "1/R_l = 1/R + M/(E·I)",
            "s = R_l − √(R_l² − L²/4)",
            "F = 4·M/L·(1 − (L/(2·R_l))²)^(1/2), F_o = 2·M/L",
            "P = M·v/(R_l·η)",
        ),
        assumptions=(
            "The section is fully plastic under the middle roll and stays plane.",
            "The outer rolls press at right angles to the curved bar; the bar is a circle between the rolls.",
        ),
        limitations=(
            "Angles and channels bent about one leg twist and need guide rolls; flanges in compression may buckle and webs may crush.",
            "Several passes with small steps are usual; the last pass carries the full moment.",
        ),
        sources=(SECTION_BEND,),
        related=(
            "mechanical/Y-5501",
            "mechanical/Y-5502",
            "mechanical/Y-5506",
        ),
        formula=_formula,
    )
)
