"""mechanical/K-4004 — sideways buckling of a boom held by ropes."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import optional_zero, positive

CALC_ID = "mechanical/K-4004"


def tip_angle(share: float) -> float:
    """Smallest root u of (1 − κ)·cos u + κ·sin u/u = 0, the buckling length factor is π/u."""

    def func(u):
        return (1.0 - share) * math.cos(u) + share * math.sin(u) / u

    low, high = 1e-6, 1.5 * math.pi  # one sign change for every κ ≥ 0
    for _ in range(200):
        mid = (low + high) / 2.0
        if func(mid) > 0.0:
            low = mid
        else:
            high = mid
    return (low + high) / 2.0


def _formula(v, ctx):
    length, axial = v["boom_length"], v["axial_force"]
    ropes = 0.0
    for force, rope, name in (("luffing_pull", "luffing_length", "luffing"), ("hoist_pull", "hoist_length", "hoist")):
        if v[force] > 0.0:
            if v[rope] is None:
                raise CalcError(
                    "missing_input", f"{CALC_ID}: {rope} is missing.", hint=f"Enter the length of the {name} rope too."
                )
            ropes += v[force] / v[rope]
    share = ropes * length / axial
    angle = tip_angle(share)
    factor = math.pi / angle
    stiffness = v["elastic_modulus"] * 1e6 * v["inertia_side"] * 1e-8
    critical = angle**2 * stiffness / length**2
    result = {
        "rope_share": share,
        "length_factor": factor,
        "buckling_length": factor * length,
        "critical_force": critical,
        "safety": critical / axial,
    }
    if v["area"] is not None:
        result["slenderness"] = factor * length * 100.0 / math.sqrt(v["inertia_side"] / v["area"])
    if axial >= critical:
        ctx.warn("boom_buckles", "The axial force is above the critical force. The boom buckles sideways.")
    else:
        result["amplification"] = 1.0 / (1.0 - axial / critical)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Boom held by ropes: sideways buckling",
        version="1.0.0",
        summary="Buckling length factor and critical force of a crane boom that can move sideways at its head, with the help that luffing and hoist ropes give because they pull back to the crane.",
        keywords=(
            "crane boom buckling side",
            "boom buckling length factor",
            "non-parallel load buckling",
            "lattice boom lateral stability",
            "起重臂 侧向稳定 长度系数",
            "桁架臂 回转平面 整体稳定",
            "拉臂绳 非保向力",
        ),
        inputs=(
            positive("boom_length", "Length of the boom from foot to head.", "m", "L"),
            positive("axial_force", "Axial force in the boom.", "kN", "N"),
            positive("inertia_side", "Second moment of area for sideways bending.", "cm**4", "I_z"),
            positive("elastic_modulus", "Elastic modulus of the steel.", "GPa", "E"),
            optional_zero(
                "luffing_pull", "Pull of all luffing ropes or pendants at the head.", "kN", "T", "no luffing ropes"
            ),
            positive(
                "luffing_length",
                "Length of these ropes from the boom head to the point that does not move sideways.",
                "m",
                "l_T",
                required=False,
            ),
            optional_zero(
                "hoist_pull", "Pull of the hoist rope that runs back along the boom.", "kN", "S", "not counted"
            ),
            positive(
                "hoist_length",
                "Its length from the boom head to the winch or next fixed sheave.",
                "m",
                "l_S",
                required=False,
            ),
            positive("area", "Area of the boom section, for the slenderness.", "cm**2", "A", required=False),
        ),
        outputs=(
            Output("rope_share", "Side force of the ropes, compared with a load that points to the foot.", "1", "κ"),
            Output("length_factor", "Buckling length factor.", "1", "μ"),
            Output("buckling_length", "Buckling length.", "m", "l_0"),
            Output("critical_force", "Critical force for elastic buckling.", "kN", "N_cr"),
            Output("safety", "Critical force over axial force.", "1", "ν"),
            Output("slenderness", "Slenderness.", "1", "λ"),
            Output("amplification", "Factor for sideways moments and deflections.", "1", "k_a"),
        ),
        formulas=(
            "κ = (T/l_T + S/l_S)·L/N",
            "(1 − κ)·cos u + κ·sin(u)/u = 0, smallest root u",
            "μ = π/u, l_0 = μ·L",
            "N_cr = π²·E·I_z/(μ·L)², ν = N_cr/N",
            "λ = l_0/√(I_z/A)",
            "k_a = 1/(1 − N/N_cr)",
        ),
        assumptions=(
            "The foot cannot turn sideways, and the boom has the same section over its length.",
            "The load hangs freely and follows the head, so that it gives no side force.",
            "The other ends of the ropes do not move sideways.",
        ),
        limitations=(
            "The critical force is for a perfect elastic boom. Use the slenderness with the curves of your code.",
            "Lattice booms are softer in shear. Take the area of the lacing into account with the page for built-up members.",
            "A boom that tapers at its ends needs a smaller, equivalent second moment of area.",
        ),
        sources=(
            Source(
                title="Buckling of a clamped column with a side spring that follows the load",
                license_status="own_derivation",
                note="Equation of the bent boom with the side pull of the ropes at its head, derived for this page. It gives the known factors 2, 1 and 0.7.",
            ),
        ),
        related=(
            "mechanical/K-4001",
            "mechanical/K-2406",
            "mechanical/K-2407",
            "mechanical/K-2401",
            "mechanical/K-4106",
        ),
        formula=_formula,
    )
)
