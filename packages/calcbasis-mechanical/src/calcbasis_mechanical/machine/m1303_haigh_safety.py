"""mechanical/M-1303 — safety factor against fatigue and yielding in the Haigh diagram."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._contact import positive
from ._mean_stress import FIGGE, KALLURI, amplitude_param, check_static

CALC_ID = "mechanical/M-1303"


def _formula(v, ctx):
    amplitude, mean, limit = v["stress_amplitude"], v["mean_stress"], v["fatigue_limit"]
    tensile, yielding, line = v["tensile_strength"], v["yield_strength"], v["failure_line"]
    if yielding > tensile:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: yield_strength is above tensile_strength.",
            hint="Check whether the two strengths are swapped.",
        )
    if limit >= tensile:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: fatigue_limit is not below tensile_strength.",
            hint="Give the fatigue limit as an amplitude for fully reversed stress.",
        )
    check_static(CALC_ID, amplitude, mean, tensile)
    end = yielding if line == "soderberg" else tensile
    pull = max(mean, 0.0)  # compression is not credited
    if line == "gerber":
        q = (pull / end) ** 2
        utilisation = amplitude / limit
        overload = 1.0 / utilisation if q == 0.0 else 2.0 / (utilisation + math.sqrt(utilisation**2 + 4.0 * q))
        allowable = limit * (1.0 - q)
    else:
        overload = 1.0 / (amplitude / limit + pull / end)
        allowable = limit * max(1.0 - pull / end, 0.0)
    yield_safety = yielding / (amplitude + abs(mean))
    held = allowable / amplitude
    fatigue = overload if v["load_growth"] == "proportional" else held
    governing = min(fatigue, yield_safety)
    out = {
        "safety_factor_fatigue": fatigue,
        "safety_factor_yield": yield_safety,
        "safety_factor": governing,
        "allowable_amplitude": allowable,
        "amplitude_at_failure": fatigue * amplitude,
        "mean_at_failure": fatigue * mean if v["load_growth"] == "proportional" else mean,
    }
    if yield_safety < fatigue:
        ctx.warn("yield_governs", "Yielding at the peak stress governs, not fatigue.")
    if governing < v["required_safety_factor"]:
        ctx.warn(
            "safety_factor_too_low",
            f"The safety factor {governing:.3g} is below the {v['required_safety_factor']:g} asked for.",
        )
    if mean < 0.0:
        ctx.warn(
            "compressive_mean",
            "The mean stress is compressive. It is not credited: the fatigue limit for zero mean stress is used.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Haigh diagram: fatigue safety factor with mean stress",
        version="1.0.0",
        summary=(
            "Safety factor of a stress amplitude with a mean stress against the Goodman, Gerber or Soderberg line and "
            "against yielding, for loads that grow in proportion or with a constant mean stress, and the amplitude "
            "allowed at that mean stress."
        ),
        keywords=(
            "Haigh diagram",
            "Goodman diagram",
            "modified Goodman",
            "fatigue safety factor",
            "Gerber",
            "Soderberg",
            "infinite life",
            "endurance limit",
            "allowable stress amplitude",
            "海格图",
            "古德曼图",
            "极限应力图",
            "疲劳安全系数",
            "无限寿命",
            "许用应力幅",
        ),
        inputs=(
            amplitude_param("Stress amplitude, with the notch effect included."),
            Param(
                "mean_stress",
                "Mean stress, tension positive.",
                unit="MPa",
                symbol="σ_m",
            ),
            positive(
                "fatigue_limit",
                "Fatigue limit of the part as an amplitude at zero mean stress, from mechanical/M-1301. For a finite "
                "life take the strength at that life from mechanical/M-1304.",
                "MPa",
                "σ_w",
            ),
            positive("tensile_strength", "Tensile strength.", "MPa", "R_m"),
            positive("yield_strength", "Yield strength.", "MPa", "R_e"),
            Param(
                "failure_line",
                "goodman: straight line to the tensile strength. gerber: parabola through the mean of test data. "
                "soderberg: straight line to the yield strength.",
                kind="choice",
                choices=("goodman", "gerber", "soderberg"),
                default="goodman",
                default_reason="on the safe side for ductile metals without giving away as much as Soderberg",
            ),
            Param(
                "load_growth",
                "proportional: amplitude and mean grow together, as when the whole load rises. constant_mean: only the "
                "amplitude grows, as in a preloaded part.",
                kind="choice",
                choices=("proportional", "constant_mean"),
                default="proportional",
                default_reason="usual case of one load that rises",
            ),
            Param(
                "required_safety_factor",
                "Safety factor asked for; a lower result gives a warning.",
                symbol="S_req",
                default=1.0,
                default_reason="failure itself; set the value your design needs",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("safety_factor", "Smaller of the two safety factors.", "1", "S"),
            Output("safety_factor_fatigue", "Safety factor against fatigue.", "1", "S_D"),
            Output("safety_factor_yield", "Safety factor against yielding at the peak stress.", "1", "S_F"),
            Output("allowable_amplitude", "Amplitude on the failure line at the given mean stress.", "MPa", "σ_A"),
            Output("amplitude_at_failure", "Amplitude where the load path meets the failure line.", "MPa", "σ_aD"),
            Output("mean_at_failure", "Mean stress where the load path meets the line.", "MPa", "σ_mD"),
        ),
        formulas=(
            "Goodman: σ_A = σ_w·(1 − σ_m/R_m), Soderberg: σ_A = σ_w·(1 − σ_m/R_e)",
            "Gerber: σ_A = σ_w·[1 − (σ_m/R_m)²]",
            "constant mean: S_D = σ_A/σ_a",
            "proportional, Goodman and Soderberg: 1/S_D = σ_a/σ_w + σ_m/R (R = R_m or R_e)",
            "proportional, Gerber: S_D·σ_a/σ_w + (S_D·σ_m/R_m)² = 1",
            "S_F = R_e/(σ_a + |σ_m|)",
            "σ_aD = S_D·σ_a, σ_mD = S_D·σ_m (proportional) or σ_m, S = min(S_D, S_F)",
        ),
        assumptions=(
            "One stress component that varies between two fixed values.",
            "Compressive mean stress is set to zero in the fatigue check, which is on the safe side.",
            "The yield check grows both parts of the stress together.",
        ),
        limitations=(
            "Notch, size and surface have to be in the fatigue limit or in the stresses, not in both.",
            "For combined bending and torsion of shafts use mechanical/M-2007.",
            "The safety factor to ask for depends on scatter and consequences; this calculation does not choose it.",
        ),
        sources=(KALLURI, FIGGE),
        related=("mechanical/M-1301", "mechanical/M-1302", "mechanical/M-1304", "mechanical/M-2007"),
        formula=_formula,
    )
)
