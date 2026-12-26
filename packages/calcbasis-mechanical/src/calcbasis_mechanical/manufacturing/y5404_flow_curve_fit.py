"""mechanical/Y-5404 — hardening exponent and strength coefficient from tensile data."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FIT, scope_error

CALC_ID = "mechanical/Y-5404"


def _formula(v, ctx):
    xs, ys = [], []
    for row in v["points"]:
        strain, stress = row["strain"] / 100.0, row["stress"]
        if v["data_kind"] == "engineering":
            strain, stress = math.log1p(strain), stress * (1.0 + strain)
        xs.append(math.log(strain))
        ys.append(math.log(stress))
    count = len(xs)
    middle_x, middle_y = sum(xs) / count, sum(ys) / count
    spread = sum((x - middle_x) ** 2 for x in xs)
    if spread < 1e-12:
        raise scope_error(CALC_ID, "all points have the same strain.", "Use points spread over the curve.")
    n = sum((x - middle_x) * (y - middle_y) for x, y in zip(xs, ys, strict=True)) / spread
    if n <= 0.0:
        raise scope_error(CALC_ID, "the stress does not rise with the strain.", "Leave out points after the neck.")
    shift = middle_y - n * middle_x
    rest = [y - shift - n * x for x, y in zip(xs, ys, strict=True)]
    total = sum((y - middle_y) ** 2 for y in ys)
    strength = math.exp(shift)
    if max(xs) > math.log(n) + 1e-6:
        ctx.warn(
            "after_neck", "Some points lie beyond the greatest load of the curve: check whether the neck had begun."
        )
    if count == 2:
        ctx.warn("two_points", "Two points always fit: take more to see how good the curve is.")
    return {
        "hardening_exponent": n,
        "strength_coefficient": strength,
        "fit_quality": 1.0 - sum(r * r for r in rest) / total,
        "largest_deviation": 100.0 * max(abs(math.expm1(-r)) for r in rest),
        "uniform_strain": 100.0 * math.expm1(n),
        "tensile_strength": strength * (n / math.e) ** n,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hardening exponent and strength coefficient from tensile data",
        version="1.0.0",
        summary="Fits the flow curve K·εⁿ to points of a tensile test by least squares on the logarithms and gives the fit, uniform strain and tensile strength that follow from it.",
        keywords=(
            "hardening exponent",
            "strength coefficient",
            "n-value",
            "Hollomon",
            "硬化指数",
            "强度系数",
            "n 值",
            "流动应力曲线",
        ),
        inputs=(
            Param(
                "data_kind", "Kind of stress and strain in the table.", kind="choice", choices=("engineering", "true")
            ),
            Param(
                "points",
                "Points between yield and the greatest load.",
                kind="table",
                fields=(
                    Param("strain", "Strain.", unit="percent", symbol="x_i", hard_min=0.0, hard_min_exclusive=True),
                    Param("stress", "Stress.", unit="MPa", symbol="s_i", hard_min=0.0, hard_min_exclusive=True),
                ),
                min_rows=2,
                max_rows=50,
            ),
        ),
        outputs=(
            Output("hardening_exponent", "Hardening exponent.", "1", "n"),
            Output("strength_coefficient", "Strength coefficient.", "MPa", "K"),
            Output("fit_quality", "Coefficient of determination of the straight line.", "1", "R²"),
            Output("largest_deviation", "Largest deviation of a point from the curve.", "percent", "Δ_max"),
            Output("uniform_strain", "Engineering strain at the greatest load after the curve.", "percent", "A_g"),
            Output("tensile_strength", "Tensile strength after the curve.", "MPa", "σ_b"),
        ),
        formulas=(
            "σ = K·εⁿ, ln σ = ln K + n·ln ε",
            "ε = ln(1 + e), σ = s·(1 + e)",
            "A_g = exp(n) − 1, σ_b = K·(n/e)ⁿ",
        ),
        assumptions=(
            "Uniaxial tension at constant temperature and speed.",
            "Elastic strains are small beside the plastic strains.",
        ),
        limitations=(
            "Leave out the yield plateau and everything after the greatest load.",
            "The exponent changes with the range of strain that is fitted; standards name the range.",
            "Many steels with fine grain follow other curves better.",
        ),
        sources=(FIT,),
        related=(
            "mechanical/Y-5403",
            "mechanical/Y-5402",
            "mechanical/Y-6001",
            "mechanical/Y-6102",
        ),
        formula=_formula,
    )
)
