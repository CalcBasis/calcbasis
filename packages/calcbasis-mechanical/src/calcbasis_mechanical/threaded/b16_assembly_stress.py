"""mechanical/B-16 — stress in the bolt during tightening and the permissible assembly preload."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import (
    H_OVER_P,
    HALF_FLANK_ANGLE,
    ISO_68_1,
    MACHINE_DESIGN_TEXTS,
    VDI_2230,
    pitch_diameter,
    pitch_plausible,
    resolve_pitch,
)


def _formula(v, ctx):
    d = v["nominal_diameter"]
    pitch = resolve_pitch(d, v["pitch"], ctx)
    d2 = pitch_diameter(d, pitch)
    d3 = d - 1.25 * H_OVER_P * pitch - H_OVER_P * pitch / 6.0
    ds = (d2 + d3) / 2.0
    area = math.pi / 4.0 * ds**2
    # Thread torque per unit preload (pitch + thread friction), and the torsional section modulus of a
    # fully plastic round section, π·ds³/12.
    thread_arm = pitch / (2.0 * math.pi) + v["thread_friction"] * d2 / (2.0 * math.cos(HALF_FLANK_ANGLE))
    ratio = thread_arm / (math.pi * ds**3 / 12.0) * area  # τ / σ
    combined = math.sqrt(1.0 + 3.0 * ratio**2)  # σ_red / σ
    limit = v["utilization"] * v["yield_strength"]
    out = {
        "stress_area": area,
        "torsion_to_tension_ratio": ratio,
        "permissible_tensile_stress": limit / combined,
        "permissible_preload": limit / combined * area,
    }
    preload = v["preload"]
    if preload is not None:
        sigma = preload / area
        out["tensile_stress"] = sigma
        out["torsional_stress"] = ratio * sigma
        out["equivalent_stress"] = combined * sigma
        out["yield_utilization"] = combined * sigma / v["yield_strength"]
        if out["yield_utilization"] > 1.0:
            ctx.warn(
                "yields_during_tightening",
                f"The equivalent stress during tightening is {out['yield_utilization']:.2f} times the yield "
                "strength: the bolt yields before this preload is reached.",
            )
        elif preload > out["permissible_preload"]:
            ctx.warn(
                "above_permissible_preload",
                f"The preload uses more than {v['utilization']:.0%} of the yield strength during tightening.",
            )
    return out


register(
    Calculation(
        id="mechanical/B-16",
        name="Bolt stress during tightening and permissible assembly preload",
        version="1.0.0",
        summary=(
            "While a bolt is tightened with a wrench it carries tension from the preload and torsion from the "
            "thread torque. This gives the combined (von Mises) stress for a given preload, and the largest "
            "preload that keeps it at a chosen share of the yield strength (commonly 90 %). ISO metric threads. "
            "Use the maximum preload of mechanical/B-03 as the preload. Not for tensioner or heating methods, "
            "which apply no torque."
        ),
        keywords=(
            "assembly preload",
            "permissible preload",
            "tightening stress",
            "torsion",
            "von Mises",
            "90 % yield",
            "utilization",
            "装配预紧力",
            "许用预紧力",
            "拧紧应力",
            "屈服利用率",
        ),  # fmt: skip
        inputs=(
            Param(
                "nominal_diameter",
                "Nominal thread diameter d.",
                unit="mm",
                symbol="d",
                hard_min=1.0,
                hard_max=300.0,
                metric_thread=True,
                thread_pitch_input="pitch",
            ),
            Param(
                "pitch",
                "Thread pitch P. If omitted, the ISO coarse pitch for the diameter is used.",
                unit="mm",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thread_friction",
                "Friction coefficient in the thread. Use the smallest expected value: low friction gives the "
                "highest preload for a torque, but the highest torsion per preload comes with high friction, so "
                "check both ends if in doubt. No default: it depends on coating and lubrication.",
                symbol="μ_G",
                hard_min=0.02,
                hard_max=0.6,
                soft_min=0.06,
                soft_max=0.35,
                range_reason="Typical thread friction is 0.08 to 0.20.",
            ),
            Param(
                "yield_strength",
                "Yield strength (0.2 % proof stress) of the bolt material, for example 640 MPa for class 8.8 "
                "up to M16 (see mechanical/B-10).",
                unit="MPa",
                symbol="R_p0.2",
                hard_min=50.0,
                hard_max=2500.0,
            ),
            Param(
                "utilization",
                "Share of the yield strength that the combined stress may reach during tightening.",
                symbol="ν",
                default=0.9,
                default_reason="90 % of yield is the usual limit for torque-controlled tightening in the "
                "systematic bolted-joint method.",
                hard_min=0.1,
                hard_max=1.0,
            ),
            Param(
                "preload",
                "Preload reached during tightening (use the maximum). Optional: when given, the stresses at "
                "this preload are returned as well.",
                unit="N",
                symbol="F_M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("permissible_preload", "Largest assembly preload at the chosen utilization.", "N", "F_M,perm"),
            Output("permissible_tensile_stress", "Tensile stress at the permissible preload.", "MPa"),
            Output("torsion_to_tension_ratio", "Torsional stress divided by tensile stress while tightening.", "1"),
            Output("stress_area", "Tensile stress area used.", "mm**2", "A_s"),
            Output("tensile_stress", "Tensile stress at the given preload (only when preload is given).", "MPa", "σ"),
            Output(
                "torsional_stress", "Torsional stress at the given preload (only when preload is given).", "MPa", "τ"
            ),
            Output("equivalent_stress", "Von Mises stress at the given preload (only when preload is given).", "MPa"),
            Output("yield_utilization", "equivalent_stress / yield_strength (only when preload is given).", "1"),
        ),
        formulas=(
            "d_s = (d2 + d3) / 2,   A_s = π · d_s² / 4",
            "M_G = F · (P / (2π) + μ_G · d2 / (2 · cos 30°))   (thread torque)",
            "σ = F / A_s,   τ = M_G / (π · d_s³ / 12)",
            "σ_red = √(σ² + 3 · τ²)",
            "F_M,perm = ν · R_p0.2 · A_s / √(1 + 3 · (τ / σ)²)",
        ),
        assumptions=(
            "The torsional stress is taken as uniform over the section (fully plastic torsion), which is the "
            "state at the onset of overall yielding.",
            "Only the thread torque twists the shank; the bearing friction torque is reacted at the head or nut.",
            "Bending and stress concentration at the thread root are not included.",
        ),
        limitations=(
            "ISO metric 60° threads with a full shank or a shank at least as large as the stress diameter; "
            "reduced-shank (waisted) bolts need the shank section instead.",
            "After tightening, part of the torsion relaxes; this is the state during tightening only.",
            "The torsional stress uses the fully plastic section modulus π·ds³/12 of the systematic bolted-joint "
            "method. mechanical/B-05 uses the elastic modulus π·ds³/16 and reports a higher equivalent stress "
            "for the same bolt.",
        ),
        checks=(
            Check(
                "pitch_plausible",
                "hard",
                "The pitch must not exceed 0.3 times the nominal diameter.",
                pitch_plausible,
                hint="Check the pitch; for M12 coarse it is 1.75 mm.",
            ),
        ),
        sources=(VDI_2230, MACHINE_DESIGN_TEXTS, ISO_68_1),
        related=("mechanical/B-02-long", "mechanical/B-03", "mechanical/B-05", "mechanical/B-10"),
        formula=_formula,
    )
)
