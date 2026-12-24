"""mechanical/R-9302 — Dome under a point load or a ring load (JGJ 22)."""

from __future__ import annotations

import cmath
import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    modulus_of_concrete,
    statics,
)
from ._shell import SCOPE_SHELL, jgj22

CALC_ID = "mechanical/R-9302"
ROOT = cmath.exp(0.25j * math.pi)


def bessel_i(order, z):
    """Modified Bessel function of the first kind for order 0 or 1, by its series."""
    term = (z / 2.0) ** order
    total, k = term, 0
    while abs(term) > 1e-17 * abs(total) and k < 400:
        k += 1
        term *= z * z / (4.0 * k * (k + order))
        total += term
    return total


def bessel_k(order, z):
    """Modified Bessel function of the second kind for order 0 or 1, by its integral."""
    last = math.acosh(1.0 + 45.0 / z.real)
    steps = 600
    size = last / steps
    total = 0.5 * cmath.exp(-z)
    for i in range(1, steps + 1):
        t = i * size
        total += cmath.exp(-z * math.cosh(t)) * (math.cosh(t) if order else 1.0)
    return total * size


def shell_state(x, load, ring):
    """Deflection, slope over x and membrane part of a unit load at the scaled distance x.

    load: scaled radius of the loaded circle or ring. The first two values are complex: the imaginary part
    gives the plate, the real part the membrane.
    """
    if ring:
        shares = (1.0, 0.0) if x > load else (0.0, 1.0)
        weight_far, weight_near = bessel_i(0, ROOT * load) * shares[0], bessel_k(0, ROOT * load) * shares[1]
        outside = shares[0]
    else:
        inner = min(x, load)
        weight_far = 2.0 * inner * bessel_i(1, ROOT * inner) / (ROOT * load**2) if inner > 0.0 else 0.0
        weight_near = 0.0
        if x < load:
            near = x * bessel_k(1, ROOT * x) if x > 0.0 else 1.0 / ROOT
            weight_near = 2.0 * (near - load * bessel_k(1, ROOT * load)) / (ROOT * load**2)
        outside = (inner / load) ** 2
    if x == 0.0:
        return weight_near, 0.5j * weight_near, 0.0
    value = weight_near * bessel_i(0, ROOT * x)
    slope = weight_near * ROOT * bessel_i(1, ROOT * x)
    if weight_far != 0.0:
        value += weight_far * bessel_k(0, ROOT * x)
        slope -= weight_far * ROOT * bessel_k(1, ROOT * x)
    return value, slope / x, outside / x**2


