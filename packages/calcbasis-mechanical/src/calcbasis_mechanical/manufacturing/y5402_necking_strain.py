"""mechanical/Y-5402 — necking strains of a stretched sheet (Swift and Hill)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import INSTABILITY

CALC_ID = "mechanical/Y-5402"


def _formula(v, ctx):
    n, beta = v["hardening_exponent"], v["strain_ratio"]
    alpha = (2.0 * beta + 1.0) / (2.0 + beta)
    square = 1.0 - alpha + alpha**2
    diffuse = 2.0 * n * (2.0 - alpha) * square / ((1.0 + alpha) * (4.0 - 7.0 * alpha + 4.0 * alpha**2))
    out = {
        "stress_ratio": alpha,
        "diffuse_major": diffuse,
        "diffuse_effective": 2.0 * diffuse * math.sqrt((1.0 + beta + beta**2) / 3.0),
        "thickness_strain": -(1.0 + beta) * diffuse,
    }
    limit = diffuse
    if beta <= 0.0:
        limit = out["local_major"] = n / (1.0 + beta)
    if v["major_strain"] is not None:
        out["strain_use"] = v["major_strain"] / limit
        if out["strain_use"] > 1.0:
            ctx.warn("necking", "The strain is above the limit: the sheet necks.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Necking strains of a stretched sheet (Swift and Hill)",
        version="1.0.0",
        summary="Strains at which a sheet with the flow curve K·εⁿ starts a diffuse neck and a local neck for a constant ratio of the two strains.",
        keywords=(
            "diffuse necking",
            "local necking",
            "Swift",
            "Hill",
            "instability",
            "分散性失稳",
            "局部失稳",
            "颈缩应变",
        ),
        inputs=(
            Param(
                "hardening_exponent",
                "Hardening exponent of the flow curve K·εⁿ.",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "strain_ratio",
                "Minor over major true strain: -0.5 in uniaxial tension, 0 in plane strain, 1 in equal stretching.",
                symbol="β",
                hard_max=1.0,
                hard_min=-0.5,
            ),
            Param("major_strain", "Major true strain of the part.", symbol="ε_1", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("stress_ratio", "Minor over major stress.", "1", "α"),
            Output("diffuse_major", "Major strain at the diffuse neck.", "1", "ε_1d"),
            Output("diffuse_effective", "Effective strain at the diffuse neck.", "1", "ε_d"),
            Output("local_major", "Major strain at the local neck, for strain ratios up to 0.", "1", "ε_1l"),
            Output("thickness_strain", "Thickness strain at the diffuse neck.", "1", "ε_3d"),
            Output("strain_use", "Major strain over the governing limit.", "1", "u"),
        ),
        formulas=(
            "α = (2·β + 1)/(2 + β)",
            "ε_1d = 2·n·(2 − α)·(1 − α + α²)/((1 + α)·(4 − 7·α + 4·α²))",
            "ε_d = 2·ε_1d·√((1 + β + β²)/3)",
            "ε_1l = n/(1 + β), β ≤ 0",
        ),
        assumptions=(
            "Isotropic sheet that yields after von Mises, with the flow curve K·εⁿ and without strain rate effects.",
            "The strain ratio stays the same from start to end.",
        ),
        limitations=(
            "For positive strain ratios this theory knows no local neck. Real sheet stretches further than the diffuse limit there; use a measured forming limit curve.",
            "Strain rate hardening delays the neck in steel, and thickness raises the measured limits.",
        ),
        sources=(INSTABILITY,),
        related=(
            "mechanical/Y-5401",
            "mechanical/Y-5403",
            "mechanical/Y-5404",
        ),
        formula=_formula,
    )
)
