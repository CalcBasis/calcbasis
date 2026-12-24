"""mechanical/C-1310 — Stress in the ground from piles (Mindlin, Geddes)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, jgj94, positive
from ._mindlin import pile

CALC_ID = "mechanical/C-1310"


def _formula(v, ctx):
    length, diameter, z = v["pile_length"], v["pile_diameter"], v["depth"]
    tip, even = v["tip_share"], v["even_share"]
    rising = 1.0 - tip - even
    if rising < -1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tip_share and even_share add up to more than 1.",
            hint="The rest of the load is the part of the shaft resistance that grows with the depth.",
        )
    if diameter >= length / 5.0:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the pile is shorter than 5 diameters.", hint="Treat it as a deep footing."
        )
    sums = [0.0, 0.0, 0.0]
    for row in v["piles"]:
        r = row["distance"]
        beside, below = r - diameter / 2.0, z - length
        if beside < 0.0 and below < 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the point lies inside a pile (distance {r:.4g} m, depth {z:.4g} m).",
                hint="Take a point below the tip, or beside the pile.",
            )
        if math.hypot(max(beside, 0.0), max(below, 0.0)) < 0.1 * diameter * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the point is closer than a tenth of the diameter to a pile.",
                hint="The elastic solution has no meaning at the surface of the pile. Move the point away.",
            )
        for i, factor in enumerate(pile(z / length, r / length, diameter / 2.0 / length, v["poisson"])):
            sums[i] += row["count"] * factor
    unit = v["pile_load"] / length**2
    parts = (tip * unit * sums[0], even * unit * sums[1], max(rising, 0.0) * unit * sums[2])
    return {
        "stress": sum(parts),
        "tip_stress": parts[0],
        "even_shaft_stress": parts[1],
        "rising_shaft_stress": parts[2],
        "tip_factor": sums[0],
        "even_shaft_factor": sums[1],
        "rising_shaft_factor": sums[2],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stress in the ground from piles (Mindlin, Geddes)",
        version="1.0.0",
        summary="Vertical stress at a point below or beside loaded piles, from the tip and the shaft resistance, by the Mindlin solution of GB 50007 Appendix R and JGJ 94 Appendix F.",
        keywords=(
            "桩下面软土层的附加应力",
            "stress on a deep clay layer below piles",
            "Mindlin stress",
            "Geddes",
            "pile stress",
            "stress below pile tip",
            "deep load",
            "pile group stress",
            "influence factor",
            "明德林应力",
            "Mindlin解",
            "桩端附加应力",
            "桩侧摩阻力附加应力",
            "桩基沉降应力",
            "盖得斯",
            "GB 50007",
            "JGJ 94",
        ),
        inputs=(
            positive(
                "pile_load",
                "Load of one pile that adds to the stress in the ground (quasi-permanent load for settlement).",
                "kN",
                "Q",
            ),
            positive("pile_length", "Length of the pile in the ground.", "m", "l"),
            positive(
                "pile_diameter",
                "Diameter of the pile; for a square pile the diameter of a circle of the same area.",
                "m",
                "d",
            ),
            Param(
                "tip_share", "Share of the load that the tip carries.", unit="1", symbol="α", hard_min=0.0, hard_max=1.0
            ),
            Param(
                "even_share",
                "Share of the load that shaft resistance of the same size over the whole length carries.",
                unit="1",
                symbol="β",
                default=0.0,
                default_reason="GB 50007, R.0.4: shaft resistance of friction piles may be taken as growing with the depth",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "poisson",
                "Poisson's ratio of the soil.",
                unit="1",
                symbol="ν",
                default=0.35,
                default_reason="the usual value for settlement of piles; the tables of JGJ 94 use it too",
                hard_min=0.0,
                hard_max=0.499,
            ),
            positive("depth", "Depth of the point below the top of the pile.", "m", "z"),
            Param(
                "piles",
                "Piles that load the point: distance from the pile axis to the point, and number of piles at this distance.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    Param("distance", "Distance between the axis and the point.", unit="m", symbol="r", hard_min=0.0),
                    Param("count", "Number of piles at this distance.", unit="1", symbol="n_p", hard_min=0.0),
                ),
            ),
        ),
        outputs=(
            Output("stress", "Vertical stress from all piles; compression is positive.", "kPa", "σ_z"),
            Output("tip_stress", "Part from the tips.", "kPa", "σ_zp"),
            Output("even_shaft_stress", "Part from the even shaft resistance.", "kPa", "σ_z1"),
            Output("rising_shaft_stress", "Part from the shaft resistance that grows with the depth.", "kPa", "σ_z2"),
            Output("tip_factor", "Sum of the factors for the tips.", "1", "I_p"),
            Output("even_shaft_factor", "Sum of the factors for the even shaft resistance.", "1", "I_s1"),
            Output("rising_shaft_factor", "Sum of the factors for the growing shaft resistance.", "1", "I_s2"),
        ),
        formulas=(
            "σ_z = σ_zp + σ_z1 + σ_z2",
            "σ_zp = α·Q/l²·I_p, σ_z1 = β·Q/l²·I_s1, σ_z2 = (1 − α − β)·Q/l²·I_s2",
            "I_p, I_s1, I_s2 = Σ n_p·I(z/l, r/l, d/l), Mindlin stress of a load of 1 over 1/l²",
            "I_p: load spread over the base; I_s1, I_s2: load on the surface of the shaft",
        ),
        assumptions=(
            "The ground is elastic and uniform, also around the pile.",
            "All piles are alike and carry the same load.",
            "The tip resistance is even over the base.",
        ),
        limitations=(
            SCOPE,
            "Close to the tip and the shaft the soil yields, so the values there are only elastic ones.",
            "The readable copy of GB 50007 has a plus sign before the F⁵ term of I_s1. Integration of the Mindlin solution and JGJ 94 (F.0.2-2) show that it must be minus, as used here.",
            "For the settlement of a group see mechanical/C-6701.",
        ),
        sources=(
            gb50007("Appendix R, R.0.4", "Stress from tip and shaft resistance."),
            jgj94("Appendix F", "Factors with the diameter of the pile, and their tables."),
        ),
        related=(
            "mechanical/C-1303",
            "mechanical/C-6701",
            "mechanical/C-6706",
        ),
        formula=_formula,
    )
)