def _formula(v, ctx):
    radius, t = v["shell_radius"] * 1000.0, v["thickness"]
    if radius < 20.0 * t:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the shell is too thick for this theory.",
            hint="The radius should be at least 20 times the thickness.",
        )
    modulus = modulus_of_concrete(v["concrete"]) * v["stiffness_factor"]
    length = math.sqrt(radius * t) / 12.0**0.25
    mark = math.sqrt(2.0) * length
    ring = v["load_kind"] == "ring"
    loaded, place = v["load_radius"] * 1000.0, v["distance"] * 1000.0
    if max(loaded, place) > 40.0 * length:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load circle or the point is too far out.",
            hint=f"Both must be within {0.04 * length:.4g} m of the centre here.",
        )
    free = v["edge_radius"] * 1000.0 - (loaded if ring else 0.0)
    if free < 3.0 * mark * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load is too close to the edge of the shell.",
            hint=f"It must stay {0.003 * mark:.4g} m away from the edge (5.2.1).",
        )
    if max(loaded, place) > 0.5 * radius:
        ctx.warn(
            "not_shallow",
            "The load or the point lies far from the top of the dome. The formulas are for shallow shells.",
        )
    load = v["load"] * 1000.0
    value, slope, outside = shell_state(place / length, loaded / length, ring)
    curve = 1j * value - slope
    plate = load / (2.0 * math.pi)
    skin = plate * math.sqrt(12.0) / t
    result = {
        "radial_force": -skin * (slope.real + outside),
        "hoop_force": -skin * (curve.real - outside),
        "radial_moment": plate * curve.imag / 1000.0,
        "hoop_moment": plate * slope.imag / 1000.0,
        "deflection": -skin * radius / (modulus * t) * value.imag,
        "characteristic_length": mark / 1000.0,
        "least_edge_distance": 3.0 * mark / 1000.0,
    }
    pulls = []
    for force, moment in (("radial_force", "radial_moment"), ("hoop_force", "hoop_moment")):
        pulls.append(result[force] / t + 6.0 * abs(result[moment]) * 1000.0 / t**2)
    result["largest_tension"] = max(pulls)
    if max(pulls) > CONCRETE[v["concrete"]][2]:
        ctx.warn(
            "shell_cracks",
            "The tension is above the tensile strength of the concrete. The shell cracks here and needs bars for the moment.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Dome under a point load or a ring load (JGJ 22)",
        version="1.0.0",
        summary="Forces, moments and deflection of a shallow concrete dome under a load on a small circle or along a ring, at any distance from its centre, by the shallow shell theory behind JGJ 22, 5.2.1 and 5.2.2.",
        keywords=(
            "spherical shell",
            "dome",
            "concentrated load",
            "ring load",
            "shallow shell",
            "skylight",
            "Kelvin functions",
            "球壳",
            "扁球壳",
            "集中荷载",
            "环形荷载",
            "开尔文函数",
            "薄壳",
            "JGJ 22",
        ),
        inputs=(
            Param(
                "load_kind",
                "patch: spread evenly over a small circle. ring: along a circle, for example under a skylight.",
                kind="choice",
                choices=("patch", "ring"),
            ),
            positive("load", "Whole load, at right angles to the shell, inwards.", "kN", "F_n"),
            positive("load_radius", "Radius of the loaded circle or of the ring.", "m", "r_F"),
            not_negative("distance", "Distance of the point that is looked at from the centre of the load.", "m", "r"),
            positive("shell_radius", "Radius of the sphere.", "m", "r_s"),
            positive("thickness", "Thickness of the shell.", "mm", "t"),
            positive(
                "edge_radius", "Distance from the centre of the load to the edge of the shell, in plan.", "m", "r_a"
            ),
            CONCRETE_GRADE,
            Param(
                "stiffness_factor",
                "Real stiffness over that of the uncracked shell, for the deflection.",
                unit="1",
                symbol="k_c",
                default=1.0,
                default_reason="no cracks, short loading",
                hard_min=0.05,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("radial_moment", "Moment along the radius. Above zero the inner face is pulled.", "kN*m/m", "m_φ"),
            Output("hoop_moment", "Moment around the centre.", "kN*m/m", "m_θ"),
            Output("radial_force", "Force along the radius. Below zero is compression.", "kN/m", "n_φ"),
            Output("hoop_force", "Force around the centre.", "kN/m", "n_θ"),
            Output("deflection", "Deflection inwards.", "mm", "w"),
            Output("largest_tension", "Largest tension at the faces of the uncracked shell.", "MPa", "σ_t"),
            Output("characteristic_length", "Characteristic length of the shell.", "m", "C"),
            Output("least_edge_distance", "Least distance from the load to the edge.", "m", "r_min"),
        ),
        formulas=(
            "C = √2·(r_s·t)^0.5/12^0.25 = 0.76·√(r_s·t), γ = √2·r/C, a_1 = √2·r_F/C",
            "G = (ber γ + i·bei γ)·(ker a_1 + i·kei a_1) for a ring with γ ≤ a_1; γ and a_1 change places outside",
            "patch: mean of G over the loaded circle",
            "m_φ = F_n/(2·π)·Im(G''), m_θ = F_n/(2·π)·Im(G')/γ",
            "n_φ = −√12·F_n/(2·π·t)·[Re(G')/γ + e_0/γ²]",
            "n_θ = −√12·F_n/(2·π·t)·[Re(G'') − e_0/γ²]",
            "e_0: part of the load inside r",
            "w = −√12·F_n·r_s/(2·π·k_c·E_c·t²)·Im(G)",
            "σ_t = max(n/t + 6·|m|/t²), r_min = 3·C",
        ),
        assumptions=(
            "Uncracked shell of even thickness, with a Poisson's ratio of zero as in the code.",
            "The shell is shallow around the load and reaches at least 3·C beyond it.",
        ),
        limitations=(
            SCOPE_SHELL,
            "The printed formulas of 5.2.1-8 to 5.2.1-13 for the centre of a point load have wrong signs and a wrong Kelvin function in the source copy. We solve the shell equations instead; they give the other formulas of 5.2.1 and 5.2.2 exactly.",
            "Under a load on a very small circle the slab also punches. Check it with mechanical/R-3301.",
            "The weight of the shell and other loads come on top (mechanical/R-9301).",
            "For other shells of revolution take the larger main radius at the load (5.2.1).",
        ),
        sources=(
            jgj22("5.2.1", "Point load on a shallow dome."),
            jgj22("5.2.2", "Ring load on a shallow dome."),
            statics,
        ),
        related=(
            "mechanical/R-9301",
            "mechanical/R-9303",
            "mechanical/R-3301",
        ),
        formula=_formula,
    )
)
