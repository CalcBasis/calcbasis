"""mechanical/U-2105 — activation energy from peak temperatures."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import GAS_CONSTANT, ZERO, bisect, fit_line, positive, scope_error, temperature

CALC_ID = "mechanical/U-2105"


def _formula(v, ctx):
    rows = v["runs"]
    if len({r["heating_rate"] for r in rows}) < 2:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: all heating rates are equal.", hint="Give at least two different ones."
        )
    peaks = [r["peak_temperature"] + ZERO for r in rows]
    x = [1000.0 / t for t in peaks]
    if max(x) == min(x):
        raise CalcError("invalid_value", f"{CALC_ID}: all peak temperatures are equal.", hint="Check the table.")
    slope, start, fit = fit_line(x, [math.log(r["heating_rate"] / t**2) for r, t in zip(rows, peaks, strict=True)])
    if slope >= 0.0:
        raise scope_error(CALC_ID, "the peak does not move up with the heating rate.", "Check the table.")
    kelvin = -1000.0 * slope  # E/R
    log_a = start + math.log(kelvin)
    out = {"activation_energy": kelvin * GAS_CONSTANT / 1000.0, "frequency_factor": log_a / math.log(10.0), "fit": fit}
    if v["other_heating_rate"] is not None:
        goal = math.log(v["other_heating_rate"]) - start

        # ln(φ) − 2·ln T_m + E/(R·T_m) = intercept, falling in T_m
        def peak(t: float) -> float:
            return 2.0 * math.log(t) - kelvin / t - goal

        if not peak(20.0) < 0.0 < peak(5000.0):
            raise scope_error(CALC_ID, "the peak leaves the range of temperatures.", "Check other_heating_rate.")
        out["peak_result"] = bisect(peak, 20.0, 5000.0) - ZERO
    if v["storage_temperature"] is not None:
        t = v["storage_temperature"] + ZERO
        log_k = log_a - kelvin / t + math.log(60.0)
        if abs(log_k) > 600.0:
            raise scope_error(CALC_ID, "the rate constant leaves the range of numbers.", "Check storage_temperature.")
        out["rate_constant"] = math.exp(log_k)
        out["half_life"] = math.log(2.0) / out["rate_constant"]
        if t < min(peaks) - 50.0:
            ctx.warn(
                "extrapolated", "The storage temperature lies more than 50 K below the peaks: a long extrapolation."
            )
    if fit < 0.98:
        ctx.warn("poor_line", "The points do not lie on a line: one first order reaction may not describe them.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Activation energy from DSC or DTA peaks at several heating rates (Kissinger)",
        version="1.0.0",
        summary=(
            "Activation energy and frequency factor of a first order decomposition from the temperatures of the "
            "peak at different heating rates, with the peak at another heating rate and the rate constant at a "
            "storage temperature."
        ),
        keywords=(
            "Kissinger method",
            "DSC activation energy",
            "DTA peak temperature",
            "heating rate",
            "thermal analysis kinetics",
            "decomposition kinetics",
            "基辛格法",
            "差示扫描量热",
            "峰温",
            "升温速率",
            "热分析动力学",
            "分解活化能",
        ),
        inputs=(
            Param(
                "runs",
                "Runs at different heating rates.",
                kind="table",
                min_rows=2,
                max_rows=30,
                fields=(
                    positive("heating_rate", "Heating rate.", "K/min", "φ_i"),
                    temperature("peak_temperature", "Temperature of the sample at the peak.", "t_mi"),
                ),
            ),
            positive(
                "other_heating_rate", "Heating rate for which the peak is wanted.", "K/min", "φ_2", required=False
            ),
            temperature(
                "storage_temperature", "Temperature for which the rate constant is wanted.", "t_s", required=False
            ),
        ),
        outputs=(
            Output("activation_energy", "Activation energy.", "kJ/mol", "E_a"),
            Output("frequency_factor", "Decimal logarithm of the frequency factor in 1/min.", "1", "A_l"),
            Output("fit", "r² of the straight line.", "1", "B_r"),
            Output("peak_result", "Peak temperature at the other heating rate.", "degC", "t_m"),
            Output("rate_constant", "Rate constant at the storage temperature.", "1/h", "k_s"),
            Output("half_life", "Time until half has decomposed at the storage temperature.", "h", "t_h"),
        ),
        formulas=(
            "ln(φ/T_m²) = ln(A·R/E_a) − E_a/(R·T_m)",
            "E_a and A from the slope and the intercept of the line of best fit over 1/T_m, A_l = log10(A)",
            "k_s = A·exp(−E_a/(R·T_s)), t_h = ln 2/k_s",
        ),
        assumptions=(
            (
                "One reaction of first order whose rate follows the Arrhenius equation; the peak is the point of the "
                "highest rate."
            ),
            "The heating rate is constant and the sample is as warm as the sensor.",
        ),
        limitations=(
            (
                "A storage temperature far below the peaks is a long extrapolation: the rate can be wrong by powers "
                "of ten. Confirm with isothermal tests."
            ),
            ("Not for reactions that speed themselves up, for overlapping peaks or for melting with decomposition."),
            "Heating rates should differ by a factor of 5 or more.",
        ),
        sources=(
            Source(
                title="Variation of peak temperature with heating rate in differential thermal analysis, Journal of Research of the National Bureau of Standards 57 (1956) no. 4, research paper 2712",
                publisher="H. E. Kissinger, National Bureau of Standards",
                license_status="public_domain",
                section="Section 2 and tables 2 and 3",
                url="https://nvlpubs.nist.gov/nistpubs/jres/057/jresv57n4p217_a1b.pdf",
                note="Read for the equation and the tables. Its peak temperatures and results are used as a verification case; the paper used the measured heating rates, but prints the nominal ones, so the results differ by about 3 %.",
            ),
        ),
        related=(
            "mechanical/U-2002",
            "mechanical/U-2001",
            "mechanical/U-8101",
        ),
        formula=_formula,
    )
)
