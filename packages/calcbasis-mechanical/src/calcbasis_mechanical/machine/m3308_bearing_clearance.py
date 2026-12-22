"""mechanical/M-3308 — shaft tolerance for a wanted clearance of a plain bearing (ISO 12129-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need

CALC_ID = "mechanical/M-3308"
ISO_12129 = Source(
    title="ISO 12129-1:1995, Plain bearings — Tolerances — Part 1: Fits (as IS 14803 (Part 1):2000)",
    publisher="ISO, 1995; Bureau of Indian Standards, 2000",
    license_status="cite_only",
    section="4 to 8 and table 1",
    url="https://law.resource.org/pub/in/bis/S01/is.14803.1.2000.pdf",
    note="Read in the identical Indian Standard for the definition of the mean relative clearance, its steps from 0.56 to 3.15 per mille and "
    "the rule for the tolerance grades. The table of deviations is not reproduced; rows of it are verification cases.",
)
EXPANSION = Source(
    title="Clearance of a warm bearing",
    license_status="own_derivation",
    note="Shaft and bearing both grow freely with their own temperature: ΔS = D·(α_B·(t_B − 20) − α_S·(t_S − 20)).",
)
SERIES = (0.56, 0.8, 1.12, 1.32, 1.6, 1.9, 2.24, 3.15)


def _formula(v, ctx):
    d, bore, shaft = v["diameter"], v["bore_tolerance"], v["shaft_tolerance"]
    mean = v["relative_clearance"] * d
    upper = -math.floor(mean - (bore + shaft) / 2.0 + 0.5 + 1e-9)
    lower = upper - shaft
    least, most = -upper, bore - lower
    if least <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tolerances of {bore:g} and {shaft:g} µm use up the mean clearance of {mean:.3g} µm.",
            hint="Take finer tolerance grades or a larger relative clearance.",
        )
    out = {
        "mean_clearance": mean,
        "shaft_upper_deviation": upper,
        "shaft_lower_deviation": lower,
        "smallest_clearance": least,
        "largest_clearance": most,
        "smallest_relative": least / d,
        "largest_relative": most / d,
        "next_standard_step": min(SERIES, key=lambda step: abs(step - v["relative_clearance"])),
    }
    warm = ("shaft_temperature", "bearing_temperature")
    if any(v[name] is not None for name in warm):
        need(CALC_ID, v, "the warm clearance", *warm)
        change = d * (
            v["bearing_expansion"] * (v["bearing_temperature"] - 20.0)
            - v["shaft_expansion"] * (v["shaft_temperature"] - 20.0)
        )
        out["clearance_change"] = 1000.0 * change
        out["warm_smallest"] = least + 1000.0 * change
        out["warm_largest"] = most + 1000.0 * change
        if out["warm_smallest"] <= 0.0:
            ctx.warn("warm_seizure", "The warm shaft fills the bearing. It can seize. Take more clearance.")
    if not 0.56 <= v["relative_clearance"] <= 3.15:
        ctx.warn("outside_series", "The standard covers mean relative clearances from 0.56 to 3.15 per mille.")
    if shaft > bore:
        ctx.warn("shaft_coarser", "The standard makes the shaft one grade finer than the bore, not coarser.")
    return out


def _temperature(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="degC", symbol=symbol, required=False)


def _expansion(name: str, text: str, symbol: str, value: float, reason: str) -> Param:
    return positive(name, text, "1/K", symbol, required=False, default=value, default_reason=reason)


register(
    Calculation(
        id=CALC_ID,
        name="Plain bearing clearance and shaft tolerance (ISO 12129-1)",
        version="1.0.0",
        summary="Shaft deviations that give a plain bearing with an H bore the wanted mean clearance, the smallest and largest clearance after "
        "machining, and what is left of it when shaft and bearing are warm.",
        keywords=(
            "plain bearing clearance",
            "journal bearing clearance",
            "relative clearance per mille",
            "bearing fit PSI 1.12",
            "ISO 12129-1",
            "DIN 31698",
            "shaft tolerance plain bearing",
            "bearing clearance when hot",
            "滑动轴承 间隙",
            "相对间隙",
            "轴瓦间隙",
            "滑动轴承 配合 公差",
            "热态间隙",
            "轴颈 偏差",
        ),
        inputs=(
            positive("diameter", "Nominal diameter.", "mm", "D"),
            positive("relative_clearance", "Wanted mean clearance over diameter.", "mm/m", "ψ_m"),
            positive("bore_tolerance", "Tolerance of the H bore, for example IT7.", "um", "T_B"),
            positive("shaft_tolerance", "Tolerance of the shaft, one grade finer, for example IT6.", "um", "T_S"),
            _temperature("shaft_temperature", "Temperature of the shaft in service.", "t_S"),
            _temperature("bearing_temperature", "Temperature of the bearing in service.", "t_B"),
            _expansion("shaft_expansion", "Thermal expansion of the shaft.", "α_S", 11.5e-6, "steel"),
            _expansion("bearing_expansion", "Thermal expansion of the bearing body.", "α_B", 11.5e-6, "steel body"),
        ),
        outputs=(
            Output("shaft_upper_deviation", "Upper deviation of the shaft, whole µm.", "um", "e_s"),
            Output("shaft_lower_deviation", "Lower deviation of the shaft.", "um", "e_i"),
            Output("smallest_clearance", "Smallest clearance after machining.", "um", "S_min"),
            Output("largest_clearance", "Largest clearance after machining.", "um", "S_max"),
            Output("warm_smallest", "Smallest clearance in service.", "um", "S_wmin"),
            Output("warm_largest", "Largest clearance in service.", "um", "S_wmax"),
            Output("smallest_relative", "Smallest clearance over diameter.", "mm/m", "ψ_min"),
            Output("largest_relative", "Largest clearance over diameter.", "mm/m", "ψ_max"),
            Output("next_standard_step", "Nearest step of the standard for the mean clearance.", "mm/m", "ψ_n"),
            Output("mean_clearance", "Wanted mean clearance.", "um", "S_m", intermediate=True),
            Output("clearance_change", "Change of the clearance by heat.", "um", "ΔS", intermediate=True),
        ),
        formulas=(
            "S_m = ψ_m·D, e_s = −(S_m − (T_B + T_S)/2) rounded to 1 µm, e_i = e_s − T_S",
            "S_min = −e_s, S_max = T_B − e_i, ψ_min = S_min/D, ψ_max = S_max/D",
            "ψ_n from 0.56, 0.8, 1.12, 1.32, 1.6, 1.9, 2.24, 3.15 per mille",
            "ΔS = D·(α_B·(t_B − 20) − α_S·(t_S − 20))",
            "S_wmin = S_min + ΔS, S_wmax = S_max + ΔS",
        ),
        assumptions=(
            "Hole basis: the bore starts at the nominal size and is larger by up to its tolerance.",
            "Shaft and bearing body expand freely. A thin bush in a stiff housing grows with the housing.",
        ),
        limitations=(
            "The standard uses the mean of a range of diameters. This calculation uses the diameter itself, so it can differ by a few µm.",
            "Bushes that are pressed in get smaller. Add that change of the bore.",
            "It does not tell which clearance the oil film needs. Check that with a journal bearing calculation.",
        ),
        sources=(ISO_12129, EXPANSION),
        related=("mechanical/M-3301", "mechanical/M-3306", "mechanical/M-3409", "mechanical/M-1003"),
        formula=_formula,
    )
)
