"""Shared inputs and gas law of the accumulator calculations."""

from __future__ import annotations

from calcbasis import CalcError, Param

from ._common import pressure

PRECHARGE_RATIO = 0.9
"""Highest usual precharge over the lowest working pressure of a bladder accumulator (Salhydro, NPTEL Lecture 29)."""

PRECHARGE = Param(
    "precharge_pressure",
    "Gauge pressure of the nitrogen without oil, at the working temperature.",
    unit="bar",
    symbol="p_0",
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_max=700.0,
    range_reason="common hydraulic systems work below about 700 bar; check the unit of the pressure",
)
LOW = pressure("minimum_pressure", "Lowest working gauge pressure, when the oil has been given out.", "p_1")
HIGH = pressure("maximum_pressure", "Highest working gauge pressure, when the accumulator is charged.", "p_2")


def yield_ratio(calc_id: str, v, exponent: float) -> float:
    """Usable oil volume over the gas volume of the accumulator."""
    patm = v["atmospheric_pressure"]
    p0, p1, p2 = v["precharge_pressure"], v["minimum_pressure"], v["maximum_pressure"]
    if p2 <= p1:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the maximum pressure ({p2:g} bar) must be above the minimum pressure ({p1:g} bar).",
            hint="Check that the two pressures were not swapped.",
        )
    if p0 > p1:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the precharge ({p0:g} bar) is above the minimum working pressure ({p1:g} bar); the "
            "accumulator would be empty before that pressure is reached.",
            hint=f"Usual is a precharge of about {PRECHARGE_RATIO:g} × the minimum pressure for a bladder.",
        )
    return ((p0 + patm) / (p1 + patm)) ** (1.0 / exponent) - ((p0 + patm) / (p2 + patm)) ** (1.0 / exponent)


def check_precharge(v, ctx) -> None:
    if v["precharge_pressure"] > PRECHARGE_RATIO * v["minimum_pressure"] * (1.0 + 1e-9):
        ctx.warn(
            "precharge_high",
            f"The precharge is above {PRECHARGE_RATIO:g} × the minimum working pressure; a bladder can then touch the "
            "oil valve on every cycle.",
        )
