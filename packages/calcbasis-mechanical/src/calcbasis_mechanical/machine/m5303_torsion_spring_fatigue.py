"""mechanical/M-5303 — fatigue of a helical torsion spring."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._spring import CURVED_BEAM, GOODMAN, bending_factor, coil, goodman, index, test_mean, wire
from ._strength import optional

CALC_ID = "mechanical/M-5303"


def _formula(v, ctx):
    d, big_d = v["wire_diameter"], v["coil_diameter"]
    low, high = v["lowest_moment"], v["highest_moment"]
    if high <= low:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the highest moment of {high:g} N·m is not above the lowest moment of {low:g} N·m.",
            hint="A spring that does not move does not tire; use mechanical/M-5301.",
        )
    w = index(CALC_ID, ctx, d, big_d)
    q = bending_factor(big_d / 2.0, d)
    per_moment = 32e3 / (math.pi * d**3)
    first, last = q * per_moment * low, q * per_moment * high
    line = goodman(CALC_ID, first, last, v["tensile_strength"], v["endurance_mean"], v["endurance_amplitude"])
    out = {
        "stroke_safety": line.stroke_safety,
        "load_safety": line.load_safety,
        "stress_amplitude": line.swing,
        "allowable_amplitude": line.allowable,
        "mean_stress": line.mean,
        "lowest_stress": first,
        "highest_stress": last,
        "allowable_highest_moment": low + line.stroke_safety / v["safety_factor"] * (high - low),
        "correction_factor": q,
        "spring_index": w,
    }
    if v["yield_strength"] is not None:
        out["static_safety"] = v["yield_strength"] / (per_moment * high)
        if out["static_safety"] < 1.0:
            ctx.warn(
                "spring_sets",
                "The highest bending stress is above the yield strength. The arms take a permanent angle.",
            )
    if line.stroke_safety < v["safety_factor"] * (1.0 - 1e-9):
        ctx.warn("fatigue", "The safety against fatigue is below the wanted one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsion spring fatigue",
        version="1.0.0",
        summary="Fatigue safety of a helical torsion spring that turns between two moments, from the bending stress at the inner side of the coil "
        "and the Goodman line, and the highest moment it can take.",
        keywords=(
            "torsion spring fatigue",
            "torsion spring life",
            "helical torsion spring endurance",
            "leg spring fatigue",
            "扭转弹簧疲劳",
            "扭簧疲劳",
            "扭簧寿命",
            "扭簧断裂",
        ),
        inputs=(
            wire(),
            coil(),
            Param("lowest_moment", "Lowest moment in service, the preload.", unit="N*m", symbol="M_1", hard_min=0.0),
            positive("highest_moment", "Highest moment in service.", "N*m", "M_2"),
            positive("tensile_strength", "Ultimate tensile strength of the wire.", "MPa", "R_m"),
            positive("endurance_amplitude", "Bending stress amplitude that the wire endures in tests.", "MPa", "σ_Da"),
            test_mean("endurance_mean", "Mean bending stress of these tests.", "σ_Dm"),
            optional("yield_strength", "Yield strength of the wire in bending.", "MPa", "R_e"),
            Param(
                "safety_factor",
                "Wanted safety of the stroke.",
                symbol="S",
                default=1.0,
                default_reason="no margin",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("stroke_safety", "Factor by which the stroke could grow with the same preload.", "1", "S_h"),
            Output("load_safety", "Factor by which both moments could grow together.", "1", "S_v"),
            Output(
                "allowable_highest_moment",
                "Highest moment for the wanted safety, with the same preload.",
                "N*m",
                "M_zul",
            ),
            Output("static_safety", "Yield strength over highest stress without the correction.", "1", "S_S"),
            Output("stress_amplitude", "Amplitude of the bending stress.", "MPa", "σ_a"),
            Output("allowable_amplitude", "Amplitude that the wire endures at this mean stress.", "MPa", "σ_A"),
            Output("mean_stress", "Mean bending stress.", "MPa", "σ_m"),
            Output("lowest_stress", "Stress at the lowest moment.", "MPa", "σ_1"),
            Output("highest_stress", "Stress at the highest moment.", "MPa", "σ_2"),
            Output("correction_factor", "Factor for the curvature of the wire.", "1", "q"),
            Output("spring_index", "Coil diameter over wire diameter.", "1", "w"),
        ),
        formulas=(
            "q = (r_n − r_i)·d/(8·(r − r_n)·r_i), r = D/2, r_i = r − d/2, r_n = (r + √(r² − d²/4))/2",
            "σ_1 = q·32·M_1/(π·d³), σ_2 = q·32·M_2/(π·d³), w = D/d",
            "σ_a = (σ_2 − σ_1)/2, σ_m = (σ_2 + σ_1)/2",
            "σ_W = σ_Da/(1 − σ_Dm/R_m), σ_A = σ_W·(1 − σ_m/R_m)",
            "S_h = (1 − σ_1/R_m)/(σ_a·(1/σ_W + 1/R_m)), S_v = 1/(σ_a/σ_W + σ_m/R_m)",
            "M_zul = M_1 + (M_2 − M_1)·S_h/S, S_S = R_e·π·d³/(32·M_2)",
        ),
        assumptions=(
            "The moment turns the spring in the winding direction only and never changes its sign.",
            "The correction factor counts for the amplitude and the mean stress alike, on the safe side.",
        ),
        limitations=(
            "Bent arms can break first: check the bends with their own radius, as in mechanical/M-5202.",
            "Rubbing on a mandrel or between the coils and rust lower the endurance.",
            "The endurance data have to be given; none are stored here. EN 13906-3 was not read.",
        ),
        sources=(CURVED_BEAM, GOODMAN),
        related=("mechanical/M-5301", "mechanical/M-5302", "mechanical/M-5105"),
        formula=_formula,
    )
)
