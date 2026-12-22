"""Shared source, inputs and Lamé arithmetic of the interference fit calculations (M-24xx)."""

from __future__ import annotations

from calcbasis import CalcError, Param, Source

LAME = Source(
    title="Two thick-walled cylinders pressed together (Lamé equations, plane stress)",
    license_status="own_derivation",
    note="Under the joint pressure p the hub bore widens by p·d/E_h·[(1 + Q²)/(1 − Q²) + ν_h] and the shaft shrinks "
    "by p·d/E_s·[(1 + q²)/(1 − q²) − ν_s], with Q = d/D and q = d_i/d. The two add up to the effective "
    "interference. DIN 7190-1 and GB/T 5371 use the same elastic relations; neither text was read.",
)


def _size(name: str, text: str, symbol: str, zero: bool = False) -> Param:
    extra = {"default": 0.0, "default_reason": "solid shaft"} if zero else {}
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=not zero, **extra)


def _modulus(name: str, text: str, symbol: str) -> Param:
    return Param(
        name,
        text,
        unit="MPa",
        symbol=symbol,
        default=206000.0,
        default_reason="steel",
        hard_min=0.0,
        hard_min_exclusive=True,
    )


def _poisson(name: str, text: str, symbol: str) -> Param:
    return Param(
        name,
        text,
        symbol=symbol,
        default=0.3,
        default_reason="steel",
        hard_min=0.0,
        hard_max=0.5,
        range_reason="Poisson's ratio of solids lies between 0 and 0.5",
    )


GEOMETRY = (
    _size("joint_diameter", "Nominal diameter of the joint.", "d"),
    _size("hub_diameter", "Outside diameter of the hub.", "D"),
    _size("shaft_bore", "Bore of a hollow shaft.", "d_i", zero=True),
    _size("joint_length", "Length over which hub and shaft touch.", "l"),
)
MATERIAL = (
    _modulus("hub_modulus", "Modulus of elasticity of the hub.", "E_h"),
    _poisson("hub_poisson_ratio", "Poisson's ratio of the hub.", "ν_h"),
    _modulus("shaft_modulus", "Modulus of elasticity of the shaft.", "E_s"),
    _poisson("shaft_poisson_ratio", "Poisson's ratio of the shaft.", "ν_s"),
)
INTERFERENCE_LOSS = Param(
    "interference_loss",
    "Interference lost because the surface peaks are flattened when the parts are joined.",
    unit="um",
    symbol="G",
    default=0.0,
    default_reason="no loss; give it for rough surfaces",
    hard_min=0.0,
)


def friction(name: str, text: str, symbol: str, required: bool = False) -> Param:
    return Param(
        name,
        text,
        symbol=symbol,
        required=required,
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=1.0,
        range_reason="friction coefficients of metal joints are well below 1",
    )


def ratios(calc_id: str, v) -> tuple[float, float]:
    """(Q = d/D, q = d_i/d), after checking the order of the diameters."""
    d = v["joint_diameter"]
    if not v["shaft_bore"] < d < v["hub_diameter"]:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the diameters must rise from the shaft bore over the joint to the outside of the hub.",
            hint="Give shaft_bore below joint_diameter and hub_diameter above it.",
        )
    return d / v["hub_diameter"], v["shaft_bore"] / d


def effective(calc_id: str, v, name: str) -> float:
    """Interference left after joining, in µm."""
    left = v[name] - v["interference_loss"]
    if left <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: no interference is left after a loss of {v['interference_loss']:g} µm.",
            hint=f"Choose a tighter fit, so that {name} is above interference_loss.",
        )
    return left


def joint_pressure(v, big: float, small: float, interference: float) -> float:
    """Joint pressure in MPa for an effective diametral interference in µm."""
    hub = ((1.0 + big**2) / (1.0 - big**2) + v["hub_poisson_ratio"]) / v["hub_modulus"]
    shaft = ((1.0 + small**2) / (1.0 - small**2) - v["shaft_poisson_ratio"]) / v["shaft_modulus"]
    return interference * 1e-3 / (v["joint_diameter"] * (hub + shaft))
