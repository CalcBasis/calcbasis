"""mechanical/M-1319 — impact factor of a falling or moving mass."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import GRAVITY, exactly_one, positive
from ._strength import need, optional

CALC_ID = "mechanical/M-1319"
SHARE = {"none": 0.0, "bar_end": 1.0 / 3.0, "beam_middle": 17.0 / 35.0, "cantilever_end": 33.0 / 140.0}
ENERGY = Source(
    title="Impact on an elastic part by energy balance",
    license_status="own_derivation",
    note="The mass and the struck part move on together after the hit; the share of the mass of the struck part follows from "
    "its static deflection curve: 1/3 for the end of a bar, 17/35 for the middle of a beam on two supports, 33/140 for "
    "the end of a cantilever. The kinetic energy and the work of the weight become elastic energy.",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "stiffness", "static_deflection")
    weight = v["mass"] * GRAVITY
    stiffness = v["stiffness"] * 1e6 if given == "stiffness" else weight / (v["static_deflection"] / 1e3)
    static = weight / stiffness
    share = SHARE[v["struck_part"]] * (v["part_mass"] or 0.0) / v["mass"]
    if v["struck_part"] != "none":
        need(CALC_ID, v, "a struck part with mass", "part_mass")
    if v["impact"] == "falling":
        need(CALC_ID, v, "a falling mass", "drop_height")
        height = v["drop_height"] / 1e3
        speed = math.sqrt(2.0 * GRAVITY * height)
        factor = 1.0 + math.sqrt(1.0 + 2.0 * height / (static * (1.0 + share)))
    else:
        need(CALC_ID, v, "a horizontal impact", "speed")
        speed = v["speed"]
        factor = speed / math.sqrt(GRAVITY * static * (1.0 + share))
    out = {
        "impact_factor": factor,
        "impact_force": factor * weight / 1e3,
        "deflection": factor * static * 1e3,
        "static_deflection_result": static * 1e3,
        "impact_speed": speed,
        "kinetic_energy": v["mass"] * speed**2 / 2.0,
        "energy_share": 100.0 / (1.0 + share),
    }
    if v["static_stress"] is not None:
        out["impact_stress"] = factor * v["static_stress"]
        if v["yield_strength"] is not None:
            out["utilization"] = out["impact_stress"] / v["yield_strength"]
            if out["utilization"] > 1.0 + 1e-9:
                ctx.warn(
                    "part_yields", "The stress is above the yield strength; the part deforms and the force stays lower."
                )
    elif v["yield_strength"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: yield_strength is given without the static stress.",
            hint="Give static_stress, the stress that the weight of the mass causes when it rests on the part.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Impact factor of a falling or moving mass",
        version="1.0.0",
        summary="Peak force, deflection and stress when a mass falls or runs onto an elastic part, from the static deflection, with "
        "the mass of the struck part.",
        keywords=(
            "impact factor",
            "falling weight",
            "drop load",
            "suddenly applied load",
            "shock load deflection",
            "冲击系数",
            "动荷系数",
            "落重冲击",
            "突加载荷",
        ),
        inputs=(
            Param(
                "impact",
                "Mass that falls onto the part, or that hits it sideways.",
                kind="choice",
                choices=("falling", "horizontal"),
                default="falling",
                default_reason="the most common case",
            ),
            positive("mass", "Mass that hits the part.", "kg", "m"),
            Param(
                "drop_height",
                "Height of fall down to the part; 0 is a load that is put on suddenly.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
            ),
            optional("speed", "Speed of a mass that hits sideways.", "m/s", "v"),
            optional("stiffness", "Stiffness of the part at the place of the hit.", "kN/mm", "k"),
            optional(
                "static_deflection",
                "Deflection of the part under the weight of the mass, in place of the stiffness.",
                "mm",
                "δ_s",
            ),
            Param(
                "struck_part",
                "Kind of the struck part, if its own mass counts.",
                kind="choice",
                choices=("none", "bar_end", "beam_middle", "cantilever_end"),
                default="none",
                default_reason="the mass of the part is left out, on the safe side",
            ),
            optional("part_mass", "Mass of the struck part.", "kg", "m_p"),
            optional("static_stress", "Stress in the part under the weight of the mass at rest.", "MPa", "σ_s"),
            optional("yield_strength", "Yield strength of the part.", "MPa", "R_e"),
        ),
        outputs=(
            Output("impact_factor", "Peak force over weight.", "1", "K_d"),
            Output("impact_force", "Peak force on the part.", "kN", "F_d"),
            Output("deflection", "Largest deflection.", "mm", "δ_d"),
            Output("impact_stress", "Peak stress.", "MPa", "σ_d"),
            Output("utilization", "Peak stress over yield strength.", "1", "u"),
            Output("static_deflection_result", "Deflection under the weight at rest.", "mm", "δ_0"),
            Output("impact_speed", "Speed at the hit.", "m/s", "v_0"),
            Output("kinetic_energy", "Kinetic energy at the hit.", "J", "W"),
            Output("energy_share", "Kinetic energy left after the hit.", "percent", "η"),
        ),
        formulas=(
            "δ_0 = m·g/k, g = 9.80665 m/s²",
            "falling: K_d = 1 + √(1 + 2·h/(δ_0·(1 + α)))",
            "horizontal: K_d = v/√(g·δ_0·(1 + α))",
            "α = ξ·m_p/m, η = 1/(1 + α)",
            "ξ = 1/3 (bar end), 17/35 (beam middle), 33/140 (cantilever end)",
            "F_d = K_d·m·g, δ_d = K_d·δ_0, σ_d = K_d·σ_s",
        ),
        assumptions=(
            "The part stays elastic and the mass is rigid; the two stay together after the hit.",
            "The part bends in the same shape as under a static load.",
            "No energy is lost at the place of the hit or in the supports.",
        ),
        limitations=(
            "Very stiff parts give huge factors; then the contact spot and the supports give way first and the force is lower.",
            "Stress waves in long bars and repeated hits are not covered.",
        ),
        sources=(ENERGY,),
        related=("mechanical/M-5606", "mechanical/M-1113"),
        formula=_formula,
    )
)
