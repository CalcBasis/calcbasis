"""mechanical/M-2010 — first-cycle yield of a shaft under steady and changing stress (Langer line)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-2010"
LANGER = Source(
    title="Yield line in the diagram of mean stress and stress amplitude",
    license_status="own_derivation",
    note="The highest stress of a cycle is the mean stress plus the amplitude. It stays elastic as long as σ_m + σ_a is below the "
    "yield strength, which is a straight line through R_e on both axes (Langer). It crosses the Goodman line "
    "σ_a/σ_D + σ_m/R_m = 1 at one ratio of the two stresses.",
)


def _part(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, default=0.0, default_reason="no such stress", hard_min=0.0)


def _formula(v, ctx):
    sa, sm, ta, tm = (v[k] for k in ("normal_amplitude", "normal_mean", "shear_amplitude", "shear_mean"))
    top = math.sqrt((sa + sm) ** 2 + 3.0 * (ta + tm) ** 2)
    if top == 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: all stresses are zero.",
            hint="Give the stresses at the notch, for example from mechanical/M-2006.",
        )
    amplitude, mean = math.hypot(sa, math.sqrt(3.0) * ta), math.hypot(sm, math.sqrt(3.0) * tm)
    strength = v["yield_strength"]
    out = {
        "peak_stress": top,
        "yield_safety": strength / top,
        "equivalent_amplitude": amplitude,
        "equivalent_mean": mean,
        "simple_safety": strength / (amplitude + mean),
    }
    limit, tensile = v["fatigue_limit"], v["tensile_strength"]
    if limit is not None or tensile is not None:
        need(CALC_ID, v, "the comparison with fatigue", "fatigue_limit", "tensile_strength")
        if tensile <= strength:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the tensile strength is not above the yield strength.",
                hint="Check the two strengths.",
            )
        fatigue = 1.0 / (amplitude / limit + mean / tensile)
        out["fatigue_safety"] = fatigue
        out["governing_safety"] = min(fatigue, out["yield_safety"])
        if limit < strength:
            cross = (strength - limit) * tensile / (tensile - limit)
            out.update(crossing_mean=cross, crossing_amplitude=strength - cross)
        if out["yield_safety"] < fatigue:
            ctx.warn("yield_governs", "The part yields in the first cycle before fatigue sets the limit.")
        if fatigue < 1.0:
            ctx.warn("fatigue_short", "The stress is above the Goodman line: the part breaks after a limited life.")
    if out["yield_safety"] < 1.0:
        ctx.warn("yields", "The highest stress of the first cycle is above the yield strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="First-cycle yield under steady and changing stress",
        version="1.0.0",
        summary="Safety against yield in the first load cycle (Langer line) of a shaft or other part under steady and changing "
        "bending, tension and torsion, compared with the safety against fatigue (Goodman).",
        keywords=(
            "first cycle yield",
            "Langer line",
            "static yield check shaft",
            "yield or fatigue governs",
            "mean stress amplitude yield",
            "首周屈服",
            "首次循环屈服",
            "Langer 线",
            "屈服还是疲劳控制",
            "静强度校核 交变应力",
        ),
        inputs=(
            _part("normal_amplitude", "Amplitude of the normal stress from bending and tension.", "σ_a"),
            _part("normal_mean", "Mean normal stress, without its sign.", "σ_m"),
            _part("shear_amplitude", "Amplitude of the shear stress from torsion.", "τ_a"),
            _part("shear_mean", "Mean shear stress, without its sign.", "τ_m"),
            positive("yield_strength", "Yield strength.", "MPa", "R_e"),
            optional("tensile_strength", "Tensile strength, for the comparison with fatigue.", "MPa", "R_m"),
            optional("fatigue_limit", "Fatigue limit of the part with its notch, size and surface.", "MPa", "σ_D"),
        ),
        outputs=(
            Output("yield_safety", "Yield strength over highest equivalent stress.", "1", "S_F"),
            Output("peak_stress", "Highest equivalent stress in the cycle.", "MPa", "σ_max"),
            Output("simple_safety", "Safety when both equivalent stresses are simply added.", "1", "S_F,s"),
            Output("equivalent_amplitude", "Equivalent stress amplitude.", "MPa", "σ_va"),
            Output("equivalent_mean", "Equivalent mean stress.", "MPa", "σ_vm"),
            Output("fatigue_safety", "Safety against fatigue (Goodman).", "1", "S_D"),
            Output("governing_safety", "The smaller of the two.", "1", "S_min"),
            Output("crossing_mean", "Mean stress where yield line and Goodman line cross.", "MPa", "σ_m,x"),
            Output("crossing_amplitude", "Amplitude at this point.", "MPa", "σ_a,x"),
        ),
        formulas=(
            "σ_max = √[(σ_a + σ_m)² + 3·(τ_a + τ_m)²], S_F = R_e/σ_max",
            "σ_va = √(σ_a² + 3·τ_a²), σ_vm = √(σ_m² + 3·τ_m²), S_F,s = R_e/(σ_va + σ_vm)",
            "1/S_D = σ_va/σ_D + σ_vm/R_m",
            "σ_m,x = (R_e − σ_D)·R_m/(R_m − σ_D), σ_a,x = R_e − σ_m,x",
        ),
        assumptions=(
            "Bending and torsion reach their highest values at the same time and place.",
            "Load starts from zero stress; amplitude and mean stress grow together.",
            "Tough material with the same yield strength in tension and compression.",
        ),
        limitations=(
            "Tough steel evens out the notch stress in the first cycle. Use nominal stresses for the yield check of such "
            "parts and notch stresses for brittle or hardened ones.",
            "For the fatigue side put the fatigue notch factor on the amplitude or in the fatigue limit, not in both.",
        ),
        sources=(LANGER,),
        related=("mechanical/M-2006", "mechanical/M-2007", "mechanical/M-2009"),
        formula=_formula,
    )
)
