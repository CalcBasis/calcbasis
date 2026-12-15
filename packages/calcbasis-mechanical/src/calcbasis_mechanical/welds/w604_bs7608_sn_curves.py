"""mechanical/W-604 — BS 7608 S-N curve data of the weld classes and the design stress range at a number of cycles."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/W-604"

BS7608 = Source(
    title="BS 7608:2014+A1:2015 Guide to fatigue design and assessment of steel products, S-N curves of the "
    "weld classes (mean curve constants, standard deviation of log N)",
    publisher="BSI",
    year=2015,
    license_status="method_cited",
    note="Curve constants entered as data in our own layout. Class C and D design curves (mean minus two "
    "standard deviations) were compared with Della Santa et al., Wind 2024 (MDPI), which quotes them; class E "
    "with a TWI paper that gives its mean and design log C (12.5171 and 12.0170). The constants of classes B, "
    "F, F2, G and W1 have not been compared with the standard or another public source.",
)
TWI_E = Source(
    title="TWI technical paper quoting the BS 7608 class E S-N curve: mean log10 C = 12.5171, design (mean "
    "minus two standard deviations) log10 C = 12.0170, m = 3",
    publisher="TWI Ltd",
    license_status="method_cited",
    note="Used for class E. A table value of 12.5169 with a standard deviation of 0.2509 also circulates; "
    "the design curves differ by under 0.5 % in stress.",
)

# class: (m, log10 C0 of the mean curve, standard deviation of log10 N, compared with a public source)
CLASSES: dict[str, tuple[float, float, float, bool]] = {
    "B": (4.0, 15.3697, 0.1821, False),
    "C": (3.5, 14.0342, 0.2041, True),
    "D": (3.0, 12.6007, 0.2095, True),
    "E": (3.0, 12.5171, 0.2500, True),
    "F": (3.0, 12.2370, 0.2183, False),
    "F2": (3.0, 12.0900, 0.2279, False),
    "G": (3.0, 11.7525, 0.1793, False),
    "W1": (3.0, 11.5662, 0.1846, False),
}
KNEE_CYCLES = 1.0e7


def stress_at(cycles: float, m: float, log_c: float) -> float:
    """Stress range (MPa) on the curve log N = log C - m log S, with slope m + 2 beyond 10^7 cycles."""
    if cycles <= KNEE_CYCLES:
        return 10.0 ** ((log_c - math.log10(cycles)) / m)
    s_knee = 10.0 ** ((log_c - math.log10(KNEE_CYCLES)) / m)
    return s_knee * (KNEE_CYCLES / cycles) ** (1.0 / (m + 2.0))


def _formula(v, ctx):
    m, log_c0, sd, checked = CLASSES[v["weld_class"]]
    d = v["standard_deviations"]
    log_cd = log_c0 - d * sd
    if not checked:
        ctx.warn(
            "not_compared_with_source",
            f"The constants of class {v['weld_class']} have not been compared with BS 7608 or another public "
            "source yet. Check them against your copy of the standard.",
        )
    if d < 2.0:
        ctx.warn(
            "below_design_curve",
            "Fewer than two standard deviations below the mean: this is not the design curve of BS 7608.",
        )
    out = {
        "slope": m,
        "log_c_mean": log_c0,
        "log_std_dev": sd,
        "log_c_design": log_cd,
        "stress_range_2e6": stress_at(2.0e6, m, log_cd),
        "stress_range_1e7": stress_at(KNEE_CYCLES, m, log_cd),
    }
    n = v["cycles"]
    if n is not None:
        out["stress_range_at_n"] = stress_at(n, m, log_cd)
        if n > KNEE_CYCLES:
            ctx.warn(
                "beyond_knee",
                "Beyond 10^7 cycles the curve continues with slope m + 2, which is for variable amplitude "
                "loading. Under constant amplitude, stress ranges below the 10^7 value do no damage.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="BS 7608 S-N curves of the weld classes",
        version="1.0.0",
        summary=(
            "Gives the S-N curve of a BS 7608 weld class (B, C, D, E, F, F2, G, W1): slope m, mean log C, "
            "standard deviation of log N, and the design curve a chosen number of standard deviations below the "
            "mean (two for the usual design curve). Returns the design stress range at two million and ten "
            "million cycles and, if you give a number of cycles, at that number, with slope m + 2 beyond ten "
            "million cycles. These are the data that a BS 7608 fatigue check such as mechanical/W-600 uses."
        ),
        keywords=(
            "BS 7608",
            "S-N curve",
            "weld class",
            "fatigue",
            "class F",
            "design curve",
            "mean minus two standard deviations",
            "疲劳",
            "S-N 曲线",
            "焊接接头类别",
        ),
        inputs=(
            Param(
                "weld_class",
                "BS 7608 weld class. The class follows from the joint type, the crack location and the direction "
                "of stress; choosing it is part of the design.",
                kind="choice",
                choices=tuple(CLASSES),
            ),
            Param(
                "standard_deviations",
                "Number of standard deviations of log N below the mean curve. 2 gives the design curve of BS "
                "7608 (about 97.7 % probability of survival); 0 gives the mean curve.",
                symbol="d",
                default=2.0,
                default_reason="BS 7608 design curves are the mean minus two standard deviations.",
                hard_min=0.0,
                hard_max=4.0,
            ),
            Param(
                "cycles",
                "Number of cycles at which the stress range is wanted. Optional.",
                symbol="N",
                required=False,
                hard_min=1.0e3,
                hard_max=1.0e10,
            ),
        ),
        outputs=(
            Output("slope", "Slope exponent m of the curve up to 10^7 cycles.", "1", "m"),
            Output("log_c_mean", "log10 C0 of the mean curve (stress range in MPa).", "1", "log C_0"),
            Output("log_std_dev", "Standard deviation of log10 N.", "1", "s_{log N}"),
            Output("log_c_design", "log10 C of the chosen curve: log C0 - d s.", "1", "log C_d"),
            Output("stress_range_2e6", "Stress range of the chosen curve at 2·10^6 cycles.", "MPa", "S_{2e6}"),
            Output(
                "stress_range_1e7",
                "Stress range of the chosen curve at 10^7 cycles, the constant amplitude non-damaging limit.",
                "MPa",
                "S_{1e7}",
            ),
            Output("stress_range_at_n", "Stress range of the chosen curve at N cycles.", "MPa", "S_N"),
        ),
        formulas=(
            "log C_d = log C0 - d s",
            "N <= 10^7: S = (C_d / N)^(1/m)",
            "N > 10^7: S = S_1e7 (10^7 / N)^(1/(m+2))",
        ),
        assumptions=(
            "Steel weld classes in air or with adequate corrosion protection.",
            "Stress range in MPa, nominal stress as defined for the class.",
        ),
        limitations=(
            "No thickness correction, no seawater curves, no class S, T or X: apply those yourself or use the "
            "fatigue check mechanical/W-600.",
            "Classes B, F, F2, G and W1 are not yet compared with a public source; the calculation warns when one "
            "of them is used.",
            "Choosing the class is an engineering judgement.",
        ),
        sources=(BS7608, TWI_E),
        related=("mechanical/W-600", "mechanical/W-23", "mechanical/W-605", "mechanical/W-606"),
        formula=_formula,
    )
)
