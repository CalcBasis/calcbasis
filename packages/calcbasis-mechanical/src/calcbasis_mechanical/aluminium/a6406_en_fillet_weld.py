"""mechanical/A-6406 — fillet welds in aluminium (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, GAMMA_W, choice, en1999, load, outside, passes, positive

CALC_ID = "mechanical/A-6406"


def _formula(v, ctx):
    throat, length = v["throat"], v["length"]
    if length < 8.0 * throat * (1.0 - EPS):
        raise outside(CALC_ID, "a weld shorter than 8 throats does not count in the code.", "Use a longer weld.")
    effective = length
    if v["stress_along"] == "uneven" and length > 100.0 * throat:
        effective = max(0.0, 1.2 - 0.2 * length / (100.0 * throat)) * length
        if effective <= 0.0:
            raise outside(CALC_ID, "the weld is too long for the length rule.", "Split the weld.")
    area = throat * effective * v["weld_count"] / 1.0e3
    across, normal, along = v["force_in_plate"], v["force_normal"], v["force_along"]
    # legs of 45 degrees: forces across the weld split evenly onto the throat
    sigma = abs(across + normal) / sqrt(2.0) / area
    tau = abs(across - normal) / sqrt(2.0) / area
    parallel = along / area
    combined = sqrt(sigma**2 + 3.0 * (tau**2 + parallel**2))
    strength = v["weld_strength"] / v["gamma_mw"]
    use = combined / strength
    passes(ctx, use, "The weld")
    return {
        "utilization": use,
        "combined_stress": combined,
        "normal_stress": sigma,
        "shear_across": tau,
        "shear_along": parallel,
        "required_throat": throat * use,
        "effective_length": effective,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fillet welds in aluminium, directional method (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Strength of the weld metal of aluminium fillet welds by Eurocode 9, with the stresses on the throat for "
            "forces in three directions."
        ),
        keywords=(
            "fillet weld aluminium Eurocode 9",
            "aluminum fillet weld directional method throat stress",
            "EN 1999 8.6.3.3 weld throat",
            "欧标铝合金 角焊缝",
            "EN 1999 角焊缝 有效厚度 铝",
        ),
        inputs=(
            load(
                "force_in_plate",
                "Design force at right angles to the weld, square to one leg face.",
                "kN",
                "F_1",
                default=0.0,
                default_reason="No force in this direction.",
            ),
            load(
                "force_normal",
                "Design force at right angles to the weld, square to the other leg face. Forces on both leg faces "
                "that pull on the throat add up.",
                "kN",
                "F_2",
                default=0.0,
                default_reason="No force in this direction.",
            ),
            load(
                "force_along",
                "Design force along the weld.",
                "kN",
                "F_3",
                default=0.0,
                default_reason="No force in this direction.",
            ),
            positive("throat", "Throat thickness of the weld.", "mm", "a"),
            positive("length", "Length of one weld.", "mm", "L_w"),
            positive(
                "weld_count",
                "Number of equal welds that share the forces.",
                "1",
                "n_w",
                whole=True,
            ),
            choice(
                "stress_along",
                "even if the stress is constant along the weld; uneven for long welds along the force, as in splices.",
                "uneven",
                "even",
                default="uneven",
                default_reason="On the safe side for long welds.",
            ),
            positive(
                "weld_strength",
                "Characteristic strength of the weld metal for the alloy and filler, table 8.8.",
                "MPa",
                "f_w",
            ),
            GAMMA_W,
        ),
        outputs=(
            Output("utilization", "Combined stress over design strength.", "1", "U"),
            Output("combined_stress", "Combined stress on the throat.", "MPa", "σ_c"),
            Output("normal_stress", "Stress square to the throat.", "MPa", "σ_⊥"),
            Output("shear_across", "Shear stress across the weld axis.", "MPa", "τ_⊥"),
            Output("shear_along", "Shear stress along the weld axis.", "MPa", "τ_∥"),
            Output("required_throat", "Throat that this length would need.", "mm", "a_req"),
            Output("effective_length", "Effective length of one weld.", "mm", "L_e", intermediate=True),
        ),
        formulas=(
            "L_e = L_w; uneven stress and L_w > 100·a: L_e = (1.2 − 0.2·L_w/(100·a))·L_w",
            "σ_⊥ = |F_1 + F_2|/(√2·n_w·a·L_e), τ_⊥ = |F_1 − F_2|/(√2·n_w·a·L_e)",
            "τ_∥ = F_3/(n_w·a·L_e)",
            "σ_c = √(σ_⊥² + 3·(τ_⊥² + τ_∥²)) ≤ f_w/γ_Mw",
            "U = σ_c·γ_Mw/f_w, a_req = U·a",
        ),
        assumptions=(
            "Welds with equal legs between parts at right angles. The welds share the forces evenly.",
            "The stress along the weld axis in the parts does not count.",
        ),
        limitations=(
            EN_NOTE,
            "Also check the soft zone beside the weld (A-6407).",
            "The throat holds for the effective length found here; recheck a new throat.",
            "Extra throat from deep penetration needs tests: add it to the throat only then.",
        ),
        sources=(en1999("8.6.3.3", "Fillet welds, formulas (8.32) to (8.37)."),),
        related=("mechanical/A-6407", "mechanical/A-6405", "mechanical/A-6402"),
        formula=_formula,
    )
)
