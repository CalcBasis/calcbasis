"""mechanical/M-1308 — equivalent constant load of a load spectrum."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-1308"
POWER_MEAN = Source(
    title="Constant load with the same linear damage as a load spectrum",
    license_status="own_derivation",
    note="With a life line N ∝ F^(−k) and damage added up linearly, a load step does the damage n·F^k. The constant load with the "
    "same damage in the reference number of cycles is the power mean. A ramp is integrated over its cycles.",
)


def _power_mean(low: float, high: float, k: float, cut: float) -> float:
    """Mean of x^k over a ramp from low to high; values below cut count as zero."""
    if high < cut or high == 0.0:
        return 0.0
    if high - low <= 1e-9 * high:
        return high**k
    start = max(low, cut)
    return high ** (k + 1.0) * (1.0 - (start / high) ** (k + 1.0)) / ((k + 1.0) * (high - low))


def _formula(v, ctx):
    k, cut = v["life_exponent"], v["cutoff_load"]
    steps, cycles = [], 0.0
    for row in v["spectrum"]:
        first = row["load"]
        last = first + row["load_change"]
        if last < 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a ramp ends below zero.",
                hint="load_change is added to load; use separate rows for loads that change direction.",
            )
        steps.append((min(first, last), max(first, last), row["cycles"]))
        cycles += row["cycles"]
    peak = max((high for _, high, n in steps if n > 0.0), default=0.0)
    if cycles == 0.0 or peak == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the spectrum has no loaded cycles.",
            hint="Give at least one step with a load and a number of cycles above zero.",
        )
    # Loads relative to the peak keep high powers in range.
    parts = [n * _power_mean(low / peak, high / peak, k, cut / peak) for low, high, n in steps]
    total = sum(parts)
    if total == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: all loads are below cutoff_load.",
            hint="Then the spectrum does no damage by this rule. Lower cutoff_load to see the effect of small loads.",
        )
    reference = v["reference_cycles"] or cycles
    worst = max(range(len(parts)), key=lambda i: parts[i])
    equivalent = peak * (total / reference) ** (1.0 / k)
    out = {
        "equivalent_load": equivalent,
        "total_cycles": cycles,
        "peak_load": peak,
        "load_ratio": equivalent / peak,
        "critical_step": float(worst + 1),
        "critical_share": 100.0 * parts[worst] / total,
        "peak_cycles": total,
    }
    if v["nominal_load"] is not None:
        out["application_factor"] = equivalent / v["nominal_load"]
    if equivalent > peak * (1.0 + 1e-12):
        ctx.warn(
            "above_peak",
            "The reference number of cycles is smaller than the spectrum, so the equivalent load is above the largest load. "
            "Check the static strength with the real peak.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent load of a load spectrum",
        version="1.0.0",
        summary="Constant load that does the same fatigue damage as a spectrum of load steps and ramps, with the application factor "
        "and the step that does most of the damage.",
        keywords=(
            "equivalent load",
            "load spectrum",
            "duty cycle fatigue",
            "power mean load",
            "application factor from spectrum",
            "damage equivalent torque",
            "等效载荷",
            "载荷谱",
            "当量载荷",
            "使用系数",
        ),
        inputs=(
            Param(
                "spectrum",
                "Steps of the spectrum, one row each. Use one kind of load throughout, as a share of a reference load.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param("load", "Load of the step, or at the start of a ramp.", symbol="F_i", hard_min=0.0),
                    Param(
                        "load_change",
                        "Change of the load during the step, for a ramp.",
                        symbol="ΔF_i",
                        default=0.0,
                        default_reason="constant load",
                    ),
                    Param("cycles", "Number of cycles of the step.", symbol="n_i", hard_min=0.0),
                ),
            ),
            positive(
                "life_exponent",
                "Exponent k of the life line N ∝ F^(−k): 3 for ball bearings, for gears and parts from their S-N line.",
                None,
                "k",
                hard_max=100.0,
            ),
            optional("reference_cycles", "Number of cycles of the constant load. Left out: all cycles.", None, "N_ref"),
            optional("nominal_load", "Nominal load for the application factor, on the same scale.", None, "F_n"),
            Param(
                "cutoff_load",
                "Loads below this value do no damage.",
                symbol="F_c",
                default=0.0,
                default_reason="every load counts, which is on the safe side",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("equivalent_load", "Constant load with the same damage.", "1", "F_eq"),
            Output("load_ratio", "Equivalent load over largest load.", "1", "λ"),
            Output("application_factor", "Equivalent load over nominal load.", "1", "K_A"),
            Output("peak_load", "Largest load of the spectrum.", "1", "F_max"),
            Output("peak_cycles", "Cycles at the largest load with the same damage.", "1", "N_max"),
            Output("total_cycles", "All cycles of the spectrum.", "1", "N"),
            Output("critical_step", "Row that does most of the damage.", "1", "i_max"),
            Output("critical_share", "Share of that row in the damage.", "percent", "s_max"),
        ),
        formulas=(
            "F_eq = (Σ n_i·F_i^k / N_ref)^(1/k), only for F_i ≥ F_c",
            "ramp from F_i to F_j = F_i + ΔF_i: F_i^k → (F_j^(k+1) − F_i^(k+1))/((k + 1)·ΔF_i)",
            "N_max = Σ n_i·(F_i/F_max)^k",
            "λ = F_eq/F_max, K_A = F_eq/F_n",
        ),
        assumptions=(
            "The life line is straight on log scales with one exponent, and damage adds up linearly.",
            "The order of the loads does not matter.",
        ),
        limitations=(
            "Rare high loads can yield the part; check them for static strength.",
            "Loads with changing direction or mean value need a mean stress correction first.",
        ),
        sources=(POWER_MEAN,),
        related=("mechanical/M-1306", "mechanical/M-3005", "mechanical/M-1304"),
        formula=_formula,
    )
)
