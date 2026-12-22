"""mechanical/M-1304 — finite life on a straight S-N line in log-log scale (Basquin)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._contact import positive

CALC_ID = "mechanical/M-1304"

WIRSCHING = Source(
    title="Wirsching, P. H.: Statistical Summaries of Fatigue Data for Design Purposes (NASA CR-3697)",
    publisher="NASA, 1983",
    license_status="public_domain",
    section="Models which characterize the S-N relationship, equation 1",
    url="https://ntrs.nasa.gov/api/citations/19830021460/downloads/19830021460.pdf",
    note="N·S^m = A after Basquin, generally valid in the high cycle range above 10⁴ cycles; with a mean stress A is "
    "replaced by A·(1 − S_0/S_u)^m, which is the Goodman line.",
)


def _cycles(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, symbol=symbol, required=required, hard_min=1.0, hard_max=1e15)


def _formula(v, ctx):
    s1, n1, s2, n2 = v["stress_1"], v["cycles_1"], v["stress_2"], v["cycles_2"]
    if not (s1 > s2 and n1 < n2):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the line has to fall from point 1 to point 2.",
            hint="Give the higher stress with the smaller number of cycles as point 1.",
        )
    amplitude, wanted = v["stress_amplitude"], v["required_cycles"]
    if amplitude is None and wanted is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: neither a stress nor a number of cycles is given.",
            hint="Give stress_amplitude to get the life, required_cycles to get the stress, or both.",
        )
    mean, tensile = v["mean_stress"], v["tensile_strength"]
    share = 1.0
    if mean != 0.0:
        if tensile is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a mean stress needs the tensile strength.",
                hint="Give tensile_strength, or correct the amplitude with mechanical/M-1302 and leave the mean out.",
            )
        if mean + (amplitude or 0.0) >= tensile:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the largest stress reaches the tensile strength {tensile:g} MPa.",
                hint="The part breaks at the first load. Check the stresses.",
            )
        share = 1.0 - max(mean, 0.0) / tensile
    slope = math.log(n2 / n1) / math.log(s1 / s2)
    flat = v["beyond_point_2"] == "horizontal"
    out = {"inverse_slope": slope, "slope": 1.0 / slope}
    lives = []
    if amplitude is not None:
        reversed_ = amplitude / share
        out["reversed_amplitude"] = reversed_
        if flat and reversed_ <= s2:
            ctx.warn(
                "below_fatigue_limit",
                f"The amplitude {reversed_:.4g} MPa is not above the {s2:g} MPa of point 2, where the line turns "
                "horizontal: no failure is expected and no life is returned.",
            )
        else:
            life = n2 * (s2 / reversed_) ** slope
            out["life_cycles"] = life
            lives.append(life)
        if wanted is not None:
            allowed = s2 if flat and wanted >= n2 else s2 * (n2 / wanted) ** (1.0 / slope)
            out["stress_safety"] = allowed / reversed_
            if out["stress_safety"] < 1.0:
                ctx.warn("life_too_short", f"The life {lives[0]:.3g} is below the {wanted:.3g} cycles asked for.")
    if wanted is not None:
        allowed = s2 if flat and wanted >= n2 else s2 * (n2 / wanted) ** (1.0 / slope)
        out["allowable_amplitude"] = allowed * share
        lives.append(wanted)
    if min(lives, default=1e4) < 1e4:
        ctx.warn(
            "low_cycle_range",
            "Below about 10⁴ cycles plastic strain governs and the straight line is not reliable.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="S-N curve: fatigue life and allowable stress (Basquin)",
        version="1.0.0",
        summary=(
            "Number of cycles to failure at a stress amplitude and allowable amplitude for a required life on a "
            "straight S-N line through two known points in log-log scale, with an optional mean stress and fatigue "
            "limit."
        ),
        keywords=(
            "S-N curve",
            "Basquin",
            "Woehler curve",
            "finite life",
            "fatigue life",
            "cycles to failure",
            "fatigue strength at given life",
            "high cycle fatigue",
            "S-N 曲线",
            "疲劳寿命",
            "有限寿命",
            "循环次数",
            "疲劳强度",
            "高周疲劳",
        ),
        inputs=(
            positive("stress_1", "Stress amplitude at point 1 of the line, for fully reversed stress.", "MPa", "σ_1"),
            _cycles("cycles_1", "Cycles to failure at point 1.", "N_1"),
            positive("stress_2", "Stress amplitude at point 2, usually the fatigue limit.", "MPa", "σ_2"),
            _cycles("cycles_2", "Cycles to failure at point 2, usually the knee of the curve.", "N_2"),
            positive("stress_amplitude", "Stress amplitude in the part (optional).", "MPa", "σ_a", required=False),
            _cycles("required_cycles", "Number of cycles the part has to survive (optional).", "N_req", False),
            Param(
                "mean_stress",
                "Mean stress, corrected with the Goodman line; compression is not credited.",
                unit="MPa",
                symbol="σ_m",
                default=0.0,
                default_reason="fully reversed stress",
            ),
            positive("tensile_strength", "Tensile strength, needed with a mean stress.", "MPa", "R_m", required=False),
            Param(
                "beyond_point_2",
                "horizontal: the line ends in a fatigue limit at point 2. same_slope: it goes on falling, as for "
                "aluminium, corrosion or variable loads.",
                kind="choice",
                choices=("horizontal", "same_slope"),
                default="horizontal",
                default_reason="steel in dry air under constant amplitude",
            ),
        ),
        outputs=(
            Output("life_cycles", "Cycles to failure at the given amplitude.", "1", "N"),
            Output("allowable_amplitude", "Amplitude that lasts the required cycles.", "MPa", "σ_A"),
            Output("stress_safety", "Allowable over existing amplitude.", "1", "S"),
            Output("inverse_slope", "Slope exponent k of N·σ^k = constant.", "1", "k"),
            Output("slope", "Slope b = 1/k of the line.", "1", "b"),
            Output("reversed_amplitude", "Amplitude after the mean stress correction.", "MPa", "σ_ar"),
        ),
        formulas=(
            "k = ln(N_2/N_1)/ln(σ_1/σ_2), b = 1/k",
            "σ_ar = σ_a/(1 − σ_m/R_m)",
            "N = N_2·(σ_2/σ_ar)^k",
            "σ_A = σ_2·(N_2/N_req)^(1/k)·(1 − σ_m/R_m)",
            "S = σ_A/σ_a",
        ),
        assumptions=(
            "Constant amplitude, and an S-N line for the same material, surface, size and notch as the part.",
            "The two points give the same probability of survival as the result has.",
        ),
        limitations=(
            "Life is very sensitive to stress: with k = 10 a 10 % higher stress cuts it to less than half.",
            "Below about 10⁴ cycles use a strain-life method.",
            "For a mix of amplitudes use mechanical/M-1306; for welded joints the S-N curves of their standard.",
        ),
        sources=(WIRSCHING,),
        related=("mechanical/M-1301", "mechanical/M-1302", "mechanical/M-1303", "mechanical/M-1306"),
        formula=_formula,
    )
)
