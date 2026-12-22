"""Shared inputs, sources and helpers of the clutch and brake calculations (M-71xx, M-72xx)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ._drive import positive

PRESSURE_LAWS = Source(
    title="Friction faces with even pressure and with even wear",
    license_status="own_derivation",
    note="New rigid faces press evenly. Once worn in, wear is even, and because wear grows with pressure times sliding "
    "speed the product of pressure and radius is then the same everywhere.",
)
FRICTION = positive(
    "friction_coefficient",
    "Sliding friction coefficient of the lining, from its maker. Use the low value for torque and the high one for forces.",
    None,
    "μ",
)
STATE = Param(
    "lining_state",
    "worn_in: even wear, the usual and lower result. new: even pressure.",
    kind="choice",
    choices=("worn_in", "new"),
    default="worn_in",
    default_reason="state for most of the life, on the safe side",
)
ALLOWABLE = positive(
    "allowable_pressure", "Allowable pressure of the lining, from its maker.", "MPa", "p_zul", required=False
)


def ring(calc_id: str, v) -> tuple[float, float]:
    """Outer and inner radius of the friction face."""
    outer, inner = v["outer_diameter"] / 2.0, v["inner_diameter"] / 2.0
    if inner >= outer:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the inner diameter of {2 * inner:g} mm is not smaller than the outer one of {2 * outer:g} mm.",
            hint="Give the outer and inner diameter of the lining.",
        )
    return outer, inner


def mean_radius(state: str, outer: float, inner: float) -> float:
    """Radius at which the friction force seems to act."""
    if state == "new":
        return 2.0 / 3.0 * (outer**3 - inner**3) / (outer**2 - inner**2)
    return (outer + inner) / 2.0


def peak_pressure(state: str, force: float, outer: float, inner: float, share: float = 1.0) -> float:
    """Largest pressure on the part ``share`` of a full ring."""
    if state == "new":
        return force / (share * math.pi * (outer**2 - inner**2))
    return force / (share * 2.0 * math.pi * inner * (outer - inner))


def pressure_check(ctx, pressure: float, allowable: float | None, result: dict) -> None:
    if allowable is None:
        return
    result["pressure_utilization"] = 100.0 * pressure / allowable
    if pressure > allowable * (1.0 + 1e-9):
        ctx.warn(
            "pressure_too_high",
            f"The largest pressure of {pressure:.4g} MPa is above the allowable {allowable:g} MPa. Use larger or more "
            "friction faces.",
        )
