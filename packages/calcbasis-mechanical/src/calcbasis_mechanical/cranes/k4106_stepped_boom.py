"""mechanical/K-4106 — buckling of a telescopic boom as a stepped column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import positive

CALC_ID = "mechanical/K-4106"


def _state(force, sections):
    """Slope and value at the foot of the curve that starts at the head with value 0 and slope −1."""
    value, slope = 0.0, -1.0
    for length, stiffness in reversed(sections):
        wave = math.sqrt(force / stiffness)
        turn = wave * length
        value, slope = (
            value * math.cos(turn) - slope / wave * math.sin(turn),
            value * wave * math.sin(turn) + slope * math.cos(turn),
        )
    return value, slope


def critical(sections, share):
    """Smallest critical force of a stepped column, clamped at the foot."""
    total = sum(length for length, _ in sections)
    phase = sum(length / math.sqrt(stiffness) for length, stiffness in sections)

    def func(turn):
        value, slope = _state((turn / phase) ** 2, sections)
        return share * value / total - (1.0 - share) * slope

    step = 0.01
    low = step / 100.0
    high = step
    while func(high) > 0.0:
        low, high = high, high + step
    for _ in range(100):
        mid = (low + high) / 2.0
        if func(mid) > 0.0:
            low = mid
        else:
            high = mid
    return ((low + high) / 2.0 / phase) ** 2


def _formula(v, ctx):
    modulus = v["elastic_modulus"] * 1e6 * 1e-8
    sections = [(row["length"], row["inertia"] * modulus) for row in v["sections"]]
    total = sum(length for length, _ in sections)
    share = v["rope_share"]
    limit = critical(sections, share)
    base = sections[0][1]
    factor = math.pi / total * math.sqrt(base / limit)
    plain = math.pi / total * math.sqrt(base / critical([(total, base)], share))
    result = {
        "total_length": total,
        "critical_force": limit,
        "length_factor": factor,
        "step_factor": factor / plain,
        "buckling_length": factor * total,
        "equivalent_inertia": v["sections"][0]["inertia"] / (factor / plain) ** 2,
    }
    if v["axial_force"] is not None:
        axial = v["axial_force"]
        result["safety"] = limit / axial
        if axial >= limit:
            ctx.warn("boom_buckles", "The axial force is above the critical force. The boom buckles.")
        else:
            result["amplification"] = 1.0 / (1.0 - axial / limit)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Telescopic boom buckling: stepped column",
        version="1.0.0",
        summary="Critical force and buckling length factor of an extended telescopic boom with any number of sections, and the factor for moments that grow with deflection.",
        keywords=(
            "telescopic boom buckling",
            "stepped column buckling length",
            "buckling length factor telescopic boom",
            "critical load stepped cantilever",
            "伸缩臂 整体稳定",
            "阶梯柱 计算长度系数",
            "多节伸缩臂 临界力",
        ),
        inputs=(
            Param(
                "sections",
                "Boom sections from the foot to the head, each with its visible length.",
                kind="table",
                min_rows=1,
                max_rows=10,
                fields=(
                    Param(
                        "length",
                        "Length of this section outside the larger one.",
                        unit="m",
                        symbol="l_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "inertia",
                        "Second moment of area for the plane in question.",
                        unit="cm**4",
                        symbol="I_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            positive("elastic_modulus", "Elastic modulus of the steel.", "GPa", "E"),
            Param(
                "rope_share",
                "Share κ of the axial force that points back to the foot, for example S/N for the hoist rope along the boom.",
                symbol="κ",
                default=0.0,
                default_reason="the force keeps its direction",
                hard_min=0.0,
            ),
            positive("axial_force", "Axial force in the boom.", "kN", "N", required=False),
        ),
        outputs=(
            Output("total_length", "Length of the boom.", "m", "L"),
            Output("critical_force", "Critical force for elastic buckling.", "kN", "N_cr"),
            Output("length_factor", "Buckling length factor, for the section at the foot.", "1", "μ"),
            Output("step_factor", "Part of it that comes from the thinner outer sections.", "1", "μ_2"),
            Output("buckling_length", "Buckling length, for the section at the foot.", "m", "l_0"),
            Output("equivalent_inertia", "Even section that buckles at the same force.", "cm**4", "I_e"),
            Output("safety", "Critical force over axial force.", "1", "ν"),
            Output("amplification", "Factor for moments and deflections.", "1", "k_a"),
        ),
        formulas=(
            "E·I_i·w'' + N·w = 0 in every section, w and w' continuous, w = 0 at the head",
            "κ·w(0)/L − (1 − κ)·w'(0) = 0 at the foot, smallest N is N_cr",
            "μ = π/L·√(E·I_1/N_cr), l_0 = μ·L",
            "μ_2 = μ/μ(all sections like the first), I_e = I_1/μ_2²",
            "ν = N_cr/N, k_a = 1/(1 − N/N_cr)",
        ),
        assumptions=(
            "The boom is clamped at its foot and free at the head. This fits sideways buckling.",
            "The axial force is the same over the whole length and acts at the head.",
            "The sections are joined without play.",
        ),
        limitations=(
            "Play and wear at the pads bend the boom before any load. Add this deflection to the moments.",
            "In the luffing plane start at the luffing cylinder, and remember that the inner part turns there, which lowers the critical force.",
            "The critical force is for a perfect elastic boom. The code sets the safety.",
        ),
        sources=(
            Source(
                title="Buckling of a stepped cantilever",
                license_status="own_derivation",
                note="Exact solution of the bending equation in every section, joined at the steps, derived for this page.",
            ),
        ),
        related=("mechanical/K-4004", "mechanical/K-4101", "mechanical/K-4102", "mechanical/K-4104"),
        formula=_formula,
    )
)
