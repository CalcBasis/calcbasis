"""mechanical/R-2907 — Fatigue of bars and concrete (EN 1992-1-1)."""

from __future__ import annotations

import math
from dataclasses import replace

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    ALPHA_CC,
    CEMENT,
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
    en_age_factor,
)

CALC_ID = "mechanical/R-2907"
# Table 6.3N: cycles at the knee, exponents before and after it, stress range at the knee in MPa
_CURVES = {
    "straight": (1e6, 5.0, 9.0, 162.5),
    "bent": (1e6, 5.0, 9.0, 162.5),
    "welded": (1e7, 3.0, 5.0, 58.5),
    "coupler": (1e7, 3.0, 5.0, 35.0),
}


def _formula(v, ctx):
    kind, cycles = v["bar_kind"], v["cycles"]
    result, uses = {}, []
    if v["stress_range"] is None and v["largest_pressure"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: nothing to check.",
            hint="Give stress_range for the bars, largest_pressure for the concrete, or both.",
        )
    if v["stress_range"] is not None:
        knee, before, after, strength = _CURVES[kind]
        if (kind == "bent") != (v["bend_ratio"] is not None):
            raise CalcError(
                "missing_input" if kind == "bent" else "invalid_value",
                f"{CALC_ID}: bend_ratio belongs to bar_kind bent.",
                hint="Give the mandrel diameter over the bar diameter for bent bars only.",
            )
        factor = min(0.35 + 0.026 * v["bend_ratio"], 1.0) if kind == "bent" else 1.0
        curve = strength * factor * (knee / cycles) ** (1.0 / (before if cycles <= knee else after))
        limit = min(curve, v["yield_strength"]) / v["steel_factor"]
        change = v["load_factor"] * v["stress_range"]
        simple = 70.0 if kind in ("straight", "bent") else 35.0
        result.update(
            {
                "curve_range": curve,
                "range_limit": limit,
                "steel_use": 100.0 * change / limit,
                "simple_limit": simple,
                "simple_check": 1.0 if v["stress_range"] <= simple * (1.0 + 1e-9) else 0.0,
            }
        )
        uses.append(result["steel_use"])
        if change > limit * (1.0 + 1e-9):
            ctx.warn(
                "bars_fatigue",
                "The stress range of the bars is too large. Use more steel, or avoid welds and couplers here.",
            )
    high, low = v["largest_pressure"], v["smallest_pressure"]
    if high is not None:
        f = v["concrete_strength"]
        if f is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: the concrete check needs concrete_strength.", hint="30 for C30/37."
            )
        check_range("en1992", f, None, CALC_ID)
        if low > high:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: smallest_pressure is above largest_pressure.",
                hint="Both are stresses at the same fibre, pressure positive.",
            )
        age = en_age_factor(v["first_age"], v["cement_class"])
        design = 0.85 * age * v["long_term_factor"] * f / v["concrete_factor"] * (1.0 - f / 250.0)
        top = min(0.5 + 0.45 * low / design, 0.9 if f <= 50.0 else 0.8)
        level = high / design
        result.update(
            {
                "age_factor": age,
                "fatigue_strength": design,
                "stress_level": level,
                "level_limit": top,
                "concrete_use": 100.0 * level / top,
                "million_check": level + 0.43 * math.sqrt(1.0 - low / high),
            }
        )
        uses.append(min(result["concrete_use"], 100.0 * result["million_check"]))
        if uses[-1] > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "concrete_fatigue",
                "The pressure in the concrete is too high for fatigue. Use a larger section or stronger concrete.",
            )
    result["utilization"] = max(uses)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue of bars and concrete (EN 1992-1-1)",
        version="1.0.0",
        summary="Fatigue check of reinforcing bars by the stress range and of pressed concrete by its largest and smallest stress, to EN 1992-1-1, 6.8.4 to 6.8.7.",
        keywords=(
            "fatigue",
            "stress range",
            "S-N curve",
            "damage equivalent stress",
            "crane beam",
            "fatigue of concrete",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "疲劳验算",
            "应力幅",
            "混凝土疲劳",
        ),
        inputs=(
            positive(
                "stress_range",
                "Range of the bar stress from the changing load, for the same number of cycles as the entry cycles.",
                "MPa",
                "Δσ_s",
                False,
            ),
            Param(
                "bar_kind",
                "Bars: straight, bent, welded (also welded mesh) or coupler (spliced by a device).",
                kind="choice",
                choices=("straight", "bent", "welded", "coupler"),
                default="straight",
                default_reason="straight bars",
            ),
            positive("bend_ratio", "For bent bars: mandrel diameter over bar diameter.", "1", "D_φ", False),
            Param(
                "cycles",
                "Number of load cycles.",
                unit="1",
                symbol="N",
                default=1000000.0,
                default_reason="the number that 6.8.5 and 6.8.7 use",
                hard_min=10000.0,
                hard_max=1000000000.0,
            ),
            Param(
                "yield_strength",
                "Characteristic yield strength of the bars.",
                unit="MPa",
                symbol="f_yk",
                default=500.0,
                default_reason="B500 bars",
                hard_min=250.0,
                hard_max=600.0,
            ),
            Param(
                "steel_factor",
                "Partial factor of the bars for fatigue.",
                unit="1",
                symbol="γ_Sf",
                default=1.15,
                default_reason="2.4.2.4",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "load_factor",
                "Partial factor of the fatigue load.",
                unit="1",
                symbol="γ_Ff",
                default=1.0,
                default_reason="2.4.2.3",
                hard_min=1.0,
                hard_max=1.5,
            ),
            positive(
                "largest_pressure",
                "Largest pressure at a fibre of the concrete under the frequent loads.",
                "MPa",
                "σ_cmax",
                False,
            ),
            zero(
                "smallest_pressure",
                "Smallest pressure at the same fibre. Zero if it changes to tension.",
                "MPa",
                "σ_cmin",
                "the pressure falls to zero",
            ),
            replace(CYLINDER, required=False),
            Param(
                "first_age",
                "Age of the concrete at the first changing load.",
                unit="day",
                symbol="t_0",
                default=28.0,
                default_reason="a common age",
                hard_min=3.0,
            ),
            replace(CEMENT, default="normal", default_reason="the most common class"),
            ALPHA_CC,
            SAFETY,
        ),
        outputs=(
            Output("utilization", "Largest use of bars and concrete.", "percent", "η"),
            Output(
                "curve_range", "Characteristic stress range of the bars for this number of cycles.", "MPa", "Δσ_Rsk"
            ),
            Output("range_limit", "Largest stress range of the bars.", "MPa", "Δσ_lim"),
            Output("steel_use", "Use of the bars.", "percent", "η_s"),
            Output("simple_limit", "Stress range below which no more check is needed.", "MPa", "k_s"),
            Output("simple_check", "1 if the bars pass this simple rule, else 0.", "1", "ok_s"),
            Output("fatigue_strength", "Fatigue strength of the concrete.", "MPa", "f_cdfat"),
            Output("age_factor", "Factor for the age at the first load.", "1", "β_cc"),
            Output("stress_level", "Largest pressure over this strength.", "1", "E_max"),
            Output("level_limit", "Largest level by Expression (6.77).", "1", "E_lim"),
            Output("concrete_use", "Level over this limit.", "percent", "η_c"),
            Output("million_check", "Left side of Expression (6.72) for a million cycles, at most 1.", "1", "E_eq"),
        ),
        formulas=(
            "Δσ_Rsk = Δσ_N·ζ·(N_k/N)^(1/k)",
            "Straight and bent bars: Δσ_N = 162.5 MPa, N_k = 10⁶, k = 5 up to N_k and 9 above",
            "Welded: 58.5 MPa, couplers: 35 MPa, N_k = 10⁷, k = 3 and 5",
            "Bent bars: ζ = 0.35 + 0.026·D_φ ≤ 1",
            "γ_Ff·Δσ_s ≤ Δσ_lim = min(Δσ_Rsk, f_yk)/γ_Sf",
            "f_cdfat = 0.85·β_cc·f_cd·(1 − f_ck/250), β_cc = exp[s·(1 − √(28/t_0))], f_cd = α_cc·f_ck/γ_c",
            "E_max = σ_cmax/f_cdfat ≤ E_lim = 0.5 + 0.45·σ_cmin/f_cdfat, at most 0.9 up to C50 and 0.8 above",
            "E_eq = E_max + 0.43·√(1 − σ_cmin/σ_cmax) ≤ 1",
        ),
        assumptions=(
            "The stresses come from a cracked elastic section without tension in the concrete, for example from mechanical/R-2511.",
            "For buildings the largest stress range may stand for the damage equivalent one (6.8.5 (3)).",
        ),
        limitations=(
            SCOPE_EN,
            "The concrete passes if one of the two rules holds. Rule (6.72) is for one million cycles with the damage equivalent stresses.",
            "Not for tendons. For road and railway bridges the equivalent stresses come from EN 1992-2.",
            "For the links the stress range comes from a truss with a steeper strut (6.8.2 (3)).",
        ),
        sources=(
            en1992("6.8.4, Table 6.3N and Figure 6.30", "Fatigue strength of bars."),
            en1992("6.8.5 to 6.8.7", "Checks of bars and concrete."),
            en1992("2.4.2.3, 2.4.2.4 and 3.1.2 (6)", "Partial factors and age."),
        ),
        related=(
            "mechanical/R-2511",
            "mechanical/R-2906",
            "mechanical/C-1418",
            "mechanical/R-6407",
        ),
        formula=_formula,
    )
)
