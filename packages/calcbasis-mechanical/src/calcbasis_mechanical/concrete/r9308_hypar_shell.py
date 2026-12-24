"""mechanical/R-9308 — Hyperbolic paraboloid shell with straight edges."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    statics,
)
from ._shell import jgj22

CALC_ID = "mechanical/R-9308"


def _formula(v, ctx):
    a, b, rise, t = v["length_a"], v["length_b"], v["rise"], v["thickness"]
    if rise > min(a, b) / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the shell is too steep for the theory of shallow shells.",
            hint="Use a rise of at most half of the shorter side of one unit.",
        )
    if rise > min(a, b) / 5.0:
        ctx.warn(
            "steep_shell",
            "JGJ 22, 8.2.3 allows the theory of shallow shells up to a rise of 1/5 of the shorter side. The own weight is then no longer even on the plan.",
        )
    q = v["load"]
    shear = q * a * b / (2.0 * rise)
    fy = STEEL[v["steel"]][1]
    long_a, long_b = math.hypot(a, rise), math.hypot(b, rise)
    stress = shear / t
    fc, ft = CONCRETE[v["concrete"]][0], CONCRETE[v["concrete"]][1]
    if stress > fc:
        ctx.warn("crushing", "The push along the diagonal is larger than the strength of the concrete.")
    if t < 80.0:
        ctx.warn("thin_shell", "JGJ 22, 8.1.3 advises at least 80 mm where point loads act.")
    double = 2.0 if v["edges"] == "shared" else 1.0
    force_a, force_b = shear * long_a, shear * long_b
    return {
        "shear": shear,
        "stress": stress,
        "utilization": 100.0 * stress / fc,
        "crack_ratio": 100.0 * stress / ft,
        "edge_bars": 1000.0 * shear / fy,
        "diagonal_bars": 1000.0 * shear / fy,
        "edge_force_a": double * force_a,
        "edge_force_b": double * force_b,
        "edge_beam_bars": 1000.0 * double * max(force_a, force_b) / fy,
        "unit_load": q * a * b,
        "twist": rise / (a * b),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hyperbolic paraboloid shell with straight edges",
        version="1.0.0",
        summary="Shear force in a concrete hypar shell with four straight edges under an even load, the pull and the push along its diagonals, the forces in its edge beams and the bars, from the theory of shells without bending.",
        keywords=(
            "hypar",
            "hyperbolic paraboloid",
            "saddle shell",
            "shell roof",
            "edge beam",
            "双曲抛物面",
            "扭壳",
            "薄膜剪力",
            "边梁轴力",
            "JGJ 22",
        ),
        inputs=(
            positive("length_a", "Side of one unit along x, on the plan.", "m", "a"),
            positive("length_b", "Side of one unit along y, on the plan.", "m", "b"),
            positive("rise", "Height of the raised corner above the plane of the other three corners.", "m", "f"),
            positive("thickness", "Thickness of the shell.", "mm", "t"),
            positive("load", "Even design load on the plan area, own weight included.", "kPa", "q"),
            CONCRETE_GRADE,
            BARS,
            Param(
                "edges",
                "outer: one unit brings its force into the edge beam. shared: two units meet at the beam, as at the ridge of a roof of four units.",
                kind="choice",
                choices=("outer", "shared"),
                default="outer",
                default_reason="one unit",
            ),
        ),
        outputs=(
            Output(
                "shear",
                "Shear force in the shell, the same everywhere. The diagonals carry a push and a pull of the same size.",
                "kN/m",
                "v",
            ),
            Output("stress", "Stress from it.", "MPa", "σ"),
            Output("utilization", "Push over the strength of the concrete.", "percent", "η"),
            Output("crack_ratio", "Pull over the design tensile strength of the concrete.", "percent", "η_t"),
            Output("edge_bars", "Bars along each of the two edge directions, per metre.", "mm**2/m", "A_x"),
            Output("diagonal_bars", "Or bars along the pulled diagonal alone, per metre.", "mm**2/m", "A_d"),
            Output("edge_force_a", "Largest force in the edge beam over the side a.", "kN", "N_a"),
            Output("edge_force_b", "Largest force in the edge beam over the side b.", "kN", "N_b"),
            Output("edge_beam_bars", "Bars of the edge beam if its force is a pull.", "mm**2", "A_e"),
            Output("unit_load", "Whole load of one unit.", "kN", "Q"),
            Output("twist", "Twist of the surface.", "1/m", "c"),
        ),
        formulas=(
            "z = f·x·y/(a·b), c = f/(a·b)",
            "v = q/(2·c) = q·a·b/(2·f)",
            "σ = v/t, η = σ/f_c, η_t = σ/f_t",
            "N_a = m_e·v·√(a² + f²), N_b = m_e·v·√(b² + f²), m_e = 1 outer, 2 shared",
            "A_x = A_d = v/f_y, A_e = max(N_a, N_b)/f_y",
            "Q = q·a·b",
        ),
        assumptions=(
            "The shell is thin and carries the load without bending. The edge beams carry only forces along their axis.",
            "The load is even on the plan. For a flat shell, the own weight is close to that.",
        ),
        limitations=(
            "Follows shell theory. JGJ 22-2012 gives the shapes and limits, and asks for a finite element model in general.",
            "Whether an edge beam is pushed or pulled depends on where the supports stand. The own weight of the edge beams bends them, and the shell also bends near them.",
            "The push along the diagonal can make a flat shell buckle. Check that with a model.",
            "The low corners push outwards. Use a tie or a foundation that takes the push.",
        ),
        sources=(
            jgj22("8.1.1 to 8.2.3", "Shapes and limits of hypar shells."),
            statics,
        ),
        related=(
            "mechanical/R-9305",
            "mechanical/R-9306",
            "mechanical/R-9307",
        ),
        formula=_formula,
    )
)
