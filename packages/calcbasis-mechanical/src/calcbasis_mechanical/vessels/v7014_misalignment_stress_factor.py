"""mechanical/V-7014 — stress magnification at butt welds from offset and angular misalignment."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-7014"

MISALIGNMENT = Source(
    title="Secondary bending at misaligned butt joints (beam theory; formulas as used in BS 7910 Annex D, "
    "PD 5500 Annex C and EN 13445-3 clause 18)",
    license_status="public_domain_theory",
    note="An offset e between the mid-planes of two plates of equal thickness t makes the membrane force eccentric: "
    "with the joint free to rotate the bending stress is 3·e/t times the membrane stress, so K_m = 1 + 3·e/t. "
    "Angular misalignment of height y at the joint (y = l·α/2 for an angle α over a half span l) gives K_m = "
    "1 + 3·(y/t)·tanh(β/2)/(β/2) with fixed ends and 1 + 6·(y/t)·tanh(β)/β with pinned ends, β = "
    "(2·l/t)·√(3·σ_m/E) accounting for the straightening under tension. The two bending terms add. The offset "
    "term follows from statics; the angular expressions were found on 2026-12-22, in terms of the angle α, in "
    "an open-access article in Welding in the World (doi 10.1007/s40194-020-00866-7) that cites the IIW "
    "recommendations, and equal the ones used here. None of the three documents was read. Their own detailed "
    "rules (different thicknesses, cylinders, ovality) are not reproduced.",
)

ENDS = ("fixed", "pinned")


def angular_term(y_over_t: float, beta: float, ends: str) -> float:
    if ends == "fixed":
        relief = 1.0 if beta < 1.0e-9 else math.tanh(beta / 2.0) / (beta / 2.0)
        return 3.0 * y_over_t * relief
    relief = 1.0 if beta < 1.0e-9 else math.tanh(beta) / beta
    return 6.0 * y_over_t * relief


def _formula(v, ctx):
    t = v["thickness"]
    if v["offset"] >= t:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the offset ({v['offset']:g} mm) is not less than the "
            f"plate thickness ({t:g} mm), so the two plates no longer overlap at the joint and the bending "
            "model K_e = 3·e/t does not describe it. No result is returned.",
            hint="Such a joint is outside fabrication tolerances; repair it rather than assess it.",
        )
    axial = 3.0 * v["offset"] / t
    out = {"offset_term": axial}
    angle, half_span = v["angular_misalignment"], v["half_span"]
    angular = 0.0
    if (angle is None) != (half_span is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: angular misalignment needs the angle and the half span together.",
            hint="Give both, or leave both out.",
        )
    if angle is not None:
        y = half_span * math.radians(angle) / 2.0
        membrane, modulus = v["membrane_stress"], v["elastic_modulus"]
        beta = 0.0 if membrane is None else (2.0 * half_span / t) * math.sqrt(3.0 * membrane / modulus)
        angular = angular_term(y / t, beta, v["end_restraint"])
        out["peaking_height"] = y
        out["angular_term"] = angular
        out["straightening_parameter"] = beta
    factor = 1.0 + axial + angular
    out["magnification_factor"] = factor
    if v["membrane_stress"] is not None:
        out["local_stress"] = factor * v["membrane_stress"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stress magnification from weld misalignment (offset and peaking)",
        version="1.1.0",
        summary=(
            "Stress magnification factor at a butt weld from offset of the plate mid-planes and from angular "
            "misalignment (peaking), including the straightening effect of the membrane stress, for fatigue "
            "and fitness-for-service assessments."
        ),
        keywords=(
            "misalignment",
            "offset",
            "peaking",
            "angular distortion",
            "stress magnification factor",
            "错边",
            "棱角度",
            "应力集中系数",
        ),
        inputs=(
            Param("thickness", "Plate thickness.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("offset", "Offset between the mid-planes of the two plates.", unit="mm", symbol="e", hard_min=0.0),
            Param(
                "angular_misalignment",
                "Total angular change at the joint (optional).",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=20.0,
            ),
            Param(
                "half_span",
                "Distance from the joint to the point where the plate is held (optional).",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_restraint",
                "Ends fixed or pinned against rotation.",
                kind="choice",
                choices=ENDS,
                default="pinned",
                default_reason="pinned ends give the larger factor",
            ),
            Param(
                "membrane_stress",
                "Membrane stress across the weld (optional; without it no straightening is counted).",
                unit="MPa",
                symbol="σ_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="carbon and low-alloy steel near room temperature",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("magnification_factor", "Stress magnification factor.", "1", "K_m"),
            Output("local_stress", "Membrane plus secondary bending stress at the weld.", "MPa", "σ_loc"),
            Output("offset_term", "Bending over membrane from the offset.", "1", "K_e"),
            Output("angular_term", "Bending over membrane from the angular misalignment.", "1", "K_α"),
            Output("peaking_height", "Height of the peak at the joint.", "mm", "y"),
            Output("straightening_parameter", "Straightening parameter.", "1", "β", intermediate=True),
        ),
        formulas=(
            "K_e = 3·e/t",
            "y = l·α/2, β = (2·l/t)·√(3·σ_m/E)",
            "K_α = 3·(y/t)·tanh(β/2)/(β/2) (fixed), 6·(y/t)·tanh(β)/β (pinned)",
            "K_m = 1 + K_e + K_α",
        ),
        assumptions=(
            "Both plates have the same thickness and the load is membrane tension across the weld.",
            "The offset joint is free to rotate; restraint lowers the factor.",
        ),
        limitations=(
            "Fabrication tolerances for offset and peaking are set by the construction code (UW-33, GB/T 150.4, "
            "EN 13445-4); this calculation gives their effect on stress, not the limits.",
            "Joints between unequal thicknesses and the code-specific formulas for cylinders and spheres are "
            "not covered.",
        ),
        sources=(MISALIGNMENT,),
        related=("mechanical/V-7012", "mechanical/V-2013", "mechanical/V-7101"),
        formula=_formula,
    )
)
