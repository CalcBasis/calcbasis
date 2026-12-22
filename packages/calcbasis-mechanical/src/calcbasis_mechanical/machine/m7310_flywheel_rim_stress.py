"""mechanical/M-7310 — rim flywheel: inertia, rim stress and bursting speed."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._motion import DENSITY, RPM

CALC_ID = "mechanical/M-7310"

RIM = Source(
    title="Spinning rim as a free ring and as a beam between stiff arms",
    license_status="own_derivation",
    note="Cut in half, a free ring holds its centrifugal force ρ·A·ω²·r²·2 with two sections, so the mean stress is ρ times "
    "∫r² dr/∫dr·ω². If the arms do not stretch, a rim section between two arms acts as a beam that is clamped at both ends "
    "and loaded by its centrifugal force. The truth lies between the two cases.",
)


def _formula(v, ctx):
    outer, inner = v["outer_diameter"] / 2.0, v["inner_diameter"] / 2.0
    if inner >= outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the rim has no thickness.",
            hint="inner_diameter has to be smaller than outer_diameter.",
        )
    omega, rho = v["speed"] * RPM, v["density"]
    # mean of r² over the section: (r_o² + r_o·r_i + r_i²)/3
    square = (outer**2 + outer * inner + inner**2) / 3.0
    hoop = rho * omega**2 * square * 1e-12
    mass = rho * math.pi * (outer**2 - inner**2) * v["width"] * 1e-9
    inertia = mass * (outer**2 + inner**2) / 2.0 * 1e-6
    result = {
        "hoop_stress": hoop,
        "rim_speed": omega * outer / 1000.0,
        "rim_mass": mass,
        "rim_inertia": inertia,
        "total_inertia": inertia * (1.0 + v["hub_share"]),
        "stored_energy": inertia * (1.0 + v["hub_share"]) * omega**2 / 2000.0,
    }
    largest = hoop
    if v["arms"] is not None:
        if v["arms"] < 3:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: a rim needs at least 3 arms.", hint="Leave out arms for a rim on a web."
            )
        radius, depth = (outer + inner) / 2.0, outer - inner
        span = 2.0 * math.pi * radius / v["arms"]
        bending = rho * omega**2 * radius * span**2 / (2.0 * depth) * 1e-12
        result["bending_stress"] = bending
        largest = hoop + bending
        if depth > radius / 2.0 or span < 2.0 * depth:
            ctx.warn(
                "thick_rim",
                "The rim is too thick for a beam between the arms. The bending stress is only a rough value.",
            )
    elif inner < 0.8 * outer:
        ctx.warn(
            "thick_rim",
            "The rim is thick, so the stress at its inner edge is higher than the mean value; see mechanical/M-7311.",
        )
    result["largest_stress"] = largest
    if v["allowable_stress"] is not None:
        result["utilization"] = 100.0 * largest / v["allowable_stress"]
        result["allowable_speed"] = v["speed"] * math.sqrt(v["allowable_stress"] / largest)
        if largest > v["allowable_stress"] * (1.0 + 1e-9):
            ctx.warn("stress_too_high", f"The stress of {largest:.4g} MPa is above {v['allowable_stress']:g} MPa.")
    if v["tensile_strength"] is not None:
        burst = v["speed"] * math.sqrt(v["tensile_strength"] * v["joint_efficiency"] / hoop)
        result["bursting_speed"] = burst
        result["burst_ratio"] = burst / v["speed"]
        if burst < 2.0 * v["speed"]:
            ctx.warn(
                "near_bursting",
                f"The rim bursts at {burst / v['speed']:.3g} times this speed, which leaves little reserve.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Flywheel rim stress and bursting speed",
        version="1.0.0",
        summary=(
            "Stress in the rim of a flywheel from rotation, with bending between the arms, its inertia and stored energy, the "
            "allowable speed and the bursting speed."
        ),
        keywords=(
            "flywheel stress",
            "rim stress",
            "bursting speed",
            "flywheel rim speed",
            "burst speed",
            "飞轮应力",
            "轮缘应力",
            "破裂转速",
            "轮缘速度",
        ),
        inputs=(
            positive("outer_diameter", "Outer diameter of the rim.", "mm", "D_o"),
            positive("inner_diameter", "Inner diameter of the rim.", "mm", "D_i"),
            positive("width", "Width of the rim along the axis.", "mm", "b"),
            positive("speed", "Speed.", "rpm", "n"),
            DENSITY,
            Param(
                "arms",
                "Number of arms. Leave out for a rim on a closed web.",
                symbol="N",
                required=False,
                hard_min=1,
                hard_max=100,
                whole=True,
            ),
            Param(
                "hub_share",
                "Inertia of arms and hub as a part of that of the rim.",
                symbol="x",
                default=0.0,
                default_reason="only the rim counts, on the safe side",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive("allowable_stress", "Allowable stress of the rim.", "MPa", "σ_zul", required=False),
            positive("tensile_strength", "Tensile strength, for the bursting speed.", "MPa", "R_m", required=False),
            Param(
                "joint_efficiency",
                "Strength of the weakest section of the rim over that of the full one, for a rim with joints or holes.",
                symbol="η_j",
                default=1.0,
                default_reason="rim in one piece",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("hoop_stress", "Mean stress along the rim of a free ring.", "MPa", "σ_t"),
            Output("bending_stress", "Bending stress between arms that do not stretch, an upper bound.", "MPa", "σ_b"),
            Output("largest_stress", "Sum of both.", "MPa", "σ"),
            Output("utilization", "Stress over the allowable one.", "percent", "U"),
            Output("allowable_speed", "Speed at which the allowable stress is reached.", "rpm", "n_zul"),
            Output("bursting_speed", "Speed at which the mean stress reaches the tensile strength.", "rpm", "n_B"),
            Output("burst_ratio", "Bursting speed over the given speed.", "1", "S_B"),
            Output("rim_speed", "Speed at the outer edge.", "m/s", "v_o"),
            Output("rim_mass", "Mass of the rim.", "kg", "m"),
            Output("rim_inertia", "Inertia of the rim.", "kg*m**2", "J_r"),
            Output("total_inertia", "Inertia with arms and hub.", "kg*m**2", "J"),
            Output("stored_energy", "Stored energy.", "kJ", "E"),
        ),
        formulas=(
            "σ_t = ρ·ω²·(D_o² + D_o·D_i + D_i²)/12, ω = π·n/30",
            "σ_b = ρ·ω²·r·l²/(2·h), r = (D_o + D_i)/4, h = (D_o − D_i)/2, l = 2·π·r/N",
            "σ = σ_t + σ_b, n_zul = n·√(σ_zul/σ)",
            "n_B = n·√(η_j·R_m/σ_t), S_B = n_B/n",
            "m = π·ρ·b·(D_o² − D_i²)/4, J_r = m·(D_o² + D_i²)/8",
            "J = (1 + x)·J_r, E = J·ω²/2, v_o = ω·D_o/2",
        ),
        assumptions=(
            "Rim of rectangular section. For bursting the material yields until the stress is even over the section.",
        ),
        limitations=(
            "Brittle materials such as grey cast iron can burst before the stress has evened out.",
            "Fatigue from many starts and stops and stress peaks at holes and keyways are not included.",
        ),
        sources=(RIM,),
        related=("mechanical/M-7309", "mechanical/M-7311", "mechanical/M-7301"),
        formula=_formula,
    )
)
