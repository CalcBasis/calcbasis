"""mechanical/R-9305 — Shallow shell with two curvatures on a rectangle (JGJ 22)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive
from ._beam import (
    statics,
)
from ._shell import SCOPE_SHELL, jgj22

CALC_ID = "mechanical/R-9305"

TERMS = 60


def membrane(a, b, first, second):
    """Forces of a shell without bending on four stiff arches under the load 1: n_1 and n_2 in the middle, and the shear summed
    along half of the arch at x = 0 and at y = b/2. Series of the stress function, with its middle in the middle of the shell.
    The parts that do not fade are summed in closed form: 4/π·Σ ±1/n = 1, Σ 1/n² = π²/8 and Σ ±1/n² = Catalan's number, odd n."""
    ratio = math.sqrt(second / first)
    scale = 4.0 * a / (math.pi**2 * second)
    middle, along_y, along_x = 1.0, math.pi**2 / 8.0, 0.915965594177219
    for i in range(TERMS):
        n, sign = 2 * i + 1, -1.0 if i % 2 else 1.0
        reach = min(n * math.pi / a * ratio * b / 2.0, 700.0)
        end = 1.0 / math.cosh(reach)
        middle -= sign * 4.0 / (math.pi * n) * end
        along_y -= end / n**2
        along_x -= sign * (1.0 - math.tanh(reach)) / n**2
    n2 = -middle / second
    n1 = -(1.0 + second * n2) / first
    return n1, n2, scale * along_y, scale * ratio * along_x


