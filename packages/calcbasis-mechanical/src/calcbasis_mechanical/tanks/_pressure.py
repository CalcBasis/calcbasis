"""Small internal and external pressures of storage tanks (API 650, Appendices F and V)."""

from __future__ import annotations

from calcbasis import CalcError, Param

from ._common import WIND_SPEED, optional_zero, positive

VACUUM_LIMIT = 6.9  # kPa, Appendix V.1
INTERNAL_LIMIT = 18.0  # kPa, Appendix F.1.3

VACUUM = positive("external_pressure", "Specified external pressure (vacuum in the tank), without wind.", "kPa", "P_e")
MODULUS = positive("elastic_modulus", "Modulus of elasticity of the plates at the design temperature.", "MPa", "E")
ROOF_WEIGHT = optional_zero(
    "roof_weight", "Weight of the roof plates and of the framing attached to them.", "kN", "D_LR", "no weight counted"
)
ROOF_LOADS = (
    optional_zero("dead_load", "Dead load of the roof over the plan area.", "kPa", "D_L", "no dead load counted"),
    Param(
        "live_load",
        "Roof live load over the plan area.",
        unit="kPa",
        symbol="L_r",
        default=1.0,
        default_reason="the smallest roof live load of API 650",
        hard_min=0.0,
    ),
    optional_zero("snow_load", "Snow load over the plan area.", "kPa", "S", "no snow"),
)
WIND = WIND_SPEED


def check_vacuum(calc_id: str, pressure: float) -> None:
    if pressure > VACUUM_LIMIT * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: Appendix V of API 650 ends at an external pressure of 6.9 kPa, not {pressure:g} kPa.",
            hint="Design the tank as a pressure vessel, for example with mechanical/V-3013.",
        )


def check_internal(calc_id: str, pressure: float) -> None:
    if pressure > INTERNAL_LIMIT * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: Appendix F of API 650 ends at an internal pressure of 18 kPa, not {pressure:g} kPa.",
            hint="API Standard 620 covers higher pressures, up to 103 kPa.",
        )


def roof_pressure(dead: float, live: float, snow: float, vacuum: float) -> float:
    """Total design pressure on the roof P_r in kPa (V.7)."""
    top = max(live, snow)
    return max(dead + top + 0.4 * vacuum, dead + vacuum + 0.4 * top)


def wind_pressure(speed: float) -> float:
    return 1.48 * (speed / 190.0) ** 2


def stability_factor(vacuum: float) -> float:
    """ψ for wind together with vacuum (V.8.1, condition 1)."""
    if vacuum <= 0.25:
        return 1.0
    if vacuum <= 0.70:
        return (vacuum + 0.70) / 0.95
    return min(vacuum / 0.48, 2.5)
