"""mechanical/V-9005 — temperature cross and number of shell passes needed for a minimum F."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v9002_lmtd import TEMPERATURES, check_streams, counterflow_lmtd
from .v9003_lmtd_correction import BMN, correction_factor

CALC_ID = "mechanical/V-9005"

MAX_SHELLS = 20

PRACTICE = Source(
    title="Kern, D. Q., Process Heat Transfer (1950), chapter 8: temperature cross and shells in series",
    license_status="method_cited",
    note="Design practice for 1-2 exchangers: where the cold stream must leave hotter than the hot stream "
    "leaves (a temperature cross), or where the correction factor of one shell falls below about 0.75 to 0.8, "
    "shells are added in series until the factor is acceptable. The book was not read for this entry; the "
    "limit of 0.75 to 0.8 is the commonly quoted rule and is an input here, not a fixed value. The factor "
    "itself is that of mechanical/V-9003.",
)


def _formula(v, ctx):
    check_streams(v, CALC_ID)
    th1, th2, tc1, tc2 = (v[p.name] for p in TEMPERATURES)
    _, _, lmtd = counterflow_lmtd(v, CALC_ID)
    f_min = v["minimum_correction_factor"]
    p = (tc2 - tc1) / (th1 - tc1)
    r = (th1 - th2) / (tc2 - tc1) if tc2 > tc1 else 0.0
    cross = tc2 - th2
    single = correction_factor(p, r, 1)
    chosen, f = None, None
    for shells in range(1, MAX_SHELLS + 1):
        value = correction_factor(p, r, shells)
        if value is not None and value >= f_min:
            chosen, f = shells, value
            break
    if chosen is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: even {MAX_SHELLS} shells in series do not reach "
            f"F = {f_min:g} for P = {p:.4g} and R = {r:.4g}. No result is returned.",
            hint="The terminal temperatures approach each other too closely for multi-pass shells; use a "
            "true counterflow exchanger or relax the outlet temperatures.",
        )
    if cross > 0.0:
        ctx.warn(
            "temperature_cross",
            f"The cold stream leaves {cross:.4g} K above the hot outlet: a temperature cross. "
            + (
                "One shell with two or more tube passes cannot do this duty at all."
                if single is None
                else f"One shell would work only with F = {single:.3f}."
            ),
        )
    out = {
        "shell_passes_required": float(chosen),
        "correction_factor": f,
        "corrected_temperature_difference": f * lmtd,
        "temperature_cross": cross,
        "temperature_effectiveness": p,
        "capacity_rate_ratio": r,
    }
    if single is not None:
        out["correction_factor_one_shell"] = single
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature cross and number of shells in series",
        version="1.0.0",
        summary=(
            "Checks a shell-and-tube duty for a temperature cross and finds the smallest number of shell "
            "passes (shells in series, each with an even number of tube passes) for which the LMTD "
            "correction factor F reaches a required minimum."
        ),
        keywords=(
            "temperature cross",
            "shells in series",
            "number of shells",
            "minimum F factor",
            "temperature approach",
            "multiple shells",
            "温度交叉",
            "所需壳程数",
            "串联壳体数",
            "壳程数",
            "温差修正系数",
        ),
        inputs=(
            *TEMPERATURES,
            Param(
                "minimum_correction_factor",
                "Lowest acceptable correction factor F. Common practice is 0.75 to 0.8; no default.",
                unit="1",
                symbol="F_min",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.99,
                soft_min=0.7,
                soft_max=0.9,
                range_reason="below about 0.75 F falls steeply; above 0.9 the number of shells grows quickly.",
            ),
        ),
        outputs=(
            Output("shell_passes_required", "Smallest number of shells in series with F ≥ F_min.", "1", "N"),
            Output("correction_factor", "Correction factor with that number of shells.", "1", "F"),
            Output(
                "corrected_temperature_difference",
                "Effective mean temperature difference with that number of shells.",
                "delta_degC",
                "ΔT_m",
            ),
            Output(
                "temperature_cross",
                "Cold outlet minus hot outlet temperature; positive is a temperature cross.",
                "delta_degC",
                "ΔT_x",
            ),
            Output(
                "correction_factor_one_shell",
                "Correction factor of a single shell (not returned when one shell cannot do the duty).",
                "1",
                "F_1",
            ),
            Output(
                "temperature_effectiveness",
                "Temperature rise of the cold stream over the inlet difference.",
                "1",
                "P",
                intermediate=True,
            ),
            Output(
                "capacity_rate_ratio",
                "Temperature drop of the hot stream over the rise of the cold stream.",
                "1",
                "R",
                intermediate=True,
            ),
        ),
        formulas=(
            "ΔT_x = T_c2 − T_h2",
            "N = smallest number of shell passes with F(P, R, N) ≥ F_min, F from mechanical/V-9003",
            "ΔT_m = F·ΔT_lm",
        ),
        assumptions=(
            "Identical shells in series, each with one shell pass and an even number of tube passes, in "
            "overall counterflow.",
            "The assumptions of the correction factor (mechanical/V-9003) hold in every shell.",
        ),
        limitations=(
            f"At most {MAX_SHELLS} shells are tried.",
            "More shells cost more; a two-pass shell (TEMA F) or a pure counterflow unit may be the better "
            "answer and is not evaluated here.",
        ),
        sources=(BMN, PRACTICE),
        related=("mechanical/V-9003", "mechanical/V-9002", "mechanical/V-9006"),
        formula=_formula,
    )
)
