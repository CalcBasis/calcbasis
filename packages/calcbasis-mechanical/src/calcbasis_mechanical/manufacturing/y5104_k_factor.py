"""mechanical/Y-5104 — k-factor of a bend by rule or from a test bend."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FAB_K, FOLD, k_factor, need, scope_error

CALC_ID = "mechanical/Y-5104"


_TEST = ("flat_length", "flange_a", "flange_b")


def _formula(v, ctx):
    thick, radius, theta = v["thickness"], v["inside_radius"], math.radians(v["bend_angle"])
    corner = 2.0 * (radius + thick) * math.tan(theta / 2.0)
    rule = k_factor(radius / thick)
    value = rule
    if any(v[n] is not None for n in _TEST):
        need(CALC_ID, v, _TEST, "a test bend")
        allowance = v["flat_length"] - v["flange_a"] - v["flange_b"] + corner
        value = (allowance / theta - radius) / thick
        if not 0.0 <= value <= 0.6:
            raise scope_error(
                CALC_ID,
                f"the test bend gives a K-factor of {value:.3g}, which no bend has.",
                "Measure the flanges to the outer corner and check radius and angle.",
            )
        if abs(value - rule) > 0.1:
            ctx.warn("far_from_rule", "The test bend is far from the rule: measure the inside radius again.")
    allowance = theta * (radius + value * thick)
    return {
        "k_factor": value,
        "rule_k_factor": rule,
        "neutral_radius": radius + value * thick,
        "bend_allowance": allowance,
        "bend_deduction": corner - allowance,
        "radius_ratio": radius / thick,
    }


register(
    Calculation(
        id=CALC_ID,
        name="K-factor of a bend by rule or from a test bend",
        version="1.0.0",
        summary="Position of the neutral line in a bend from the ratio of inside radius to thickness, or from the measured sizes of a test bend, with the bend allowance and the bend deduction.",
        keywords=(
            "K-factor",
            "neutral line",
            "bend allowance",
            "test bend",
            "K系数",
            "中性层",
            "折弯系数",
            "试折",
        ),
        inputs=(
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("inside_radius", "Inside radius of the bend.", unit="mm", symbol="R", hard_min=0.0),
            Param(
                "bend_angle",
                "Angle through which the sheet is bent (0° is flat).",
                unit="deg",
                symbol="θ",
                required=False,
                default=90.0,
                default_reason="square bend",
                hard_max=179.0,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flat_length",
                "Flat length of the test piece before bending.",
                unit="mm",
                symbol="L_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_a",
                "First flange after bending, measured to the outer corner.",
                unit="mm",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_b",
                "Second flange after bending, measured to the outer corner.",
                unit="mm",
                symbol="B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("k_factor", "K-factor: distance of the neutral line from the inside over the thickness.", "1", "K"),
            Output("rule_k_factor", "K-factor by the rule for air forming.", "1", "K_r"),
            Output("neutral_radius", "Radius of the neutral line.", "mm", "ρ"),
            Output("bend_allowance", "Length of the neutral line in the bend.", "mm", "BA"),
            Output("bend_deduction", "Amount to take off the sum of the outer flange lengths.", "mm", "BD"),
            Output("radius_ratio", "Inside radius over thickness.", "1", "r"),
        ),
        formulas=(
            "K_r = min(0.5, (4 − π)/π + (0.5 − (4 − π)/π)/3·R/t)",
            "BA = θ·(R + K·t)",
            "BD = 2·(R + t)·tan(θ/2) − BA",
            "K = ((L_0 − A − B + 2·(R + t)·tan(θ/2))/θ − R)/t (test)",
        ),
        assumptions=(
            "The bend is a circular arc of the inside radius given.",
            "The rule holds for air forming of mild steel.",
        ),
        limitations=(
            "Bottoming and coining move the neutral line further in.",
            "An error of 0.1 mm in the test piece changes the K-factor of thin sheet a lot: use sheet from the same coil and measure well.",
        ),
        sources=(
            FAB_K,
            FOLD,
        ),
        related=(
            "mechanical/Y-5105",
            "mechanical/Y-5110",
            "mechanical/Y-5108",
        ),
        formula=_formula,
    )
)
