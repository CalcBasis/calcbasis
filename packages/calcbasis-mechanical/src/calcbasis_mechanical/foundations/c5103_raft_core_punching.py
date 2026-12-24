"""mechanical/C-5103 — Punching of a flat raft below a core (GB 50007)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import gb50007, gb55003, jgj6, positive, punching_depth_factor, zero
from ._raft_slab import depth_in_metres, inner_section, shear_share

CALC_ID = "mechanical/C-5103"
SCOPE = "Follows GB 50007-2011, 8.4.8, and JGJ 6-2011, 6.2.3."


def _formula(v, ctx):
    a, b = v["core_length"], v["core_width"]
    _, h0 = depth_in_metres(v, CALC_ID)
    load, p, moment = v["load"], v["net_pressure"], v["core_moment"]
    force = load - p * (a + 2.0 * h0) * (b + 2.0 * h0)
    if force <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the ground below the core carries the whole load.",
            hint="Check load and net_pressure. The core then does not punch through the raft.",
        )
    c1, c2 = a + h0, b + h0
    perimeter, inertia, reach = inner_section(c1, c2, h0)
    share = shear_share(c1, c2)
    turned = share * moment * reach / inertia
    depth = punching_depth_factor(v["height"])
    strength = 0.7 * depth * v["tensile_strength"] / 1.25
    stress = (force / (perimeter * h0) + turned) / 1000.0
    unit = 1000.0 * strength
    # load - p (a + 2 h)(b + 2 h) = unit * 2 (a + b + 2 h) h
    square, linear, rest = 4.0 * (p + unit), 2.0 * (a + b) * (p + unit), p * a * b - load
    needed = (math.sqrt(linear**2 - 4.0 * square * rest) - linear) / (2.0 * square) if rest < 0.0 else 0.0
    use = 100.0 * stress / strength
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "punching_exceeded",
            f"The shear stress uses {use:.4g} % of the strength. Make the raft thicker below the core.",
        )
    if v["height"] < 500.0:
        ctx.warn("raft_too_thin", "A flat raft must be at least 500 mm thick (8.4.7).")
    return {
        "utilization": use,
        "max_stress": stress,
        "strength": strength,
        "punching_force": force,
        "perimeter": perimeter,
        "stress_by_moment": turned / 1000.0,
        "shear_share": share,
        "needed_depth": 1000.0 * needed,
        "depth_factor": depth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a flat raft below a core (GB 50007)",
        version="1.0.0",
        summary="Punching of a flat raft around the core of a tall building, with the factor for its long critical section and the moment at the foot of the core, and the effective depth that the raft needs, to GB 50007-2011, 8.4.8.",
        keywords=(
            "core punching",
            "raft below a core",
            "shear wall core",
            "tall building raft",
            "punching shear",
            "内筒冲切",
            "核心筒",
            "筏板厚度",
            "框架-核心筒",
            "周长影响系数",
            "平板式筏基",
            "GB 50007",
        ),
        inputs=(
            positive("load", "Design axial load of the core.", "kN", "N"),
            positive(
                "net_pressure",
                "Net design pressure of the ground, without the weight of the raft and of the fill on it.",
                "kPa",
                "p_n",
            ),
            zero(
                "core_moment",
                "Design moment at the foot of the core, along its length.",
                "kN*m",
                "M",
                "the moment is left out",
            ),
            positive("core_length", "Outer length of the core, in the direction of the moment.", "m", "a_c"),
            positive("core_width", "Outer width of the core.", "m", "b_c"),
            positive("height", "Thickness of the raft.", "mm", "h"),
            positive("effective_depth", "Effective depth of the raft.", "mm", "h_0"),
            positive("tensile_strength", "Design tensile strength of the concrete (GB/T 50010).", "MPa", "f_t"),
        ),
        outputs=(
            Output("utilization", "Largest shear stress over the strength.", "percent", "η"),
            Output("max_stress", "Largest shear stress on the critical section.", "MPa", "τ_max"),
            Output("strength", "Stress that the concrete carries.", "MPa", "τ_R"),
            Output("punching_force", "Load of the core less the pressure of the ground inside the cone.", "kN", "F_l"),
            Output("perimeter", "Length of the critical section.", "m", "u_m"),
            Output("stress_by_moment", "Part of the stress from the moment.", "MPa", "τ_M"),
            Output("shear_share", "Part of the moment that shear carries.", "1", "α_s"),
            Output(
                "needed_depth",
                "Effective depth that the load needs without the moment, for the same β_hp.",
                "mm",
                "h_0n",
            ),
            Output("depth_factor", "Factor for thick rafts.", "1", "β_hp"),
        ),
        formulas=(
            "F_l = N − p_n·(a_c + 2·h_0)·(b_c + 2·h_0)",
            "c_1 = a_c + h_0, c_2 = b_c + h_0, u_m = 2·(c_1 + c_2)",
            "τ_max = F_l/(u_m·h_0) + α_s·M·c_1/(2·I_s)",
            "α_s = 1 − 1/(1 + 2/3·√(c_1/c_2))",
            "I_s = c_1·h_0³/6 + c_1³·h_0/6 + c_2·h_0·c_1²/2",
            "τ_R = 0.7·β_hp·f_t/1.25, η = τ_max/τ_R",
            "h_0n: N − p_n·(a_c + 2·h)·(b_c + 2·h) = 2·τ_R·(a_c + b_c + 2·h)·h",
        ),
        assumptions=(
            "The core is a closed rectangle that loads the raft along its whole outline.",
            "The pressure of the ground is even below the core.",
        ),
        limitations=(
            SCOPE,
            "Openings in the walls of the core at the level of the raft are not counted.",
            "Only for a core with raft all around it.",
            "The shear at the distance h_0 from the core needs its own check, see mechanical/C-5104.",
        ),
        sources=(
            gb50007(
                "8.4.8",
                "Punching around a core with the factor 1.25; Table 17 of the commentary gives thicknesses of built rafts.",
            ),
            jgj6("6.2.3", "The same rule."),
            gb55003("6.3.1", "A flat raft must resist punching."),
        ),
        related=(
            "mechanical/C-5102",
            "mechanical/C-5104",
            "mechanical/C-5106",
        ),
        formula=_formula,
    )
)
