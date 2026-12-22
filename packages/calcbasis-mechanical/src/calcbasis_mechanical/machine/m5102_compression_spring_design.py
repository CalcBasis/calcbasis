"""mechanical/M-5102 — wire diameter and number of coils of a compression spring."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import exactly_one, positive
from ._spring import IS_7906_1, SHEAR_MODULUS, index, shear, wahl

CALC_ID = "mechanical/M-5102"

LEAST_INDEX = 2.0


def _formula(v, ctx):
    exactly_one(CALC_ID, v, "deflection", "spring_rate")
    kind = exactly_one(CALC_ID, v, "coil_diameter", "outside_diameter", "inside_diameter")
    size, force, limit = v[kind], v["force"], v["allowable_stress"]
    corrected = v["stress_basis"] == "corrected"

    def mean(d):
        return size + {"coil_diameter": 0.0, "outside_diameter": -d, "inside_diameter": d}[kind]

    def stress(d):
        big_d = mean(d)
        return shear(force, d, big_d) * (wahl(big_d / d) if corrected else 1.0)

    most = size / {"coil_diameter": 2.0, "outside_diameter": 3.0, "inside_diameter": 1.0}[kind]
    if stress(most) > limit:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no wire that can be wound to this diameter carries {force:g} N with {limit:g} MPa.",
            hint="Allow a larger spring, a higher stress, or use two springs one inside the other (mechanical/M-5114).",
        )
    low, high = most * 1e-6, most
    for _ in range(200):
        middle = (low + high) / 2.0
        low, high = (middle, high) if stress(middle) > limit else (low, middle)
    need = high
    d = need if v["wire_diameter"] is None else v["wire_diameter"]
    if d >= size and kind != "inside_diameter":
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {d:g} mm wire does not fit a spring of {size:g} mm.",
            hint="Choose a wire near the required diameter, or leave wire_diameter out.",
        )
    big_d = mean(d)
    w = index(CALC_ID, ctx, d, big_d)
    stiff = v["spring_rate"] if v["spring_rate"] is not None else force / v["deflection"]
    if d < need * (1.0 - 1e-9):
        ctx.warn(
            "wire_too_thin",
            f"The chosen wire of {d:g} mm is thinner than the required {need:.4g} mm; the stress is above the allowable one.",
        )
    coils = v["shear_modulus"] * d**4 / (8.0 * big_d**3 * stiff)
    if coils < 2.0 * (1.0 - 1e-9):
        ctx.warn(
            "few_coils",
            f"Only {coils:.3g} active coils. The standard for cold coiled springs asks for at least 2; take a thinner wire, "
            "a larger coil or a softer spring.",
        )
    return {
        "required_wire_diameter": need,
        "required_coils": coils,
        "mean_diameter": big_d,
        "spring_index": w,
        "rate": stiff,
        "stress": stress(d),
        "utilization": 100.0 * stress(d) / limit,
        "wire_length": coils * math.pi * big_d / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compression spring design",
        version="1.0.0",
        summary=(
            "Wire diameter and number of active coils of a helical compression spring from force, deflection, allowable stress "
            "and the space for the coil."
        ),
        keywords=(
            "compression spring design",
            "spring wire diameter",
            "number of coils",
            "spring sizing",
            "active coils",
            "弹簧设计",
            "弹簧线径",
            "弹簧圈数",
            "有效圈数",
        ),
        inputs=(
            positive("force", "Largest force on the spring.", "N", "F"),
            positive("deflection", "Deflection at that force. Give this or spring_rate.", "mm", "s", required=False),
            positive("spring_rate", "Wanted force per deflection.", "N/mm", "R", required=False),
            positive(
                "coil_diameter",
                "Mean diameter of the coils. Give one of the three diameters.",
                "mm",
                "D",
                required=False,
            ),
            positive("outside_diameter", "Outside diameter, for a spring in a bore.", "mm", "D_e", required=False),
            positive("inside_diameter", "Inside diameter, for a spring on a pin.", "mm", "D_i", required=False),
            positive(
                "allowable_stress",
                "Allowable shear stress of the wire. It depends on the wire diameter, so check it again afterwards.",
                "MPa",
                "τ_zul",
            ),
            Param(
                "stress_basis",
                "uncorrected for a resting load, corrected (with the factor k) for a moving load.",
                kind="choice",
                choices=("uncorrected", "corrected"),
                default="uncorrected",
                default_reason="resting load",
            ),
            positive(
                "wire_diameter",
                "Chosen wire diameter. Leave out to go on with the required one.",
                "mm",
                "d",
                required=False,
            ),
            SHEAR_MODULUS,
        ),
        outputs=(
            Output("required_wire_diameter", "Least wire diameter.", "mm", "d_req"),
            Output("required_coils", "Number of active coils for the rate.", "1", "n"),
            Output("mean_diameter", "Mean diameter of the coils.", "mm", "D"),
            Output("spring_index", "Coil diameter over wire diameter.", "1", "w"),
            Output("rate", "Force per deflection.", "N/mm", "R"),
            Output("stress", "Shear stress in the chosen wire, on the chosen basis.", "MPa", "τ"),
            Output("utilization", "Stress over the allowable one.", "percent", "U"),
            Output("wire_length", "Length of the wire in the active coils.", "m", "l"),
        ),
        formulas=(
            "d_req = ∛(8·F·D·k/(π·τ_zul)), D = D_e − d or D = D_i + d",
            "k = 1 (resting load) or k = (4·w − 1)/(4·w − 4) + 0.615/w (moving load)",
            "R = F/s, n = G·d⁴/(8·D³·R)",
            "τ = 8·D·F·k/(π·d³), w = D/d",
        ),
        assumptions=(
            "Round wire and constant pitch; the coil diameter follows the wire diameter if a bore or a pin is given.",
        ),
        limitations=(
            "Choose the next wire size that can be bought and enter it as wire_diameter.",
            "The stress of the solid spring is often higher; check it with mechanical/M-5101.",
            "Leave some play in a bore: the coils get larger when the spring is pressed together, see mechanical/M-5103.",
        ),
        sources=(IS_7906_1,),
        related=("mechanical/M-5101", "mechanical/M-5103", "mechanical/M-5104"),
        formula=_formula,
    )
)
