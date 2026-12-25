"""mechanical/C-8502 — Inertia block on springs: mass, stiffness and static deflection."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import is13301, positive, zero

CALC_ID = "mechanical/C-8502"
SCOPE = "Dynamics of one mass on springs, with the tuning rule of IS 13301:1992. Not tied to another code."
GRAVITY = 9.80665


def _formula(v, ctx):
    omega = v["speed"] * 2.0 * math.pi / 60.0
    ratio, zeta = v["frequency_ratio"], v["damping_ratio"]
    if ratio <= math.sqrt(2.0):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: springs isolate only when the machine runs above 1.414 times the natural frequency.",
            hint="IS 13301 asks for a frequency ratio of at least 2.5.",
        )
    if ratio < 2.5 * (1.0 - 1e-9):
        ctx.warn(
            "weak_isolation",
            "IS 13301 prefers a natural frequency below 0.4 of the operating one, which is a frequency ratio of 2.5 or more.",
        )
    force, machine = v["dynamic_force"], v["machine_mass"]
    bottom = math.hypot(1.0 - ratio**2, 2.0 * zeta * ratio)
    needed = 1000.0 * force * ratio**2 / (bottom * v["allowed_amplitude"] * 1e-6 * omega**2) / 1000.0
    block = max(needed - machine, v["least_mass_ratio"] * machine)
    if v["block_mass"] is not None:
        block = v["block_mass"]
    total = machine + block
    natural = omega / ratio
    stiffness = total * natural**2
    amplitude = 1e6 * force * ratio**2 / (bottom * total * omega**2)
    passed = math.sqrt(1.0 + (2.0 * zeta * ratio) ** 2) / bottom
    if amplitude > v["allowed_amplitude"] * (1.0 + 1e-9):
        ctx.warn(
            "vibration_too_large",
            f"The block moves {amplitude:.4g} µm and may move {v['allowed_amplitude']:.4g} µm. Make it heavier.",
        )
    return {
        "block_mass_needed": max(needed - machine, 0.0),
        "block_mass_used": block,
        "block_volume": block / v["concrete_density"],
        "mass_ratio": block / machine,
        "natural_frequency": natural / (2.0 * math.pi),
        "static_deflection": 1000.0 * GRAVITY / natural**2,
        "total_stiffness": stiffness,
        "spring_stiffness": stiffness / v["spring_count"],
        "spring_load": total * GRAVITY / v["spring_count"],
        "amplitude": amplitude,
        "transmissibility": passed,
        "transmitted_force": passed * force,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Inertia block on springs: mass, stiffness and static deflection",
        version="1.0.0",
        summary="Mass of the concrete block below a machine on springs that keeps the vibration small, with the stiffness and the static deflection of the springs, by the rules of IS 13301.",
        keywords=(
            "inertia block",
            "inertia base",
            "spring isolated foundation",
            "vibration isolation",
            "static deflection",
            "isolator stiffness",
            "fan on springs",
            "隔振基础",
            "惯性块",
            "惰性块",
            "弹簧隔振",
            "静变形",
            "隔振器刚度",
            "台座质量",
            "IS 13301",
        ),
        inputs=(
            positive("machine_mass", "Mass of the machine with its motor and steel frame.", "t", "m_m"),
            positive("speed", "Speed of the machine, the slowest one in service.", "rpm", "n"),
            positive(
                "dynamic_force", "Largest unbalanced force of the machine at this speed, from the maker.", "kN", "F_0"
            ),
            positive(
                "allowed_amplitude", "Largest movement that the machine may make from its rest position.", "um", "A_0"
            ),
            Param(
                "frequency_ratio",
                "Operating frequency over the natural frequency on the springs.",
                unit="1",
                symbol="r",
                default=2.5,
                default_reason="the lower limit that IS 13301 prefers",
                hard_min=1.0,
                hard_max=30.0,
            ),
            Param(
                "damping_ratio",
                "Damping ratio of the springs.",
                unit="1",
                symbol="ζ",
                default=0.0,
                default_reason="steel springs have 0.5 % or less",
                hard_min=0.0,
                hard_max=0.99,
            ),
            zero(
                "least_mass_ratio",
                "Least mass of the block over the mass of the machine, when a maker or a client asks for one.",
                "1",
                "κ",
                "no rule of thumb is applied",
            ),
            positive(
                "block_mass",
                "Mass of the block that will be built. The results then belong to this block.",
                "t",
                "m_b",
                False,
            ),
            positive(
                "concrete_density",
                "Density of the block.",
                "t/m**3",
                "ρ_c",
                default=2.5,
                default_reason="usual value for reinforced concrete",
            ),
            Param(
                "spring_count",
                "Number of equal springs.",
                unit="1",
                symbol="n_s",
                whole=True,
                hard_min=1.0,
                default=4.0,
                default_reason="one spring at each corner",
            ),
        ),
        outputs=(
            Output(
                "block_mass_needed",
                "Block mass that keeps the movement at the limit, zero when the machine is heavy enough.",
                "t",
                "m_n",
            ),
            Output("block_mass_used", "Block mass behind the other results.", "t", "m_i"),
            Output("block_volume", "Concrete of the block.", "m**3", "V"),
            Output("mass_ratio", "Block over machine.", "1", "κ_i"),
            Output("natural_frequency", "Natural frequency on the springs, vertical.", "Hz", "f_n"),
            Output("static_deflection", "Shortening of the springs under the weight.", "mm", "δ_s"),
            Output("total_stiffness", "Vertical stiffness of all springs.", "kN/m", "K"),
            Output("spring_stiffness", "Stiffness of one spring.", "kN/m", "k_s"),
            Output("spring_load", "Weight on one spring when all carry the same.", "kN", "P_s"),
            Output("amplitude", "Movement from the rest position.", "um", "A"),
            Output("transmissibility", "Force on the floor over the force of the machine.", "1", "T"),
            Output("transmitted_force", "Force on the floor.", "kN", "F_T"),
        ),
        formulas=(
            "ω = 2·π·n, ω_n = ω/r, f_n = ω_n/(2·π)",
            "A = F_0·r²/((m_m + m_i)·ω²·√((1 − r²)² + (2·ζ·r)²))",
            "m_n = F_0·r²/(A_0·ω²·√((1 − r²)² + (2·ζ·r)²)) − m_m ≥ 0",
            "m_i = max(m_n, κ·m_m), or m_b when given",
            "K = (m_m + m_i)·ω_n², k_s = K/n_s, δ_s = g/ω_n²",
            "T = √(1 + (2·ζ·r)²)/√((1 − r²)² + (2·ζ·r)²), F_T = T·F_0",
        ),
        assumptions=(
            "Machine and block are one rigid mass that moves up and down on springs without mass, on a stiff floor.",
            "The centre of gravity lies above the centre of the springs, so all springs carry the same load.",
            "The springs are chosen after the mass, so a heavier block needs stiffer springs and moves less, while the share T of the force stays the same.",
        ),
        limitations=(
            SCOPE,
            "The block also rocks and slides. Check these movements when the force acts far from the centre of gravity.",
            "During run-up the machine passes the natural frequency and moves more. C-8116 gives the peak.",
            "A soft floor lowers the isolation. The shear stress and the stability of a coil spring are separate checks (7.1 of the standard).",
        ),
        sources=(
            is13301(
                "2, 4, 6.1",
                "Natural frequency from the static deflection, transmissibility, and tuning below 0.4 of the operating frequency.",
            ),
        ),
        related=(
            "mechanical/C-8116",
            "mechanical/C-8405",
            "mechanical/C-8008",
        ),
        formula=_formula,
    )
)
