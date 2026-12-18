"""mechanical/G-2511 — elastic critical load of a pin-ended column with an elastic brace at mid-height."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2511"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

STABILITY = Source(
    title="Buckling of a bar with an intermediate elastic support (Timoshenko & Gere, Theory of Elastic "
    "Stability, 2nd ed., art. 2.6; Winter, Lateral bracing of columns and beams, 1958)",
    license_status="public_domain",
    note="Symmetric mode of a pin-ended bar with a spring k at mid-height: k = 2·P·α/(u − tan u) with "
    "α = √(P/EI) and u = α·L/2. The spring is fully effective, and the bar buckles in two half-waves at "
    "4·P_E, when k ≥ 16·P_E/L. Linear approximation P_cr ≈ P_E + 3·k·L/16.",
)


def spring_for(u: float, ei: float, length: float) -> float:
    """Spring stiffness (N/mm) at which the symmetric mode buckles with α·L/2 = u, for π/2 < u < π."""
    alpha = 2.0 * u / length
    return 2.0 * ei * alpha**3 / (u - math.tan(u))


def critical_load(k: float, ei: float, length: float) -> tuple[float, bool]:
    """Critical load (N) and whether the brace is fully effective."""
    euler = math.pi**2 * ei / length**2
    if k >= 16.0 * euler / length:
        return 4.0 * euler, True
    lo, hi = math.pi / 2.0, math.pi
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if spring_for(mid, ei, length) < k:
            lo = mid
        else:
            hi = mid
    u = (lo + hi) / 2.0
    return ei * (2.0 * u / length) ** 2, False


def _formula(v, ctx):
    ei = v["elastic_modulus"] * v["moment_of_inertia"]
    length = v["length"] * 1.0e3
    k = v["spring_stiffness"]
    euler = math.pi**2 * ei / length**2
    ideal = 16.0 * euler / length
    p_cr, full = critical_load(k, ei, length)
    out = {
        "critical_load": p_cr / 1.0e3,
        "euler_load": euler / 1.0e3,
        "load_ratio": p_cr / euler,
        "effective_length_factor": math.sqrt(euler / p_cr),
        "ideal_stiffness": ideal,
        "stiffness_ratio": k / ideal,
        "approximate_load": min(euler + 3.0 * k * length / 16.0, 4.0 * euler) / 1.0e3,
    }
    if full:
        ctx.warn(
            "brace_fully_effective",
            "The brace stiffness is at or above the ideal value: the column buckles in two half-waves "
            "between the brace and the ends, and more stiffness does not raise the critical load. Real "
            "braces need more than the ideal stiffness to limit the brace force (see G-4401).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Critical load of a column with an elastic brace at mid-height",
        version="1.0.0",
        summary=(
            "Elastic critical load of a pin-ended column restrained at mid-height by an elastic brace "
            "(spring), from the exact buckling condition. Shows how the critical load grows from the Euler "
            "load of the full length with no brace to four times that value when the brace reaches the "
            "ideal stiffness 16·P_E/L, beyond which the column buckles between brace points. Returns the "
            "equivalent effective length factor and the linear approximation for comparison."
        ),
        keywords=(
            "column with elastic brace",
            "spring supported column buckling",
            "ideal brace stiffness",
            "intermediate elastic support",
            "partial bracing critical load",
            "弹性支承压杆",
            "弹簧支撑柱临界力",
            "中间弹性支撑",
            "理想支撑刚度",
            "压杆临界荷载",
        ),
        inputs=(
            Param(
                "elastic_modulus",
                "Modulus of elasticity. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
            Param(
                "moment_of_inertia",
                "Second moment of area about the axis of buckling restrained by the brace.",
                unit="mm**4",
                symbol="I",
                **_POS,
            ),
            Param("length", "Column length between the pinned ends.", unit="m", symbol="L", **_POS),
            Param(
                "spring_stiffness",
                "Stiffness of the brace at mid-height, force per unit displacement.",
                unit="N/mm",
                symbol="k",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("critical_load", "Elastic critical load with the brace.", "kN", "P_cr"),
            Output("load_ratio", "P_cr over the Euler load of the unbraced column, between 1 and 4.", "1", "P_cr/P_E"),
            Output("effective_length_factor", "K such that P_cr = π²·E·I/(K·L)².", "1", "K"),
            Output("ideal_stiffness", "Brace stiffness for full bracing, 16·P_E/L.", "N/mm", "k_id"),
            Output("stiffness_ratio", "k over the ideal stiffness.", "1", "k/k_id"),
            Output("euler_load", "Euler load of the column without the brace.", "kN", "P_E"),
            Output("approximate_load", "P_E + 3·k·L/16, capped at 4·P_E.", "kN", "P_approx"),
        ),
        formulas=(
            "P_E = π²·E·I/L²",
            "k = 2·P_cr·α/(u − tan u),  α = √(P_cr/(E·I)),  u = α·L/2",
            "k_id = 16·P_E/L",
            "P_cr = 4·P_E  (k ≥ k_id)",
            "K = √(P_E/P_cr)",
            "P_cr ≈ P_E + 3·k·L/16",
        ),
        assumptions=(
            "The column is perfectly straight, elastic, pin-ended and of constant section, with the axial "
            "load applied at the ends.",
            "The brace is a linear spring at mid-height acting in the plane of buckling.",
        ),
        limitations=(
            "This is the elastic critical load of the perfect system, not a design resistance: use it as "
            "N_cr or P_e in the column check of the chosen standard.",
            "A real brace must be stiffer than the ideal value and must carry a brace force; see G-4401 "
            "(AISC) and G-4405 (EN).",
            "Braces away from mid-height and several braces are not covered.",
        ),
        sources=(STABILITY,),
        related=("mechanical/G-4401", "mechanical/G-2501", "mechanical/G-2108", "mechanical/G-4405"),
        formula=_formula,
    )
)
