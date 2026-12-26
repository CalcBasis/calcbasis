"""mechanical/X-1506 — Henry constant in a mixed solvent."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-1506"


THEORY = own(
    "Henry constant in a mixture of solvents",
    "The excess chemical potential of the dilute gas is taken as linear in the composition of the solvent.",
)


def _formula(v, ctx):
    rows = v["solvents"]
    shares = [row["fraction"] for row in rows]
    if abs(sum(shares) - 1.0) > 1e-6:
        raise value_error(CALC_ID, "the mole fractions of the solvents must add up to 1.", "Count without the gas.")
    log = sum(x * math.log(row["henry_constant"]) for x, row in zip(shares, rows, strict=True))
    log += v["interaction"] * shares[0] * shares[1]
    constant = math.exp(log)
    out = {
        "henry_constant": constant,
        "linear_constant": sum(x * row["henry_constant"] for x, row in zip(shares, rows, strict=True)),
    }
    if v["partial_pressure"] is not None:
        dissolved = v["partial_pressure"] / constant
        if dissolved >= 0.5:
            raise scope_error(CALC_ID, "half of the liquid or more would be gas.", "Henry's law needs a dilute gas.")
        if dissolved > 0.05:
            ctx.warn("not_dilute", "More than 5 % of the liquid is gas: Henry's law becomes inexact.")
        out["dissolved_fraction"], out["dissolved_ratio"] = dissolved, dissolved / (1.0 - dissolved)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas solubility in a mixture of solvents: Henry constant from the pure solvents",
        version="1.0.0",
        summary=(
            "Henry constant of a gas in a mixture of solvents from the constants in the pure ones, with the gas "
            "that dissolves at a given partial pressure and the solvent that holds back the most."
        ),
        keywords=(
            "Henry constant mixed solvent",
            "gas solubility solvent mixture",
            "Henry law solvent blend",
            "logarithmic mixing rule Henry",
            "混合溶剂 亨利常数",
            "混合溶剂 气体溶解度",
            "亨利系数 混合",
            "溶剂 掺混",
            "对数 混合规则",
        ),
        inputs=(
            Param(
                "solvents",
                "The solvents without the gas.",
                kind="table",
                min_rows=2,
                max_rows=6,
                fields=(
                    fraction("fraction", "Mole fraction of the solvent, counted without the gas.", "x_j"),
                    positive("henry_constant", "Henry constant p/x of the gas in this pure solvent.", "kPa", "H_j"),
                ),
            ),
            positive("partial_pressure", "Partial pressure of the gas above the liquid.", "kPa", "p", required=False),
            Param(
                "interaction",
                "Correction from a measurement for the first two solvents: ln H gets b·x_1·x_2 added.",
                unit="1",
                symbol="b",
                default=0.0,
                default_reason="solvents mix as an ideal liquid",
                hard_min=-20.0,
                hard_max=20.0,
            ),
        ),
        outputs=(
            Output("henry_constant", "Henry constant p/x of the gas in the mixture.", "kPa", "H_m"),
            Output("linear_constant", "Constant from a plain average, for comparison.", "kPa", "H_a"),
            Output("dissolved_fraction", "Mole fraction of the gas in the liquid.", "1", "x_g"),
            Output("dissolved_ratio", "Dissolved gas for each mole of solvent.", "1", "X_g"),
        ),
        formulas=(
            "ln H_m = Σ x_j·ln H_j + b·x_1·x_2",
            "H_a = Σ x_j·H_j",
            "x_g = p/H_m, X_g = x_g/(1 − x_g)",
        ),
        assumptions=(
            (
                "The gas is dilute in the liquid. The solvents form an ideal mixture with each other; the number b "
                "carries what differs from it."
            ),
        ),
        limitations=(
            (
                "Water with alcohols and other strongly unequal pairs can differ by a factor of two or more. Measure "
                "one mixture and enter b."
            ),
            "Not for gases that react with a solvent.",
        ),
        sources=(THEORY,),
        related=(
            "mechanical/X-1502",
            "mechanical/X-1501",
            "mechanical/X-5009",
        ),
        formula=_formula,
    )
)
