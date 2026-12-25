"""mechanical/A-9108 — thin aluminium sheet to SP 128.13330."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, bad, choice, load, need, outside, passes, positive
from ._sp128 import SP_NOTE, SP_YOUNG, STRENGTH, sp128

CALC_ID = "mechanical/A-9108"
FACE = (  # table 36: b/a, k_loc
    (0.4, 5.22),
    (0.5, 5.15),
    (0.6, 5.10),
    (0.7, 5.05),
    (0.8, 5.00),
    (0.9, 4.95),
    (1.0, 4.88),
    (1.1, 4.84),
    (1.2, 4.80),
    (1.4, 4.72),
)
PLASTIC = (  # table 37: elastic stress over R, factor
    (0.7, 1.00),
    (0.8, 0.86),
    (1.0, 0.76),
    (1.2, 0.67),
    (1.4, 0.61),
    (1.6, 0.56),
    (1.8, 0.52),
    (2.0, 0.48),
    (2.5, 0.41),
    (3.0, 0.35),
)
ANGLES = (45.0, 60.0, 75.0, 90.0)
SWELL = {  # table 35: b/a, factor on the deflection at the four angles
    0.5: (1.25, 1.30, 1.40, 1.50),
    1.0: (1.20, 1.25, 1.35, 1.45),
    1.5: (1.15, 1.20, 1.30, 1.40),
    2.0: (1.10, 1.14, 1.20, 1.30),
}


def _between(points, x):
    if x <= points[0][0]:
        return points[0][1]
    for (x1, y1), (x2, y2) in zip(points, points[1:], strict=False):
        if x <= x2:
            return y1 + (y2 - y1) * (x - x1) / (x2 - x1)
    return points[-1][1]


def _elastic(v):
    thickness, action = v["thickness"], v["action"]
    if v["profile"] == "wavy":
        return (0.22 if action == "bending" else 0.12) * SP_YOUNG * thickness / need(
            v, "wave_radius", "A wavy sheet"
        ), None
    flat, side = need(v, "flat_width", "A trapezoidal sheet"), need(v, "side_width", "A trapezoidal sheet")
    if action == "compression":
        return 3.6 * SP_YOUNG * (thickness / max(flat, side)) ** 2, None
    ratio = side / flat
    if not FACE[0][0] - EPS <= ratio <= FACE[-1][0] + EPS:
        raise outside(CALC_ID, "table 36 holds for side to flat ratios from 0.4 to 1.4.", "Change the profile.")
    factor = _between(FACE, ratio)
    return factor * SP_YOUNG * (thickness / flat) ** 2, factor


def _formula(v, ctx):
    strength = v["design_strength"]
    out = {"working_strip": 1.16 * v["thickness"] * sqrt(SP_YOUNG / strength)}
    if v["profile"] == "flat":
        width = need(v, "sheet_width", "A flat sheet")
        out["working_width"] = min(width, 2.0 * out["working_strip"])
        if v["action"] == "bending":
            raise bad("A flat sheet has no rule for bending here.", "Use compression, or a profiled sheet.")
        out["limit_stress"] = strength
        out["average_strength"] = strength * out["working_width"] / width
        if v["stress"] is not None:
            out["utilization"] = v["stress"] / out["average_strength"]
            passes(ctx, out["utilization"], "The sheet")
        return out
    elastic, factor = _elastic(v)
    ratio = elastic / strength
    limit = strength if ratio >= PLASTIC[-1][0] else min(strength, elastic * _between(PLASTIC, ratio))
    out |= {"elastic_stress": elastic, "limit_stress": limit, "plasticity_factor": limit / elastic}
    if factor is not None:
        out["face_factor"] = factor
    if v["stress"] is not None:
        out["utilization"] = v["stress"] / limit
        passes(ctx, out["utilization"], "The sheet")
    if v["action"] == "bending":
        rise = 1.0
        if v["profile"] == "trapezoidal" and v["foam_core"] == "no":
            slope = need(v, "side_angle", "A trapezoidal sheet")
            share = v["side_width"] / v["flat_width"]
            if share < 0.5 * (1.0 - EPS):
                raise outside(CALC_ID, "table 35 begins at a side to flat ratio of 0.5.", "Change the profile.")
            row = [_between([(r, SWELL[r][i]) for r in SWELL], share) for i in range(4)]
            rise = _between(list(zip(ANGLES, row, strict=True)), slope)
        out["deflection_factor"] = rise
        if v["beam_deflection"] is not None:
            out["deflection"] = rise * v["beam_deflection"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thin flat, trapezoidal and corrugated aluminium sheet (Russian code SP 128)",
        version="1.0.0",
        summary=(
            "Working width of thin aluminium sheet and the stress at which the faces of a trapezoidal or wavy sheet buckle, by "
            "SP 128.13330.2016, with the rise in deflection of a trapezoidal sheet."
        ),
        keywords=(
            "SP 128.13330 thin aluminium sheet local buckling",
            "Russian code profiled aluminium sheet trapezoidal corrugated",
            "тонколистовой алюминий гофрированный лист СП 128",
            "местная устойчивость трапециевидный гофр алюминий",
            "俄标 铝合金 薄板 压型板 局部稳定",
            "俄罗斯规范 波纹铝板 有效宽度",
        ),
        inputs=(
            choice(
                "profile", "Sheet: flat (hinged along all edges), trapezoidal or wavy.", "flat", "trapezoidal", "wavy"
            ),
            choice(
                "action", "compression along the ribs over the whole section, or bending.", "compression", "bending"
            ),
            positive("thickness", "Thickness of the sheet.", "mm", "t"),
            STRENGTH,
            load("stress", "Largest compressive stress; for a flat sheet the mean stress.", "MPa", "σ", required=False),
            positive("sheet_width", "Flat sheet: width between its supported edges.", "mm", "w", required=False),
            positive("flat_width", "Trapezoidal: width of the compressed flat face.", "mm", "a", required=False),
            positive("side_width", "Trapezoidal: width of the inclined face.", "mm", "b", required=False),
            positive(
                "side_angle",
                "Trapezoidal sheet in bending: angle of the inclined face to the flat one.",
                "degree",
                "β",
                hard_min=45.0,
                hard_min_exclusive=False,
                hard_max=90.0,
                required=False,
            ),
            positive("wave_radius", "Wavy: radius of the waves.", "mm", "r", required=False),
            choice(
                "foam_core",
                "yes if a stiff foam is glued to the sheet. Then the deflection does not rise.",
                "no",
                "yes",
                default="no",
                default_reason="A bare sheet.",
            ),
            positive(
                "beam_deflection",
                "Deflection in bending from beam theory.",
                "mm",
                "f_0",
                required=False,
            ),
        ),
        outputs=(
            Output("limit_stress", "Compressive stress that the faces can carry.", "MPa", "σ_u"),
            Output("utilization", "Stress over that value.", "1", "U"),
            Output(
                "working_strip", "Width of sheet that works beside each supported edge.", "mm", "c", intermediate=True
            ),
            Output("working_width", "Flat sheet: width that works, both strips.", "mm", "w_e"),
            Output("average_strength", "Flat sheet: mean stress over the full width that it can carry.", "MPa", "σ_m"),
            Output("elastic_stress", "Elastic buckling stress of the faces.", "MPa", "σ_e"),
            Output("plasticity_factor", "Factor from the elastic value to the limit.", "1", "ζ"),
            Output("face_factor", "Buckling factor of the flat face, table 36.", "1", "k_loc"),
            Output("deflection_factor", "Factor on the deflection because the section flattens.", "1", "α"),
            Output("deflection", "Deflection with that factor.", "mm", "f"),
        ),
        formulas=(
            "c = 1.16·t·sqrt(E/R), E = 70 000 N/mm²",
            "w_e = min(w, 2·c), σ_m = R·w_e/w",
            "σ_e = k_loc·E·(t/a)² (trapezoidal, bending)",
            "σ_e = 3.6·E·(t/max(a, b))² (trapezoidal, compression)",
            "σ_e = 0.22·E·t/r (wavy, bending), 0.12·E·t/r (wavy, compression)",
            "σ_u = ζ·σ_e ≤ R, ζ from σ_e/R by table 37",
            "U = σ/σ_u, σ/σ_m for a flat sheet",
            "f = α·f_0, α from b/a and β by table 35",
        ),
        assumptions=(
            SP_NOTE,
            "Values between the rows of the tables are linear.",
            "Above σ_e/R = 3, where table 37 ends, the limit is the design strength.",
        ),
        limitations=(
            "Buckling of the whole sheet between its supports is a separate check, as for a column.",
            "The inclined faces over a support are not checked. The printed formula (83) for them is doubtful.",
            "Membranes and prestressed skins are not covered.",
        ),
        sources=(
            sp128("9.1, formulas (69), (74), (76) to (79), tables 35 to 37", "Thin sheet in compression and bending."),
        ),
        related=("mechanical/A-9101", "mechanical/A-9110", "mechanical/A-2406"),
        formula=_formula,
    )
)
