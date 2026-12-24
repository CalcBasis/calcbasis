"""mechanical/R-3407 — Grid of crossing beams under an even load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    SCOPE,
    statics,
)

CALC_ID = "mechanical/R-3407"


def _flexibility(length, parts, k, n):
    """Deflection over force for forces that follow the k-th sine wave, times EI."""
    step = length / parts
    x0 = n * step
    total = 0.0
    for i in range(1, parts):
        x = i * step
        near, far = min(x, x0), max(x, x0)
        rest = length - far
        total += math.sin(k * math.pi * i / parts) * rest * near * (length**2 - rest**2 - near**2) / (6.0 * length)
    return total / math.sin(k * math.pi * n / parts)


def _formula(v, ctx):
    a, b, na, nb = v["span_a"], v["span_b"], int(v["beams_a"]), int(v["beams_b"])
    if na > 20 or nb > 20:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at most 20 beams each way.",
            hint="A grid this fine works like a slab (mechanical/R-3101).",
        )
    step_a, step_b = a / (nb + 1), b / (na + 1)
    load = v["load"] * step_a * step_b
    rows, columns = range(1, na + 1), range(1, nb + 1)
    ia = v["inertia_a"]
    ib = v["inertia_b"] if v["inertia_b"] is not None else ia
    ei_a, ei_b = v["modulus"] * ia / 1e9, v["modulus"] * ib / 1e9  # kN.m2
    wave_a = {k: [math.sin(k * math.pi * i / (nb + 1)) for i in columns] for k in columns}
    wave_b = {k: [math.sin(k * math.pi * j / (na + 1)) for j in rows] for k in rows}

    def flex(length, parts, k):
        spot = next(n for n in range(1, parts) if abs(math.sin(k * math.pi * n / parts)) > 0.3)
        return _flexibility(length, parts, k, spot)

    soft_a = {k: flex(a, nb + 1, k) / ei_a for k in columns}
    soft_b = {k: flex(b, na + 1, k) / ei_b for k in rows}
    part_a = [[0.0] * nb for _ in rows]
    down = [[0.0] * nb for _ in rows]
    for k in columns:
        for m in rows:
            size = 4.0 * load / ((nb + 1) * (na + 1)) * sum(wave_a[k]) * sum(wave_b[m])
            w = size / (1.0 / soft_a[k] + 1.0 / soft_b[m])
            for j in range(na):
                for i in range(nb):
                    wave = w * wave_a[k][i] * wave_b[m][j]
                    down[j][i] += wave
                    part_a[j][i] += wave / soft_a[k]

    def beam(forces, length):
        step = length / (len(forces) + 1)
        end = sum(p * (length - (i + 1) * step) for i, p in enumerate(forces)) / length
        moment, shear, best = 0.0, end, 0.0
        for p in forces:
            moment += shear * step
            best = max(best, moment)
            shear -= p
        return best, max(end, -shear)

    along_a = [beam(row, a) for row in part_a]
    along_b = [beam([load - part_a[j][i] for j in range(na)], b) for i in range(nb)]
    deflection = max(max(row) for row in down)
    middle = part_a[na // 2][nb // 2] / load
    if step_a > 1.5 * step_b or step_b > 1.5 * step_a:
        ctx.warn(
            "uneven_panels",
            "The panels are far from square. The slab then loads the beams unevenly, and the forces at the crossings are less exact.",
        )
    return {
        "moment_a": max(m for m, _ in along_a),
        "moment_b": max(m for m, _ in along_b),
        "shear_a": max(s for _, s in along_a) + load / 4.0,
        "shear_b": max(s for _, s in along_b) + load / 4.0,
        "deflection": 1e3 * deflection,
        "node_load": load,
        "middle_share": 100.0 * middle,
        "spacing_a": step_b,
        "spacing_b": step_a,
        "single_moment": v["load"] * step_b * a**2 / 8.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Grid of crossing beams under an even load",
        version="1.0.0",
        summary="Moments, shear forces and deflection of a rectangular floor of crossing beams in two directions, simply supported at the walls, from equal deflections at every crossing.",
        keywords=(
            "grid beams",
            "waffle slab",
            "grillage",
            "crossing beams",
            "ribbed floor",
            "load sharing",
            "井字梁",
            "交叉梁",
            "密肋楼盖",
            "双向密肋板",
            "楼盖内力",
        ),
        inputs=(
            positive("span_a", "Length of the floor in direction a.", "m", "a"),
            positive("span_b", "Length in direction b.", "m", "b"),
            Param(
                "beams_a",
                "Number of beams that run along a, without the edge beams.",
                whole=True,
                unit="1",
                symbol="n_a",
                hard_min=1,
            ),
            Param(
                "beams_b",
                "Number of beams that run along b, without the edge beams.",
                whole=True,
                unit="1",
                symbol="n_b",
                hard_min=1,
            ),
            positive("load", "Even load with the weight of slab and beams.", "kPa", "q"),
            positive("inertia_a", "Second moment of area of a beam along a.", "mm**4", "I_a"),
            positive("inertia_b", "The same for a beam along b. Left out: as along a.", "mm**4", "I_b", False),
            positive("modulus", "Modulus of the concrete. Use a lower value for cracks and creep.", "MPa", "E_c"),
        ),
        outputs=(
            Output("moment_a", "Largest moment of the beams along a.", "kN*m", "M_a"),
            Output("moment_b", "Largest moment of the beams along b.", "kN*m", "M_b"),
            Output("shear_a", "Largest end shear of the beams along a.", "kN", "V_a"),
            Output("shear_b", "Largest end shear of the beams along b.", "kN", "V_b"),
            Output("deflection", "Largest deflection.", "mm", "w"),
            Output("node_load", "Load of one crossing.", "kN", "P"),
            Output(
                "middle_share",
                "Part of the load at the middle crossing that the beam along a carries.",
                "percent",
                "p_a",
            ),
            Output("spacing_a", "Spacing of the beams along a.", "m", "s_a"),
            Output("spacing_b", "Spacing of the beams along b.", "m", "s_b"),
            Output("single_moment", "Moment of a beam along a if it had to carry its strip alone.", "kN*m", "M_1"),
        ),
        formulas=(
            "s_a = b/(n_a + 1), s_b = a/(n_b + 1), P = q·s_a·s_b",
            "At each crossing: P = P_a + P_b, w_a = w_b",
            "w_a, w_b = deflections of simple beams of lengths a and b under their forces P_a and P_b",
            "Deflection at x of a simple beam from a force at y: w = P·(l − y)·x·(l² − (l − y)² − x²)/(6·E_c·I·l) for x ≤ y",
            "M_a, M_b from equilibrium of each beam",
            "V_a = end force from the crossings + P/4, V_b in the same way",
            "p_a = P_a/P at the middle, M_1 = q·s_a·a²/8",
        ),
        assumptions=(
            "All beams rest freely on stiff walls or edge beams.",
            "The beams do not twist each other. This is on the safe side for the moments in the spans.",
            "The slab loads act at the crossings. The share P/4 at each end is exact for square panels.",
        ),
        limitations=(
            SCOPE,
            "Between two crossings the load of the slab adds a small moment of its own.",
            "With fixed or continuous edges the moments are smaller in the span, and there are top moments at the edges.",
            "For ribs with a common slab use the T-section for I (mechanical/R-1409).",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-3101",
            "mechanical/R-3102",
            "mechanical/R-2002",
            "mechanical/R-1409",
        ),
        formula=_formula,
    )
)
