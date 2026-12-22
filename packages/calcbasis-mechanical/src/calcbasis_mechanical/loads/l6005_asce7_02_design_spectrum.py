"""mechanical/L-6005 — design response spectrum, ASCE 7-02 9.4.1.2.6."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6005"


def spectrum(period, sds, sd1):
    """Figure 9.4.1.2.6, S_a in g."""
    ts = sd1 / sds
    t0 = 0.2 * ts
    if period < t0:
        return sds * (0.4 + 0.6 * period / t0)
    return sds if period <= ts else sd1 / period


def _formula(v, ctx):
    warn_edition(ctx)
    t, sds, sd1 = v["period"], v["s_ds"], v["s_d1"]
    sa = spectrum(t, sds, sd1)
    ts = sd1 / sds
    return {
        "spectral_acceleration": sa,
        "t_0": 0.2 * ts,
        "t_s": ts,
        "peak_ground": 0.4 * sds,
        "branch": 1.0 if t < 0.2 * ts else 2.0 if t <= ts else 3.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design response spectrum, two-period (ASCE 7-02)",
        version="1.0.0",
        summary="Design spectral acceleration of a structure at its period from the general response spectrum of ASCE 7-02: rising part, flat part and the part falling with 1/T.",
        keywords=(
            "ASCE 7-02",
            "design response spectrum",
            "Sa",
            "T0 TS",
            "spectral acceleration at period",
            "general procedure",
            "美标地震",
            "设计反应谱",
            "两周期反应谱",
            "特征周期",
        ),
        inputs=(
            Param("period", "Fundamental period of the structure.", unit="s", symbol="T", hard_min=0.0, hard_max=20.0),
            Param(
                "s_ds",
                "Design spectral acceleration at short periods, in g (mechanical/L-6004).",
                symbol="S_DS",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "s_d1",
                "Design spectral acceleration at 1 s, in g (mechanical/L-6004).",
                symbol="S_D1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("spectral_acceleration", "Design spectral acceleration at the period, in g.", "1", "S_a"),
            Output("t_0", "Start of the flat part.", "s", "T_0"),
            Output("t_s", "End of the flat part.", "s", "T_S"),
            Output("peak_ground", "Value at zero period, in g.", "1", "S_a0"),
            Output("branch", "Part of the spectrum: 1 rising, 2 flat, 3 falling.", "1", "part"),
        ),
        formulas=(
            "T_S = S_D1/S_DS, T_0 = 0.2 T_S",
            "T < T_0: S_a = S_DS (0.4 + 0.6 T/T_0)",
            "T_0 ≤ T ≤ T_S: S_a = S_DS",
            "T > T_S: S_a = S_D1/T",
        ),
        assumptions=("5 percent damping.",),
        limitations=(
            "The 2002 edition has no long-period part; the 1/T part goes on without an end. Later editions add one, which gives lower values at long periods.",
            "The spectrum is not yet divided by R/I.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.4.1.2.6, Eq. 9.4.1.2.6-1 and -2, Figure 9.4.1.2.6", "Parts of the general design response spectrum."
            ),
        ),
        related=(
            "mechanical/L-6004",
            "mechanical/L-6104",
        ),
        formula=_formula,
    )
)
