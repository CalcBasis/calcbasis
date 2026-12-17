"""mechanical/V-9003 — LMTD correction factor F of shell-and-tube exchangers with N shell passes."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v9002_lmtd import TEMPERATURES, check_streams, counterflow_lmtd

CALC_ID = "mechanical/V-9003"

BMN = Source(
    title="Bowman, R. A., Mueller, A. C., Nagle, W. M., Mean temperature difference in design, "
    "Transactions of the ASME 62 (1940), 283-294",
    license_status="method_cited",
    note="Correction factor F on the counterflow log mean temperature difference for one shell pass and an "
    "even number of tube passes, in terms of P = (T_c2 − T_c1)/(T_h1 − T_c1) and R = (T_h1 − T_h2)/(T_c2 − T_c1), "
    "and its extension to N shells in series by reducing P to the value of one shell. The paper was not read; "
    "the closed form is the one given in heat transfer texts (Kern; Incropera; Shah and Sekulić) and behind "
    "the F charts of the TEMA standards. Checked on 2026-12-17 against the open-source ht library: its "
    "documented example (15→85 °C against 130→110 °C, one shell) gives F = 0.94384, and its function "
    "F_LMTD_Fakheri, a different closed form of the same result, agrees with this calculation to nine digits "
    "for one to six shells.",
    url="https://ht.readthedocs.io/en/release/ht.core.html",
)

SHELL_PASSES = Param(
    "shell_passes",
    "Number of shell passes: shells in series, each with an even number of tube passes (1 for a 1-2 "
    "exchanger, 2 for a 2-4 exchanger). No default.",
    unit="1",
    symbol="N",
    whole=True,
    hard_min=1.0,
    hard_max=20.0,
)


def correction_factor(p: float, r: float, shells: int) -> float | None:
    """F for N shell passes and 2N, 4N, ... tube passes; None when the temperatures cannot be reached."""
    if p <= 0.0 or r <= 0.0:
        return 1.0
    if p >= 1.0 or p * r >= 1.0:
        return None
    if abs(r - 1.0) < 1e-9:
        p1 = p / (shells - (shells - 1) * p)
    else:
        w = ((1.0 - p * r) / (1.0 - p)) ** (1.0 / shells)
        p1 = (w - 1.0) / (w - r)
    s = math.sqrt(r * r + 1.0)
    top = 2.0 - p1 * (r + 1.0 - s)
    bottom = 2.0 - p1 * (r + 1.0 + s)
    if bottom <= 0.0 or top <= 0.0:
        return None
    denominator = math.log(top / bottom)
    if abs(r - 1.0) < 1e-9:
        return s * p1 / (1.0 - p1) / denominator
    return s * math.log((1.0 - p1) / (1.0 - r * p1)) / ((r - 1.0) * denominator)


def _formula(v, ctx):
    check_streams(v, CALC_ID)
    th1, th2, tc1, tc2 = (v[p.name] for p in TEMPERATURES)
    _, _, lmtd = counterflow_lmtd(v, CALC_ID)
    shells = int(v["shell_passes"])
    p = (tc2 - tc1) / (th1 - tc1)
    r = (th1 - th2) / (tc2 - tc1) if tc2 > tc1 else 0.0
    f = correction_factor(p, r, shells)
    if f is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: with P = {p:.4g} and R = {r:.4g} these outlet "
            f"temperatures cannot be reached with {shells} shell pass{'es' if shells > 1 else ''}. No result "
            "is returned.",
            hint="Add shells in series (raise shell_passes), or use a pure counterflow exchanger.",
        )
    if f < 0.75:
        ctx.warn(
            "low_correction_factor",
            f"F = {f:.3f} is below 0.75. In this range F falls steeply, so a small error in a temperature or "
            "some bypassing changes the area a lot; the usual practice is to add a shell in series until F "
            "is at least 0.75 to 0.8.",
        )
    return {
        "correction_factor": f,
        "corrected_temperature_difference": f * lmtd,
        "counterflow_lmtd": lmtd,
        "temperature_effectiveness": p,
        "capacity_rate_ratio": r,
    }


register(
    Calculation(
        id=CALC_ID,
        name="LMTD correction factor F (1-2, 2-4 and multi-shell exchangers)",
        version="1.0.0",
        summary=(
            "Correction factor F on the counterflow log mean temperature difference for shell-and-tube "
            "exchangers with N shell passes and an even number of tube passes per shell (1-2, 2-4, 3-6 ...), "
            "from the four terminal temperatures, and the corrected mean temperature difference F·ΔT_lm."
        ),
        keywords=(
            "LMTD correction factor",
            "F factor",
            "FT factor",
            "1-2 exchanger",
            "2-4 exchanger",
            "shell and tube",
            "multipass",
            "shells in series",
            "P and R",
            "温差修正系数",
            "对数平均温差校正系数",
            "多管程",
            "多壳程",
            "壳程数",
            "管壳式换热器",
        ),
        inputs=(*TEMPERATURES, SHELL_PASSES),
        outputs=(
            Output("correction_factor", "Correction factor on the counterflow LMTD.", "1", "F"),
            Output(
                "corrected_temperature_difference",
                "Effective mean temperature difference of the exchanger, F·ΔT_lm.",
                "delta_degC",
                "ΔT_m",
            ),
            Output("counterflow_lmtd", "Log mean temperature difference for pure counterflow.", "delta_degC", "ΔT_lm"),
            Output(
                "temperature_effectiveness", "Temperature rise of the cold stream over the inlet difference.", "1", "P"
            ),
            Output(
                "capacity_rate_ratio", "Temperature drop of the hot stream over the rise of the cold stream.", "1", "R"
            ),
        ),
        formulas=(
            "P = (T_c2 − T_c1)/(T_h1 − T_c1), R = (T_h1 − T_h2)/(T_c2 − T_c1), S = √(R² + 1)",
            "W = [(1 − P·R)/(1 − P)]^(1/N), P_1 = (W − 1)/(W − R)   (R ≠ 1); P_1 = P/[N − (N − 1)·P]   (R = 1)",
            "F = S·ln[(1 − P_1)/(1 − R·P_1)] / {(R − 1)·ln[(2 − P_1·(R + 1 − S))/(2 − P_1·(R + 1 + S))]}   (R ≠ 1)",
            "F = √2·P_1/(1 − P_1) / ln[(2 − P_1·(2 − √2))/(2 − P_1·(2 + √2))]   (R = 1)",
            "ΔT_m = F·ΔT_lm",
        ),
        assumptions=(
            "Each shell has one shell pass and two, four or any even number of tube passes; the factor "
            "hardly depends on the number of tube passes beyond two.",
            "The shell-side fluid is fully mixed across each section, equal area in each pass, constant "
            "specific heats and constant overall coefficient, no leakage or bypassing.",
            "F is the same whichever fluid is on the shell side.",
            "With one stream isothermal (condensing or boiling) F = 1.",
        ),
        limitations=(
            "Not for crossflow exchangers, air coolers, divided-flow or split-flow shells (TEMA G, H, J, X), "
            "which have their own factors.",
            "A two-pass shell with a longitudinal baffle (TEMA F) follows N = 2 only when the baffle does "
            "not leak, which is rare in practice.",
        ),
        sources=(BMN,),
        related=("mechanical/V-9002", "mechanical/V-9006", "mechanical/V-9001"),
        formula=_formula,
    )
)