def _formula(v, ctx):
    a, b, t, q = v["length_a"], v["length_b"], v["thickness"] / 1000.0, v["load"]
    rise_a, rise_b = v["rise_a"], v["rise_b"]
    first, second = 8.0 * rise_a / a**2, 8.0 * rise_b / b**2
    c1, c2 = 0.76 * math.sqrt(t / second), 0.76 * math.sqrt(t / first)
    if min(a / c1, b / c2) < 9.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a/C_1 = {a / c1:.3g} and b/C_2 = {b / c2:.3g} must both be at least 9.",
            hint="The edge zones meet in the middle. Use the tables of B.2.2 or a finite element model.",
        )
    if rise_a + rise_b > min(a, b) / 5.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the shell is too high for the rules of shallow shells.",
            hint="6.1.1 allows a total rise of 1/5 of the shorter side.",
        )
    if max(first / second, second / first) > 2.0:
        ctx.warn("uneven_curves", "6.1.1 advises that the larger curvature is at most twice the smaller one.")
    n1, n2, along_y, along_x = (q * x for x in membrane(a, b, first, second))
    peak = math.exp(-math.pi / 4.0) * math.sin(math.pi / 4.0) / 2.0
    m1, m2 = peak * q * c1**2, peak * q * c2**2
    square = a**2 + b**2
    corner = (
        2.0
        * q
        / (math.pi * first * second)
        * (
            (first + second)
            / 2.0
            * (math.log(math.sqrt(8.0 * t / (math.sqrt(3.0 * first * second) * square))) - 0.5772)
            + (first - second) / 2.0 * (a**2 - b**2) / square
        )
    )
    twist = q * t / (4.0 * math.sqrt(3.0 * first * second))
    return {
        "middle_force_a": n1,
        "middle_force_b": n2,
        "corner_shear": abs(corner),
        "edge_moment_a": m1,
        "edge_moment_b": m2,
        "edge_moment_place_a": math.pi / 4.0 * c1,
        "edge_moment_place_b": math.pi / 4.0 * c2,
        "edge_shear_a": q * c1 / 2.0,
        "edge_shear_b": q * c2 / 2.0,
        "corner_twist": twist,
        "arch_pull_a": along_x,
        "arch_pull_b": along_y,
        "corner_stress": abs(corner) / (1000.0 * t),
        "curvature_a": first,
        "curvature_b": second,
        "edge_length_a": c1,
        "edge_length_b": c2,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shallow shell with two curvatures on a rectangle (JGJ 22)",
        version="1.0.0",
        summary="Forces in the middle, at the edges and in the corners of a shallow concrete shell that is curved in both directions and stands on edge arches, under an even load, to JGJ 22.",
        keywords=(
            "double curved shell",
            "shallow shell",
            "elliptic paraboloid",
            "shell roof",
            "edge arch",
            "双曲扁壳",
            "扁壳",
            "薄膜内力",
            "边缘弯矩",
            "JGJ 22",
        ),
        inputs=(
            positive("length_a", "Side of the shell along x.", "m", "a"),
            positive("length_b", "Side of the shell along y.", "m", "b"),
            positive("rise_a", "Rise of the edge arch over the side a.", "m", "f_a"),
            positive("rise_b", "Rise of the edge arch over the side b.", "m", "f_b"),
            positive("thickness", "Thickness of the shell.", "mm", "t"),
            positive("load", "Even vertical load on the plan area, own weight included.", "kPa", "q_z"),
        ),
        outputs=(
            Output(
                "middle_force_a", "Force along x in the middle of the shell. Compression is negative.", "kN/m", "n_1"
            ),
            Output("middle_force_b", "Force along y in the middle of the shell.", "kN/m", "n_2"),
            Output("corner_shear", "Shear force along the edges in the corner, without its sign.", "kN/m", "v_ct"),
            Output("edge_moment_a", "Largest moment along x near the edges x = 0 and x = a.", "kN*m/m", "m_1"),
            Output("edge_moment_b", "Largest moment along y near the other two edges.", "kN*m/m", "m_2"),
            Output("edge_moment_place_a", "Distance of m_1 from the edge.", "m", "x_1"),
            Output("edge_moment_place_b", "Distance of m_2 from the edge.", "m", "y_2"),
            Output("edge_shear_a", "Vertical shear force of the shell at the edges x = 0 and x = a.", "kN/m", "v_v1"),
            Output("edge_shear_b", "Vertical shear force at the other two edges.", "kN/m", "v_v2"),
            Output("corner_twist", "Twisting moment in the corner.", "kN*m/m", "m_t"),
            Output(
                "arch_pull_a",
                "Tension that the shell brings into the arch over the side a, from the corner to its middle.",
                "kN",
                "N_a",
            ),
            Output("arch_pull_b", "The same for the arch over the side b.", "kN", "N_b"),
            Output(
                "corner_stress", "Shear stress in the corner. The main tension at 45° has the same size.", "MPa", "τ_c"
            ),
            Output("curvature_a", "Curvature along x.", "1/m", "κ_1"),
            Output("curvature_b", "Curvature along y.", "1/m", "κ_2"),
            Output("edge_length_a", "Characteristic length along x.", "m", "C_1"),
            Output("edge_length_b", "Characteristic length along y.", "m", "C_2"),
        ),
        formulas=(
            "κ_1 = 8·f_a/a², κ_2 = 8·f_b/b²",
            "κ_1·n_1 + κ_2·n_2 = −q_z, n_1 = φ_yy, n_2 = φ_xx, v = −φ_xy, φ = 0 on all edges",
            "C_1 = 0.76·√(t/κ_2), C_2 = 0.76·√(t/κ_1), a/C_1 and b/C_2 ≥ 9",
            "m_1 = q_z·C_1²/2·e^(−ξ)·sin(ξ) with ξ = π/4, and m_2 with C_2",
            "v_v1 = q_z·C_1/2, v_v2 = q_z·C_2/2",
            "v_ct = 2·q_z/(π·κ_1·κ_2)·[(κ_1 + κ_2)/2·(ln(√(8·t/(√(3·κ_1·κ_2)·(a² + b²)))) − 0.5772) + (κ_1 − κ_2)/2·(a² − b²)/(a² + b²)]",
            "m_t = q_z·t/(4·√(3·κ_1·κ_2))",
            "N_b = sum of v over half of the edge x = 0, N_a over half of the edge y = b/2",
        ),
        assumptions=(
            "Thin shell without ribs and without cracks. The edge arches are stiff in their own plane and soft across it.",
            "The surface is a parabola that moves along another parabola.",
            "The membrane forces come from a series and not from the tables of annex B. The code uses the same theory.",
        ),
        limitations=(
            SCOPE_SHELL,
            "In the copy that was read, equation 6.2.3-15 has κ_1 + κ_2 without the factor 1/2. For equal curvatures it must agree with 6.2.3-14, and that needs the factor. It is used here.",
            "Check the shell against buckling, and the arches for these pulls.",
            "No point loads, no wind and no uneven snow.",
        ),
        sources=(
            jgj22("6.1.2, 6.2.2 to 6.2.4 and annex B", "Forces of shallow shells with two curvatures."),
            statics,
        ),
        related=(
            "mechanical/R-9301",
            "mechanical/R-9303",
            "mechanical/R-9307",
        ),
        formula=_formula,
    )
)
