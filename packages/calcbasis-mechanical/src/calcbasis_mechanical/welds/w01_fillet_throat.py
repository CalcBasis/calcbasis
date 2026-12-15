"""mechanical/W-01 — fillet weld throat thickness, effective length and effective area."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._group import EN_1993_1_8, OWN_GEOMETRY


def _formula(v, ctx):
    z1 = v["leg_size"]
    z2 = v["second_leg_size"]
    if z2 is None:
        z2 = z1
        ctx.default_used("second_leg_size", z1, "mm", "equal-leg fillet assumed because no second leg was given.")
    throat = z1 * z2 / math.hypot(z1, z2)
    length = v["weld_length"]
    deduction = 2.0 * throat if v["end_condition"] == "deduct_end_craters" else 0.0
    effective_length = length - deduction
    if effective_length <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"mechanical/W-01 does not apply to these inputs: weld_length {length:g} mm is not longer than the "
            f"end-crater deduction of 2 × throat = {deduction:g} mm, so no effective length is left. "
            "No result is returned.",
            hint="Use a longer weld, or end_condition full_size_ends if the weld is full size over its whole length "
            "(run-off tabs or returned ends).",
            details={"violations": ["weld_length must be longer than 2 × throat when end craters are deducted"]},
        )
    if throat < 3.0:
        ctx.warn(
            "throat_below_minimum",
            f"Throat thickness {throat:.2f} mm is below 3 mm, the smallest effective throat that EN 1993-1-8 "
            "accepts for a load-carrying fillet weld.",
        )
    if effective_length < max(30.0, 6.0 * throat):
        ctx.warn(
            "weld_too_short",
            f"Effective length {effective_length:.1f} mm is below max(30 mm, 6 × throat) = "
            f"{max(30.0, 6.0 * throat):.1f} mm. EN 1993-1-8 does not count fillet welds this short as load carrying.",
        )
    if effective_length > 150.0 * throat:
        ctx.warn(
            "long_weld",
            f"Effective length exceeds 150 × throat ({150.0 * throat:.0f} mm). In lap joints the stress along such "
            "a long weld is not uniform and design codes reduce its resistance; that reduction is not applied here.",
        )
    return {
        "throat_thickness": throat,
        "effective_length": effective_length,
        "effective_area": throat * effective_length,
        "second_leg_size": z2,
    }


register(
    Calculation(
        id="mechanical/W-01",
        name="Fillet weld throat thickness and effective area",
        version="1.0.0",
        summary=(
            "Effective throat thickness, effective length and effective (throat) area of a fillet weld between "
            "parts at 90°, from the leg size (or two unequal legs) and the weld length. The effective area is what "
            "weld stress is calculated on (mechanical/W-03). Not for butt welds, partial-penetration welds, "
            "deep-penetration fillets or fusion faces that are not at 90°."
        ),
        keywords=(
            "fillet weld",
            "throat thickness",
            "effective throat",
            "leg size",
            "weld size",
            "effective length",
            "weld area",
            "角焊缝",
            "焊喉厚度",
            "焊脚尺寸",
            "有效长度",
        ),
        inputs=(
            Param(
                "leg_size",
                "Leg length z of the fillet weld (the side of the largest triangle inscribed in the weld "
                "cross-section, measured along the fusion face).",
                unit="mm",
                symbol="z",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=40.0,
                range_reason="Fillet legs above about 40 mm are unusual; check the unit.",
            ),
            Param(
                "second_leg_size",
                "Second leg length for an unequal-leg fillet. Optional: defaults to an equal-leg fillet.",
                unit="mm",
                symbol="z2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=40.0,
                range_reason="Fillet legs above about 40 mm are unusual; check the unit.",
            ),
            Param(
                "weld_length",
                "Overall length of the weld run L.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_condition",
                "How the ends of the run are treated. full_size_ends: the weld is full size over its whole length "
                "(run-on/run-off tabs, returned ends, or a continuous closed weld). deduct_end_craters: start and "
                "stop craters are not full size, so one throat thickness is deducted at each end. No default: "
                "it depends on how the weld is made.",
                kind="choice",
                choices=("full_size_ends", "deduct_end_craters"),
            ),
        ),
        outputs=(
            Output("throat_thickness", "Effective throat thickness a.", "mm", "a"),
            Output("effective_length", "Effective length of the weld.", "mm", "L_eff"),
            Output("effective_area", "Effective (throat) area a · L_eff.", "mm**2", "A_w"),
            Output("second_leg_size", "Second leg used.", "mm", "z2", intermediate=True),
        ),
        formulas=(
            "a = z1 · z2 / √(z1² + z2²)   (equal legs: a = z / √2 = 0.7071 · z)",
            "L_eff = L   (full_size_ends)   or   L_eff = L − 2 · a   (deduct_end_craters)",
            "A_w = a · L_eff",
        ),
        assumptions=(
            "Fusion faces at 90°. The throat is the height of the inscribed right triangle, measured from the "
            "root perpendicular to its outer side.",
            "No root penetration is counted and no root gap exists between the parts.",
            "Flat (mitre) weld face; convexity is not counted.",
        ),
        limitations=(
            "Not for fusion faces at angles other than 90°, deep-penetration fillet welds, butt welds or "
            "partial-penetration welds.",
            "Minimum size and length rules differ between codes; the warnings follow EN 1993-1-8 only.",
            "The reduction for long welds in lap joints is not applied.",
        ),
        sources=(OWN_GEOMETRY, EN_1993_1_8),
        related=("mechanical/W-02", "mechanical/W-03", "mechanical/W-12", "mechanical/W-19"),
        formula=_formula,
    )
)
