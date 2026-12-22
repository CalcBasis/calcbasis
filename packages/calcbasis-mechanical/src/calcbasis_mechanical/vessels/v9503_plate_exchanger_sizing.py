"""mechanical/V-9503 — plate heat exchanger: number of plates and channels for a duty."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .v9002_lmtd import TEMPERATURES, check_streams, counterflow_lmtd

CALC_ID = "mechanical/V-9503"

METHOD = Source(
    title="Rate equation Q = U·A·F·ΔT_lm and plate count of a gasketed plate heat exchanger; conventions as in "
    "Shah and Sekulić, Fundamentals of Heat Exchanger Design, and Kakaç and Liu, Heat Exchangers",
    license_status="method_cited",
    note="A pack of N plates has N − 1 channels and N − 2 plates that transfer heat, because the two end plates "
    "have fluid on one side only. The thermal plates needed are the area over the effective area of one plate, "
    "rounded up; the total is made odd so that both fluids get the same number of channels. With more than "
    "one pass the channels of a side are divided evenly among its passes. The books were not read; the count "
    "of channels and the two end plates that transfer no heat were found on 2026-12-22 in an open-access "
    "chapter on plate exchangers (IntechOpen 48647).",
)


def _formula(v, ctx):
    check_streams(v, CALC_ID)
    _dt1, _dt2, lmtd = counterflow_lmtd(v, CALC_ID)
    f = v["correction_factor"]
    passes = v["passes"]
    area = v["heat_duty"] * 1e3 / (v["overall_coefficient"] * f * lmtd)
    thermal = math.ceil(area / v["plate_area"] - 1e-9)
    thermal = max(thermal, 1)
    total = thermal + 2
    if total % 2 == 0:
        total += 1
    channels = (total - 1) // 2
    while channels % passes:
        channels += 1
    total = 2 * channels + 1
    thermal = total - 2
    installed = thermal * v["plate_area"]
    if passes > 1 and f > 0.99:
        ctx.warn(
            "check_correction_factor",
            "With more than one pass on each side some channels run in parallel flow; a correction factor of "
            "1 holds only for a single pass in counterflow.",
        )
    if lmtd < 3.0:
        ctx.warn("small_temperature_difference", f"ΔT_lm = {lmtd:.2f} K is small; the size is very sensitive to it.")
    return {
        "required_area": area,
        "total_plates": float(total),
        "thermal_plates": float(thermal),
        "channels_per_side": float(channels),
        "channels_per_pass": float(channels // passes),
        "installed_area": installed,
        "area_margin": installed / area - 1.0,
        "log_mean_temperature_difference": lmtd,
    }


def _positive(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Plate heat exchanger: number of plates for a duty",
        version="1.0.0",
        summary=(
            "Heat transfer area a plate heat exchanger needs for a duty and the number of plates and channels "
            "that provide it, with the same number of passes on both sides, and the surplus area of the "
            "rounded-up plate pack."
        ),
        keywords=(
            "plate heat exchanger sizing",
            "number of plates",
            "plate count",
            "gasketed plate exchanger",
            "channels per pass",
            "PHE",
            "板式换热器选型",
            "板片数",
            "板式换热器",
            "流道数",
            "板换",
        ),
        inputs=(
            _positive("heat_duty", "Heat to be transferred.", "kW", "Q"),
            *TEMPERATURES,
            _positive(
                "overall_coefficient",
                "Overall heat transfer coefficient with fouling (from mechanical/V-9501 and V-9008, or from the "
                "maker). No default.",
                "W/(m**2*K)",
                "U",
            ),
            Param(
                "correction_factor",
                "Correction factor F on the counterflow log mean temperature difference: 1 for one pass on each "
                "side in counterflow, lower for multi-pass arrangements. No default.",
                unit="1",
                symbol="F",
                hard_min=0.5,
                hard_max=1.0,
            ),
            _positive("plate_area", "Effective heat transfer area of one plate (developed area).", "m**2", "a_p"),
            Param(
                "passes",
                "Number of passes, the same on both sides (1 for most duties).",
                unit="1",
                symbol="n_p",
                whole=True,
                hard_min=1.0,
                hard_max=8.0,
            ),
        ),
        outputs=(
            Output("required_area", "Heat transfer area needed.", "m**2", "A"),
            Output("total_plates", "Number of plates in the pack, end plates included.", "1", "N"),
            Output("thermal_plates", "Plates that transfer heat, N − 2.", "1", "N_e"),
            Output("channels_per_side", "Channels of each fluid.", "1", "N_c"),
            Output("channels_per_pass", "Parallel channels in each pass.", "1", "N_cp"),
            Output("installed_area", "Area of the plate pack, N_e·a_p.", "m**2", "A_i"),
            Output("area_margin", "Surplus area over the area needed.", "1", "A_i/A − 1"),
            Output(
                "log_mean_temperature_difference",
                "Counterflow log mean temperature difference.",
                "delta_degC",
                "ΔT_lm",
                intermediate=True,
            ),
        ),
        formulas=(
            "A = Q/(U·F·ΔT_lm)",
            "N_e = ⌈A/a_p⌉, N = N_e + 2 (made odd), N_c = (N − 1)/2 (a multiple of n_p)",
            "A_i = (N − 2)·a_p",
        ),
        assumptions=(
            "Both fluids have the same number of channels and passes; end plates do not transfer heat.",
            "Constant overall coefficient and heat capacities.",
        ),
        limitations=(
            "The overall coefficient depends on the channel velocity and so on the plate count: check it with "
            "mechanical/V-9501 for the channels per pass found here, and the pressure drop with "
            "mechanical/V-9502, and repeat if needed.",
            "No unequal pass arrangements, no mixed plate patterns, no frame capacity check.",
        ),
        sources=(METHOD,),
        related=("mechanical/V-9501", "mechanical/V-9502", "mechanical/V-9002", "mechanical/V-9011"),
        formula=_formula,
    )
)
