"""mechanical/M-1309 — fatigue under combined stresses (Sines)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._strength import optional

CALC_ID = "mechanical/M-1309"
SINES = Source(
    title="Sines, G.: Failure of materials under combined repeated stresses with superimposed static stresses (NACA TN 3495)",
    publisher="NACA, 1955",
    license_status="public_domain",
    section="General criterion, pages 15 to 19",
    url="https://ntrs.nasa.gov/api/citations/19930087814/downloads/19930087814.pdf",
    note="Read for the criterion: the octahedral shear stress of the amplitudes may reach A − α·(S_x + S_y + S_z), the sum of the static normal "
    "stresses; a static torsion does not count. Written here with the von Mises amplitude, so that A becomes the fatigue limit "
    "under reversed stress and m = 3·α/√2. The report excludes cast iron and other metals with flakes or small cracks.",
)


def _signed(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, default=0.0, default_reason="no such stress")


def _formula(v, ctx):
    ax, ay, shear = v["amplitude_x"], v["amplitude_y"], v["shear_amplitude"]
    limit = v["fatigue_limit"]
    if exactly_one(CALC_ID, v, "pulsating_amplitude", "mean_stress_sensitivity") == "pulsating_amplitude":
        slope = limit / v["pulsating_amplitude"] - 1.0
        if slope < 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the amplitude under pulsating stress is above the fatigue limit under reversed stress.",
                hint="Give the amplitude, which is half of the upper stress, for loading between zero and tension.",
            )
    else:
        slope = v["mean_stress_sensitivity"]
    swing = math.sqrt(ax**2 + ay**2 - ax * ay + 3.0 * shear**2)
    if swing == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no stress alternates.",
            hint="Give at least one amplitude; a static load alone does not cause fatigue.",
        )
    static = v["mean_x"] + v["mean_y"]
    equal = swing + slope * static
    out = {
        "equivalent_amplitude": swing,
        "mean_sum": static,
        "sensitivity": slope,
        "allowed_amplitude": limit - slope * static,
        "reversed_equivalent": equal,
        "amplitude_safety": (limit - slope * static) / swing,
    }
    if equal > 0.0:
        out["safety_factor"] = limit / equal
    if out["amplitude_safety"] < 1.0 - 1e-12:
        ctx.warn("fatigue_failure", "The amplitude is above the fatigue limit for this mean stress.")
    if v["yield_strength"] is not None:
        worst = 0.0
        for sign in (1.0, -1.0):
            x, y = v["mean_x"] + sign * ax, v["mean_y"] + sign * ay
            t = v["mean_shear"] + sign * shear
            worst = max(worst, math.sqrt(x**2 + y**2 - x * y + 3.0 * t**2))
        out["peak_stress"] = worst
        out["yield_safety"] = v["yield_strength"] / worst
        if worst > v["yield_strength"]:
            ctx.warn("yields", "The peak stress is above the yield strength. The criterion holds only below it.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue under combined stresses (Sines criterion)",
        version="1.0.0",
        summary="Safety against fatigue when bending, tension, pressure and torsion alternate together, with static stresses on top, from two "
        "fatigue limits measured in tension.",
        keywords=(
            "multiaxial fatigue",
            "Sines criterion",
            "combined bending and torsion fatigue",
            "octahedral shear stress amplitude",
            "biaxial fatigue",
            "von Mises amplitude",
            "多轴疲劳",
            "Sines 准则",
            "弯扭组合疲劳",
            "双向应力疲劳",
            "等效应力幅",
            "八面体切应力",
        ),
        inputs=(
            Param("amplitude_x", "Amplitude of the normal stress in x.", unit="MPa", symbol="σ_xa", hard_min=0.0),
            _signed("amplitude_y", "Amplitude of the normal stress in y; minus if it falls while x rises.", "σ_ya"),
            Param(
                "shear_amplitude",
                "Amplitude of the shear stress.",
                unit="MPa",
                symbol="τ_a",
                default=0.0,
                default_reason="no alternating shear",
                hard_min=0.0,
            ),
            _signed("mean_x", "Mean normal stress in x, compression with a minus.", "σ_xm"),
            _signed("mean_y", "Mean normal stress in y, compression with a minus.", "σ_ym"),
            _signed("mean_shear", "Mean shear stress. It counts only for the check against yielding.", "τ_m"),
            positive(
                "fatigue_limit",
                "Fatigue limit of the part as an amplitude under reversed tension or bending.",
                "MPa",
                "σ_W",
            ),
            optional(
                "pulsating_amplitude",
                "Fatigue limit as an amplitude when the stress runs from zero to tension.",
                "MPa",
                "σ_A",
            ),
            Param(
                "mean_stress_sensitivity",
                "Loss of amplitude per mean stress, in place of the second fatigue limit.",
                symbol="m_s",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            optional("yield_strength", "Yield strength, to check the peak.", "MPa", "R_e"),
        ),
        outputs=(
            Output(
                "safety_factor",
                "Factor by which all stresses may grow together. Left out if compression prevents fatigue.",
                "1",
                "S",
            ),
            Output("amplitude_safety", "Factor by which the amplitudes alone may grow.", "1", "S_a"),
            Output("equivalent_amplitude", "Amplitude in tension that does the same harm.", "MPa", "σ_va"),
            Output("allowed_amplitude", "Largest such amplitude at this mean stress.", "MPa", "σ_zul"),
            Output("reversed_equivalent", "Amplitude without mean stress that does the same harm.", "MPa", "σ_eq"),
            Output("mean_sum", "Sum of the mean normal stresses.", "MPa", "J"),
            Output("sensitivity", "Loss of amplitude per mean stress.", "1", "m"),
            Output("peak_stress", "Largest equivalent stress in the cycle.", "MPa", "σ_v"),
            Output("yield_safety", "Yield strength over peak stress.", "1", "S_F"),
        ),
        formulas=(
            "σ_va = √(σ_xa² + σ_ya² − σ_xa·σ_ya + 3·τ_a²), J = σ_xm + σ_ym",
            "m = σ_W/σ_A − 1 (or m = m_s)",
            "σ_zul = σ_W − m·J, S_a = σ_zul/σ_va",
            "σ_eq = σ_va + m·J, S = σ_W/σ_eq",
            "σ_v = √(σ_x² + σ_y² − σ_x·σ_y + 3·τ²) at mean ± amplitude, S_F = R_e/σ_v",
        ),
        assumptions=(
            "All stresses reach their peaks at the same time and their directions stay the same.",
            "The point lies on a free surface, so the third normal stress is zero.",
        ),
        limitations=(
            "Not for cast iron and other metals with flakes or small cracks.",
            "Loads out of step, whose directions turn, need a critical plane method.",
            "Enter the stresses at the notch, or a fatigue limit that contains the notch.",
        ),
        sources=(SINES,),
        related=("mechanical/M-1303", "mechanical/M-1302", "mechanical/M-1113", "mechanical/M-2007"),
        formula=_formula,
    )
)
