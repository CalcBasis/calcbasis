"""mechanical/F-9308 — leakage of a compressed air network from a pressure drop test."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._air import gauge
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-9308"

FLUKE_LEAKS = Source(
    title="How to calculate compressed air system wasted air",
    publisher="Fluke",
    license_status="method_cited",
    url="https://www.fluke.com/en-us/learn/blog/leak-detection/compressed-air-leak-detection-profits",
    note="Read for V·(p_1 − p_2)/(t·14.7)·1.25, where 1.25 corrects to the normal pressure when it falls to about half, "
    "and for the leakage T/(T + t) from the times a compressor runs loaded and unloaded.",
)
EXPONENTIAL = Source(
    title="CalcBasis derivation: tank that empties through holes with choked flow",
    license_status="own_derivation",
    note="The leakage is proportional to the absolute pressure, so the pressure falls along an exponential curve.",
)


def _formula(v, ctx):
    patm = v["atmospheric_pressure"]
    p1, p2 = v["start_pressure"], v["end_pressure"]
    if p2 >= p1:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressure must fall during the test. No result is returned.",
            hint="Check that the two pressures were not swapped and that the compressor was off.",
        )
    mean = v["system_volume"] * (p1 - p2) / patm / v["test_time"]
    working = v["system_volume"] * (p1 + patm) / patm * math.log((p1 + patm) / (p2 + patm)) / v["test_time"]
    if p2 < 0.9:
        ctx.warn(
            "low_end_pressure",
            "Below about 0.9 bar the flow through the leaks is no longer choked; end the test at a higher pressure.",
        )
    out = {"leakage": working, "mean_leakage": mean, "rule_leakage": 1.25 * mean, "correction": working / mean}
    if v["compressor_flow"] is not None:
        out["leakage_share"] = working / v["compressor_flow"]
        if out["leakage_share"] > 0.1:
            ctx.warn(
                "leakage_high",
                f"{100.0 * out['leakage_share']:.0f} % of the delivery is lost through leaks. A well-kept network "
                "stays below about 10 %.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compressed air leak test: leakage from the fall of the pressure",
        version="1.0.0",
        summary=(
            "Air a network loses through leaks, measured without a flow meter: switch the compressor and all consumers "
            "off and take the time in which the pressure falls. Gives the leakage at working pressure and its share of "
            "the compressor delivery."
        ),
        keywords=(
            "leak test",
            "pressure decay test",
            "shutdown test",
            "air leakage rate",
            "receiver test",
            "leakage share",
            "compressed air losses",
            "漏气测试",
            "压降法",
            "保压测漏",
            "系统泄漏率",
            "管网漏气量",
        ),
        inputs=(
            positive("system_volume", "Volume of the receivers and the pipes in the test.", "L", "V"),
            gauge("start_pressure", "Pressure at the start, the working pressure.", "p_1"),
            gauge("end_pressure", "Pressure at the end, about half of it.", "p_2"),
            positive("test_time", "Time in which the pressure falls.", "min", "t"),
            positive("compressor_flow", "Free air the compressor delivers.", "L/min", "Q_K", required=False),
            ATMOSPHERE,
        ),
        outputs=(
            Output("leakage", "Free air lost at the start pressure.", "L/min", "Q_L"),
            Output("leakage_share", "Leakage over the delivery of the compressor.", "1", "x_L"),
            Output("mean_leakage", "Mean free air lost during the test.", "L/min", "Q_m"),
            Output("rule_leakage", "Mean value times 1.25, the usual rule.", "L/min", "Q_r"),
            Output("correction", "Leakage at the start pressure over the mean value.", "1", "k_p", intermediate=True),
        ),
        formulas=(
            "Q_m = V·(p_1 − p_2)/(p_atm·t)",
            "Q_L = V/t·(p_1 + p_atm)/p_atm·ln[(p_1 + p_atm)/(p_2 + p_atm)]",
            "Q_r = 1.25·Q_m",
            "k_p = Q_L/Q_m, x_L = Q_L/Q_K",
        ),
        assumptions=(
            "All consumers and the compressor are off, and the air keeps its temperature.",
            "The free air is counted at the atmospheric pressure of the site.",
        ),
        limitations=("Leaks inside machines that were shut off for the test do not count.",),
        sources=(FLUKE_LEAKS, EXPONENTIAL),
        related=("mechanical/F-9204", "mechanical/F-9302", "mechanical/F-9307", "mechanical/F-9303"),
        formula=_formula,
    )
)
