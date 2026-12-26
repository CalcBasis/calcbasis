"""mechanical/Y-5401 — lowest point of the forming limit curve (Keeler)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import KEELER

CALC_ID = "mechanical/Y-5401"


def _formula(v, ctx):
    limit = (23.3 + 14.13 * v["thickness"]) / 21.0 * v["hardening_exponent"]
    if v["thickness"] > 3.0:
        ctx.warn("too_thick", "The equation is only reliable up to 3 mm; for thicker sheet it can be far too high.")
    out = {"limit_true": math.log1p(limit), "limit_engineering": 100.0 * limit}
    if v["major_strain"] is not None:
        out["margin"] = out["limit_engineering"] - v["major_strain"]
        out["strain_use"] = v["major_strain"] / out["limit_engineering"]
        if out["margin"] < 0.0:
            ctx.warn("over_limit", "The measured strain is above the limit: expect a neck or a split.")
        elif out["margin"] < 10.0:
            ctx.warn("small_margin", "Less than 10 points are left to the limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lowest point of the forming limit curve (Keeler)",
        version="1.0.0",
        summary="Plane strain limit of steel sheet from its thickness and hardening exponent, as true and engineering strain, with the margin of a measured strain.",
        keywords=(
            "forming limit curve",
            "FLC0",
            "Keeler",
            "FLD",
            "成形极限",
            "成形极限图",
            "平面应变极限",
        ),
        inputs=(
            Param(
                "thickness",
                "Thickness of the sheet.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "hardening_exponent",
                "Hardening exponent of the flow curve K·εⁿ.",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "major_strain",
                "Major engineering strain measured on the part.",
                unit="percent",
                symbol="e_1",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("limit_true", "Limit as true strain.", "1", "FLC_0"),
            Output("limit_engineering", "Limit as engineering strain.", "percent", "e_0"),
            Output("margin", "Limit less measured strain, in points of engineering strain.", "percent", "m"),
            Output("strain_use", "Measured strain over limit, engineering strains.", "1", "u"),
        ),
        formulas=(
            "FLC_0 = ln(1 + (23.3 + 14.13·t)/21·n), t in mm",
            "e_0 = exp(FLC_0) − 1",
            "m = e_0 − e_1",
        ),
        assumptions=("Steel sheet with a tensile strength below 550 MPa, strained along a straight path.",),
        limitations=(
            "For high strength steels the equation is often too low, for hot rolled sheet above 3 mm too high.",
            "Aluminium and stainless steel need measured curves.",
            "The limit holds for plane strain; away from it the curve lies higher.",
        ),
        sources=(KEELER,),
        related=(
            "mechanical/Y-5402",
            "mechanical/Y-5403",
            "mechanical/Y-5404",
        ),
        formula=_formula,
    )
)
