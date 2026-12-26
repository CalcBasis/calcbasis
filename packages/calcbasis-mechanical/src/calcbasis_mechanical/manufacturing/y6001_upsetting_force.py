"""mechanical/Y-6001 — upsetting force and work of a cylinder."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import UPSET_NOTES, VOLUME_KEPT, scope_error

CALC_ID = "mechanical/Y-6001"


def _formula(v, ctx):
    diameter, height, final = v["diameter"], v["height"], v["final_height"]
    if final >= height:
        raise scope_error(CALC_ID, "the height does not get smaller.", "Give the height before and after the stroke.")
    n, mu = v["hardening_exponent"], v["friction"]
    volume = math.pi / 4.0 * diameter**2 * height
    strain = math.log(height / final)
    end = diameter * math.sqrt(height / final)
    stress = v["strength_coefficient"] * strain**n
    factor = 1.0 + 0.4 * mu * end / final
    # work = V·∫K·eⁿ·(1 + c·exp(1.5·e)) de; the series converges for every strain
    ratio, term, total = 0.4 * mu * diameter / height, 1.0, 0.0
    for k in range(400):
        part = term / (n + k + 1.0)
        total += part
        if k > 1.5 * strain and part < 1e-16 * total:
            break
        term *= 1.5 * strain / (k + 1.0)
    work = volume * v["strength_coefficient"] * strain ** (n + 1.0) * (1.0 / (n + 1.0) + ratio * total)
    if height / diameter > 3.0:
        ctx.warn("buckling", "The piece is more than 3 diameters high: it bends sideways instead of getting thicker.")
    return {
        "force": factor * stress * volume / final / 1000.0,
        "work": work / 1.0e6,
        "final_diameter": end,
        "strain": strain,
        "flow_stress": stress,
        "shape_factor": factor,
        "slenderness": height / diameter,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Upsetting force and work of a cylinder",
        version="1.0.0",
        summary="Force at the end of the stroke, final diameter and work to upset a cylinder between flat dies, with a shape factor for friction.",
        keywords=(
            "upsetting",
            "open-die forging",
            "forging force",
            "upset force",
            "镦粗",
            "镦粗力",
            "自由锻",
            "锻造力",
        ),
        inputs=(
            Param(
                "diameter", "Diameter before upsetting.", unit="mm", symbol="D_0", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("height", "Height before upsetting.", unit="mm", symbol="h_0", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "final_height",
                "Height after upsetting.",
                unit="mm",
                symbol="h_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength_coefficient",
                "Strength coefficient of the flow curve K·εⁿ; with n = 0 simply the flow stress.",
                unit="MPa",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hardening_exponent",
                "Hardening exponent of the flow curve K·εⁿ.",
                symbol="n",
                required=False,
                default=0.0,
                default_reason="hot forging, no hardening",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param("friction", "Coefficient of friction at the tools.", symbol="μ", hard_min=0.0, hard_max=1.0),
        ),
        outputs=(
            Output("force", "Force at the end of the stroke.", "kN", "F"),
            Output("work", "Work of the whole stroke.", "kJ", "W"),
            Output("final_diameter", "Mean diameter after upsetting.", "mm", "D_1"),
            Output("strain", "True strain of the height.", "1", "ε"),
            Output("flow_stress", "Flow stress at the end.", "MPa", "σ_f"),
            Output("shape_factor", "Factor for friction at the end.", "1", "k_f"),
            Output("slenderness", "Height over diameter before upsetting.", "1", "s"),
        ),
        formulas=(
            "F = k_f·σ_f·A_1, σ_f = K·εⁿ",
            "k_f = 1 + 0.4·μ·D_1/h_1",
            "A_1·h_1 = A_0·h_0, ε = ln(h_0/h_1)",
            "W = ∫F dh",
        ),
        assumptions=(
            "Flat, parallel dies wider than the piece.",
            "The piece stays a cylinder; the bulge is averaged.",
            "Constant temperature and no effect of the speed.",
        ),
        limitations=(
            "The factor for friction is a simple rule; for thin discs use mechanical/Y-6003.",
            "The source multiplies by the mean flow stress of the stroke. The force at the end belongs to the flow stress at the end, which is used here.",
            "In hot forging the flow stress must be that for the temperature and strain rate, and dies chill the surface.",
        ),
        sources=(
            UPSET_NOTES,
            VOLUME_KEPT,
        ),
        related=(
            "mechanical/Y-6003",
            "mechanical/Y-6004",
            "mechanical/Y-6009",
            "mechanical/Y-5404",
        ),
        formula=_formula,
    )
)
