"""mechanical/M-1302 — fully reversed stress amplitude that does the same damage as an amplitude with a mean stress."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._contact import positive
from ._mean_stress import FIGGE, KALLURI, amplitude_param, check_static

CALC_ID = "mechanical/M-1302"

WALKER = Source(
    title="Rice, R. C. et al.: Consolidation of Fatigue and Fatigue-Crack-Propagation Data for Design Use "
    "(NASA CR-2586)",
    publisher="NASA, 1975",
    license_status="public_domain",
    section="equation 3",
    url="https://ntrs.nasa.gov/api/citations/19750024434/downloads/19750024434.pdf",
    note="Equivalent strain (2ε_a)^m·(σ_max/E)^(1 − m) after Walker; m = 0.40 was nearly optimum for the aluminium, "
    "steel and titanium alloys studied. For elastic strain and against the same life without mean stress it becomes "
    "σ_a^m·σ_max^(1 − m).",
)
SWT = Source(
    title="Manson, S. S.; Muralidharan, U.: A Single-Expression Formula for Inverting Strain-Life and Stress-Strain "
    "Relationships (NASA CR-165347)",
    publisher="NASA, 1981",
    license_status="public_domain",
    section="Appendix C",
    url="https://ntrs.nasa.gov/api/citations/19810014958/downloads/19810014958.pdf",
    note="By Smith, Watson and Topper the product of strain range and largest stress decides the life for every mean "
    "stress. With elastic strain that is σ_a·σ_max, equal to σ_ar² without mean stress.",
)


def _formula(v, ctx):
    amplitude, mean = v["stress_amplitude"], v["mean_stress"]
    tensile, yielding = v["tensile_strength"], v["yield_strength"]
    largest = mean + amplitude
    out = {"max_stress": largest, "min_stress": mean - amplitude}
    if largest != 0.0:
        out["stress_ratio"] = (mean - amplitude) / largest
    if tensile is not None:
        check_static(CALC_ID, amplitude, mean, tensile)
        out["goodman_amplitude"] = amplitude / (1.0 - mean / tensile)
        if mean >= 0.0:
            out["gerber_amplitude"] = amplitude / (1.0 - (mean / tensile) ** 2)
    if yielding is not None:
        if mean < yielding:
            out["soderberg_amplitude"] = amplitude / (1.0 - mean / yielding)
        if max(largest, amplitude - mean) > yielding:
            ctx.warn(
                "yielding",
                f"The peak stress {max(largest, amplitude - mean):.4g} MPa is above the yield strength. The mean "
                "stress changes in the first cycles, and the nominal values no longer hold.",
            )
    coefficient = v["fatigue_strength_coefficient"]
    if coefficient is not None:
        check_static(CALC_ID, 0.0, mean, coefficient)
        out["morrow_amplitude"] = amplitude / (1.0 - mean / coefficient)
    if largest > 0.0:
        out["swt_amplitude"] = (amplitude * largest) ** 0.5
        m = v["walker_exponent"]
        out["walker_amplitude"] = amplitude**m * largest ** (1.0 - m)
    else:
        ctx.warn(
            "no_tension",
            "The stress never becomes tensile. The Smith-Watson-Topper and Walker rules see no damage then and are "
            "left out.",
        )
    if mean < 0.0:
        ctx.warn(
            "compressive_mean",
            "The mean stress is compressive. The rules credit it with a longer life; use that only if the "
            "compression is certain and lasts. The Gerber parabola does not apply and is left out.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mean stress correction: Goodman, Gerber, Soderberg, Morrow, SWT, Walker",
        version="1.0.0",
        summary=(
            "Fully reversed stress amplitude that is as damaging as a given amplitude with a mean stress, by the rules "
            "of Goodman, Gerber, Soderberg, Morrow, Smith-Watson-Topper and Walker side by side."
        ),
        keywords=(
            "mean stress correction",
            "mean stress effect",
            "Goodman",
            "Gerber",
            "Soderberg",
            "Morrow",
            "Smith-Watson-Topper",
            "SWT",
            "Walker",
            "equivalent fully reversed stress",
            "平均应力修正",
            "平均应力",
            "等效对称应力幅",
            "古德曼",
            "格伯",
            "应力比",
        ),
        inputs=(
            amplitude_param(),
            Param("mean_stress", "Mean stress, tension positive.", unit="MPa", symbol="σ_m"),
            positive(
                "tensile_strength", "Tensile strength, for Goodman and Gerber (optional).", "MPa", "R_m", required=False
            ),
            positive(
                "yield_strength",
                "Yield strength, for Soderberg and the yield check (optional).",
                "MPa",
                "R_e",
                required=False,
            ),
            positive(
                "fatigue_strength_coefficient",
                "Fatigue strength coefficient of the strain-life curve, for Morrow (optional).",
                "MPa",
                "σ_f'",
                required=False,
            ),
            Param(
                "walker_exponent",
                "Exponent of the Walker rule; a small value means a strong effect of the mean stress.",
                symbol="γ",
                default=0.4,
                default_reason="nearly optimum for the steel, aluminium and titanium alloys of the NASA study",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("goodman_amplitude", "Equivalent amplitude by Goodman.", "MPa", "σ_ar,G"),
            Output("gerber_amplitude", "Equivalent amplitude by Gerber.", "MPa", "σ_ar,Ge"),
            Output("soderberg_amplitude", "Equivalent amplitude by Soderberg.", "MPa", "σ_ar,S"),
            Output("morrow_amplitude", "Equivalent amplitude by Morrow.", "MPa", "σ_ar,M"),
            Output("swt_amplitude", "Equivalent amplitude by Smith, Watson and Topper.", "MPa", "σ_ar,SWT"),
            Output("walker_amplitude", "Equivalent amplitude by Walker.", "MPa", "σ_ar,W"),
            Output("stress_ratio", "Smallest over largest stress.", "1", "R"),
            Output("max_stress", "Largest stress.", "MPa", "σ_max"),
            Output("min_stress", "Smallest stress.", "MPa", "σ_min"),
        ),
        formulas=(
            "σ_max = σ_m + σ_a, σ_min = σ_m − σ_a, R = σ_min/σ_max",
            "σ_ar,G = σ_a/(1 − σ_m/R_m)",
            "σ_ar,Ge = σ_a/[1 − (σ_m/R_m)²]",
            "σ_ar,S = σ_a/(1 − σ_m/R_e)",
            "σ_ar,M = σ_a/(1 − σ_m/σ_f')",
            "σ_ar,SWT = √(σ_a·σ_max)",
            "σ_ar,W = σ_a^γ·σ_max^(1 − γ)",
        ),
        assumptions=(
            "Stresses in the elastic range at the point where the crack starts.",
            "The result is compared with an S-N curve or a fatigue limit for fully reversed stress.",
        ),
        limitations=(
            "The rules differ, often a lot at high mean stress; none fits every material. Test data with the real "
            "mean stress come first.",
            "Goodman and Soderberg are on the safe side for most ductile metals; Gerber follows the mean of the test "
            "points.",
            "Welded joints are assessed with the stress range and without this correction.",
        ),
        sources=(KALLURI, FIGGE, WALKER, SWT),
        related=("mechanical/M-1303", "mechanical/M-1304", "mechanical/M-1306"),
        formula=_formula,
    )
)
