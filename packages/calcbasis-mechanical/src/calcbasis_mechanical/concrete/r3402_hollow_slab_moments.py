"""mechanical/R-3402 — Moments of a hollow slab on stiff edges (JGJ/T 268)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._plate import Plate
from ._voided import SCOPE_VOIDED, jgj268, tube_unit
from .r3101_two_way_elastic_slab import plate_theory

CALC_ID = "mechanical/R-3402"
SIDES = ("edge_left", "edge_right", "edge_bottom", "edge_top")


def _largest(plate: Plate, which: int) -> float:
    """Largest value inside the slab, by a grid that closes in on it."""
    best = max(
        (plate.at(i * plate.a / 8.0, j * plate.b / 8.0)[which], i / 8.0, j / 8.0)
        for i in range(1, 8)
        for j in range(1, 8)
    )
    step = 1.0 / 16.0
    while step > 1.0 / 600.0:
        _, x0, y0 = best
        near = [(x0 + i * step, y0 + j * step) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
        found = max(
            (plate.at(x * plate.a, y * plate.b)[which], x, y) for x, y in near if 0.0 < x < 1.0 and 0.0 < y < 1.0
        )
        if found[0] > best[0] * (1.0 + 1e-12):
            best = found
        else:
            step /= 2.0
    return best[0]


def _formula(v, ctx):
    h, along, across = v["thickness"], v["span_along"], v["span_across"]
    ratio = max(along, across) / min(along, across)
    if ratio > 3.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the long side is {ratio:.3g} times the short side. From 3 on it is a one-way slab (5.2.2).",
            hint="Design it as a one-way slab across the short side.",
        )
    width, _, inertia, k = tube_unit(CALC_ID, h, v["tube_diameter"], v["rib"])
    if width > 2.0 * h * (1.0 + 1e-9):
        ctx.warn("wide_ribs", "The ribs should be closer than twice the slab thickness to count as a slab (5.2.1).")
    if ratio > 2.0 * (1.0 + 1e-9):
        ctx.warn(
            "long_slab",
            "The long side is more than twice the short side. The slab mostly carries across the short side.",
        )
    fixed = tuple(v[side] == "fixed" for side in SIDES)
    poisson = 0.2 * math.sqrt(k)
    turned = across / k**0.25
    plate = Plate(along, turned, fixed, v["load"], poisson)
    stiffness = 1e6 * v["modulus"] * inertia / width / 1e9 / (1.0 - poisson**2)  # kN·m
    result = {
        "moment_along": _largest(plate, 1),
        "moment_across": math.sqrt(k) * _largest(plate, 2),
        "deflection": 1000.0 * _largest(plate, 0) / stiffness,
        "across_factor": k,
        "equal_span": turned,
        "equal_poisson": poisson,
        "stiffness_along": stiffness,
    }
    for name, sides, factor in (("support_along", (0, 1), 1.0), ("support_across", (2, 3), math.sqrt(k))):
        held = [side for side in sides if fixed[side]]
        if held:
            result[name] = factor * max(-plate.edge_moment(side, i / 40.0) for side in held for i in range(1, 40))
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Moments of a hollow slab on stiff edges (JGJ/T 268)",
        version="1.0.0",
        summary="Moments and elastic deflection of a hollow slab with round tubes on four stiff edges. The slab is stiffer along the tubes, so it is turned into an equal plain slab, solved by plate theory and turned back, to JGJ/T 268.",
        keywords=(
            "hollow floor",
            "voided slab",
            "orthotropic plate",
            "two-way slab",
            "equivalent isotropic slab",
            "void tubes",
            "空心楼盖",
            "拟板法",
            "正交各向异性板",
            "双向板弯矩",
            "填充管",
            "JGJ/T 268",
        ),
        inputs=(
            positive("span_along", "Span along the tubes.", "m", "l_x"),
            positive("span_across", "Span across the tubes.", "m", "l_y"),
            positive(
                "load",
                "Even load on the slab. Use the design value for the moments and the characteristic one for the deflection.",
                "kPa",
                "q",
            ),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("tube_diameter", "Outer diameter of the tubes.", "mm", "D"),
            positive("rib", "Clear distance between two tubes.", "mm", "b_w"),
            Param(
                "edge_left",
                "Support of the edge at the start of the tubes.",
                kind="choice",
                choices=("simple", "fixed"),
                default="simple",
                default_reason="an edge that can turn",
            ),
            Param(
                "edge_right",
                "Support of the edge at the end of the tubes.",
                kind="choice",
                choices=("simple", "fixed"),
                default="simple",
                default_reason="an edge that can turn",
            ),
            Param(
                "edge_bottom",
                "Support of the edge along the first tube.",
                kind="choice",
                choices=("simple", "fixed"),
                default="simple",
                default_reason="an edge that can turn",
            ),
            Param(
                "edge_top",
                "Support of the edge along the last tube.",
                kind="choice",
                choices=("simple", "fixed"),
                default="simple",
                default_reason="an edge that can turn",
            ),
            Param(
                "modulus",
                "Elastic modulus of the concrete.",
                unit="GPa",
                symbol="E_c",
                default=30.0,
                default_reason="C30",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("moment_along", "Largest moment in the span along the tubes, per metre.", "kN*m/m", "M_x"),
            Output("moment_across", "Largest moment in the span across the tubes, per metre.", "kN*m/m", "M_y"),
            Output("support_along", "Largest moment at a fixed edge across the ends of the tubes.", "kN*m/m", "M_ex"),
            Output("support_across", "Largest moment at a fixed edge beside the tubes.", "kN*m/m", "M_ey"),
            Output("deflection", "Largest elastic deflection, without cracks and creep.", "mm", "f"),
            Output("across_factor", "Stiffness across the tubes over that along them.", "1", "k"),
            Output("equal_span", "Span across the tubes of the equal plain slab.", "m", "l_y1"),
            Output("equal_poisson", "Poisson's ratio of the equal plain slab.", "1", "ν_1"),
            Output("stiffness_along", "Bending stiffness along the tubes, per metre.", "kN*m", "D_x"),
        ),
        formulas=(
            "k = E_y/E_x from Table 4.2.2, E_x = I_a/I_0·E_c",
            "l_x1 = l_x, l_y1 = l_y/k^(1/4), ν_1 = 0.2·√k",
            "M_x1, M_y1, f_1 of the plain slab l_x1 × l_y1 from plate theory",
            "M_x = M_x1, M_y = √k·M_y1, f = f_1",
            "D_x = E_x·h³/(12·(1 − ν_1²))",
        ),
        assumptions=(
            "The slab is thin, has no cracks, and its edges do not sink.",
            "A fixed edge does not turn. A simple edge turns freely, and its corners are held down.",
        ),
        limitations=(
            SCOPE_VOIDED,
            "In the copy that was read, equation C.0.2-2 shows l_y1 = k^(1/4)·l_y without a minus sign. The plate equation, and the rule for point loads in the same clause, need k^(−1/4), and that is used here.",
            "In the strips along the edges, one quarter of the short span wide, half of the span moment is enough (5.2.5).",
            "Slabs with boxes that have the same stiffness in both directions follow R-3101 with the modulus of R-3401.",
            "The deflection with cracks and creep is several times larger (R-3109).",
        ),
        sources=(
            jgj268("4.2.2, 5.2.2 to 5.2.5 and appendix C", "Equal plain slab and design moments."),
            plate_theory,
        ),
        related=(
            "mechanical/R-3401",
            "mechanical/R-3101",
            "mechanical/R-3404",
        ),
        formula=_formula,
    )
)
