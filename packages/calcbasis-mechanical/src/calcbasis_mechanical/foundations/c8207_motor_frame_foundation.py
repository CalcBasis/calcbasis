"""mechanical/C-8207 — Frame foundation of an electric motor: horizontal vibration (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, not_negative, positive, statics

CALC_ID = "mechanical/C-8207"
SCOPE = "Follows GB 50040-2020, 4.3.2 and 4.3.3, with a damping ratio of 1/16 as the formulas have it."


def _response(static: float, omega: float, natural: float) -> float:
    r = (omega / natural) ** 2
    return static / math.sqrt((1.0 - r) ** 2 + r / 64.0)


def _formula(v, ctx):
    e = 1000.0 * v["elastic_modulus"]
    frames = twist = 0.0
    for row in v["frames"]:
        high = row["column_height"]
        ratio = high * row["beam_inertia"] / (0.9 * row["column_spacing"] * row["column_inertia"])
        k = 12.0 * e * row["column_inertia"] / high**3 * (1.0 + 6.0 * ratio) / (2.0 + 3.0 * ratio)
        frames += k
        twist += k * row["distance"] ** 2
    total = 1.0 / (1.0 / v["sliding_stiffness"] + v["total_height"] ** 2 / v["rocking_stiffness"] + 1.0 / frames)
    mass = v["machine_mass"] + v["slab_mass"] + 0.3 * v["column_mass"]
    inertia = 0.1 * mass * v["slab_length"] ** 2
    omega = 2.0 * math.pi * v["speed"] / 60.0
    slide = math.sqrt(total / mass)
    force, arm = v["force"], v["control_distance"]
    move = _response(force / total, omega, slide)
    result = {"slab_displacement": 1e6 * move, "sliding_frequency": slide / (2.0 * math.pi)}
    turn = 0.0
    if twist > 0.0:
        rate = math.sqrt(twist / inertia)
        turn = _response(0.5 * force * arm / twist, omega, rate)
        result["twisting_frequency"] = rate / (2.0 * math.pi)
    elif arm > 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: all frames stand at the centre of the slab. They give no stiffness against twisting.",
            hint="Give distance for each frame, from its plane to the centre of gravity of the slab.",
        )
    size = 1e6 * (move + turn * arm)
    result |= {
        "displacement": size,
        "twist": turn,
        "total_stiffness": total,
        "frame_stiffness": frames,
        "twisting_stiffness": twist,
        "moving_mass": mass,
    }
    limit = v["allowed_displacement"]
    if limit is not None:
        use = 100.0 * size / limit
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("vibration_too_large", f"The vibration is {use:.4g} % of the limit.")
    if any(0.75 * omega < w < 1.25 * omega for w in (slide, math.sqrt(twist / inertia))):
        ctx.warn(
            "near_resonance",
            "A natural frequency lies within 25 % of the speed. Small errors in the stiffness then change the vibration a lot.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Frame foundation of an electric motor: horizontal vibration (GB 50040)",
        version="1.0.0",
        summary="Horizontal vibration at the edge of the top slab of a frame foundation that carries an electric motor, from sliding and twisting of the slab, with the stiffness of the frames and of the ground, to GB 50040-2020, 4.3.2 and 4.3.3.",
        keywords=(
            "大电机 框架基础 横向振动",
            "电机基础振多大",
            "big motor slab shakes sideways",
            "motor foundation",
            "frame foundation",
            "table-top foundation",
            "horizontal vibration",
            "twisting vibration",
            "frame stiffness",
            "natural frequency",
            "electric motor",
            "top slab",
            "电机基础",
            "框架式基础",
            "顶板水平振动",
            "横向水平刚度",
            "抗扭刚度",
            "固有频率",
            "电动机基础",
            "GB 50040",
        ),
        inputs=(
            positive(
                "force",
                "Horizontal exciting force of the motor on the top slab, in the direction that is checked.",
                "kN",
                "F_v",
            ),
            positive("speed", "Speed of the motor.", "rpm", "n"),
            Param(
                "frames",
                "One row for each frame that lies in the direction of the force.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param(
                        "beam_inertia",
                        "Second moment of area of the beam.",
                        unit="m**4",
                        symbol="I_b",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "column_inertia",
                        "Second moment of area of one column.",
                        unit="m**4",
                        symbol="I_c",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "column_height",
                        "Height of the columns to calculate with.",
                        unit="m",
                        symbol="h",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "column_spacing",
                        "Distance between the centres of the two columns.",
                        unit="m",
                        symbol="s",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "distance",
                        "Distance from the plane of the frame to the centre of gravity of the slab.",
                        unit="m",
                        symbol="l_0",
                        hard_min=0.0,
                    ),
                ),
            ),
            positive("elastic_modulus", "Elastic modulus of the concrete.", "MPa", "E_c"),
            positive(
                "sliding_stiffness",
                "Stiffness of the ground against sliding of the base slab, or of the piles.",
                "kN/m",
                "K_x",
            ),
            positive(
                "rocking_stiffness",
                "Stiffness of the ground against rocking of the base slab, or of the piles.",
                "kN*m",
                "K_φ",
            ),
            positive(
                "total_height", "Height from the underside of the base slab to the top of the top slab.", "m", "h_4"
            ),
            positive("machine_mass", "Mass of all machines on the slab.", "t", "m_m"),
            positive("slab_mass", "Mass of the top slab with its beams.", "t", "m_s"),
            not_negative("column_mass", "Mass of all columns. 0.3 times of it moves with the slab.", "t", "m_c"),
            positive("slab_length", "Size of the top slab at right angles to the force.", "m", "l_d"),
            not_negative(
                "control_distance",
                "Horizontal distance from the centre of gravity of the slab to the point that is checked, at right angles to the force.",
                "m",
                "l_ψ",
            ),
            positive("allowed_displacement", "Allowed vibration displacement.", "um", "[u]", False),
        ),
        outputs=(
            Output("displacement", "Vibration displacement at the checked point.", "um", "u"),
            Output("slab_displacement", "Vibration displacement of the centre of the slab.", "um", "u_x"),
            Output("twist", "Vibration angle of the slab.", "rad", "u_ψ"),
            Output("sliding_frequency", "Natural frequency of the sideways movement.", "Hz", "f_x"),
            Output("twisting_frequency", "Natural frequency of the twisting.", "Hz", "f_ψ"),
            Output("total_stiffness", "Sideways stiffness of frames and ground together.", "kN/m", "K_sx"),
            Output("frame_stiffness", "Sideways stiffness of all frames.", "kN/m", "ΣK_x"),
            Output("twisting_stiffness", "Stiffness of the frames against twisting.", "kN*m", "K_sψ"),
            Output("moving_mass", "Mass that moves with the slab.", "t", "m_e"),
            Output("utilization", "Displacement over the limit.", "percent", "r_u"),
        ),
        formulas=(
            "δ = h·I_b/(0.9·s·I_c)",
            "K_xj = 12·E_c·I_c/h³·(1 + 6·δ)/(2 + 3·δ)",
            "K_sx = 1/(1/K_x + h_4²/K_φ + 1/ΣK_xj), K_sψ = Σ K_xj·l_0²",
            "m_e = m_m + m_s + 0.3·m_c, J_w = 0.1·m_e·l_d²",
            "ω_x = √(K_sx/m_e), ω_ψ = √(K_sψ/J_w), ω = 2·π·n/60",
            "u_x = F_v/K_sx/√((1 − ω²/ω_x²)² + ω²/(64·ω_x²))",
            "u_ψ = F_v·l_ψ/(2·K_sψ)/√((1 − ω²/ω_ψ²)² + ω²/(64·ω_ψ²))",
            "u = u_x + u_ψ·l_ψ",
        ),
        assumptions=(
            "The top slab is stiff in its plane and all columns are fixed at the base slab.",
            "The standard prints I_b in the formula for K_sψ. The statics of a portal frame gives I_c, as in the formula for one frame, and I_c is used here.",
            "The standard says the moving mass is all machines, the top slab and 0.3 times the columns; its sentence can also be read with 0.3 for the slab. The slab moves in full, so its whole mass counts.",
        ),
        limitations=(
            SCOPE,
            "Run it once for each horizontal direction with the frames of that direction.",
            "The two displacements are added although they may not peak at the same time.",
            "Not for turbine foundations; see C-8203.",
            "The strength of beams and columns is not checked.",
        ),
        sources=(
            gb50040("4.3.2 and 4.3.3", "Vibration of the top slab."),
            statics,
        ),
        related=(
            "mechanical/C-8203",
            "mechanical/C-8206",
            "mechanical/C-8104",
        ),
        formula=_formula,
    )
)
