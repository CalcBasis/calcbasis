"""mechanical/M-2208 — Woodruff key: pressure and shear from the shape of the key."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-2208"
SEGMENT = Source(
    title="Equilibrium of a disc-shaped key between shaft and hub",
    license_status="own_derivation",
    note="The side of the key is a part of a circle. A straight line at the shaft surface divides it into the area in the shaft "
    "and the area in the hub; its length times the key width is the shear area. The force 2·T/d acts evenly on each area.",
)


def _segment(diameter: float, height: float) -> float:
    """Area of a circle up to the given height."""
    r = diameter / 2.0
    return r * r * math.acos((r - height) / r) - (r - height) * math.sqrt(height * (diameter - height))


def _formula(v, ctx):
    d, disc, height, depth = v["shaft_diameter"], v["key_disc_diameter"], v["key_height"], v["shaft_depth"]
    if height > disc:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the key is higher than the diameter of its disc.",
            hint="A Woodruff key is slightly less than half of a disc.",
        )
    if not depth < height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the key does not stand out of the shaft.",
            hint="shaft_depth is the depth of the slot in the shaft; it has to be below key_height.",
        )
    if depth >= d / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slot reaches the middle of the shaft.",
            hint="Choose a smaller key or a thicker shaft.",
        )
    in_shaft = _segment(disc, depth)
    in_hub = _segment(disc, height) - in_shaft
    chord = 2.0 * math.sqrt(depth * (disc - depth))
    force = 2e3 * v["torque"] / d
    values = {
        "pressure_hub": force / in_hub,
        "pressure_shaft": force / in_shaft,
        "shear_stress": force / (chord * v["key_width"]),
    }
    out = {
        **values,
        "tangential_force": force / 1e3,
        "chord_length": chord,
        "hub_area": in_hub,
        "shaft_area": in_shaft,
    }
    uses = [
        values[name] / v[limit]
        for name, limit in (
            ("pressure_hub", "allowable_pressure_hub"),
            ("pressure_shaft", "allowable_pressure_shaft"),
            ("shear_stress", "allowable_shear_stress"),
        )
        if v[limit] is not None
    ]
    if uses:
        out["utilization"] = max(uses)
        out["allowable_torque"] = v["torque"] / max(uses)
        if max(uses) > 1.0 + 1e-9:
            ctx.warn("overloaded", "The key is overloaded; the utilization is above 1.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Woodruff key",
        version="1.0.0",
        summary="Pressure in hub and shaft and shear stress of a Woodruff key from the shape of its disc, with the torque for given "
        "limits.",
        keywords=(
            "woodruff key",
            "half moon key",
            "disc key",
            "半圆键",
            "半圆键强度",
            "半圆键挤压",
            "月牙键",
        ),
        inputs=(
            positive("torque", "Torque.", "N*m", "T"),
            positive("shaft_diameter", "Shaft diameter at the key.", "mm", "d"),
            positive("key_width", "Width of the key.", "mm", "b"),
            positive("key_disc_diameter", "Diameter of the disc from which the key is cut.", "mm", "D"),
            positive("key_height", "Full height of the key.", "mm", "h"),
            positive("shaft_depth", "Depth of the slot in the shaft.", "mm", "t"),
            optional("allowable_pressure_hub", "Allowable pressure of the hub.", "MPa", "p_N"),
            optional("allowable_pressure_shaft", "Allowable pressure of shaft and key.", "MPa", "p_W"),
            optional("allowable_shear_stress", "Allowable shear stress of the key.", "MPa", "τ_zul"),
        ),
        outputs=(
            Output("pressure_hub", "Pressure between key and hub.", "MPa", "p_2"),
            Output("pressure_shaft", "Pressure between key and shaft.", "MPa", "p_1"),
            Output("shear_stress", "Shear stress in the key at the shaft surface.", "MPa", "τ"),
            Output("utilization", "Largest ratio of a stress to its limit.", "1", "u"),
            Output("allowable_torque", "Torque for the given limits.", "N*m", "T_zul"),
            Output("tangential_force", "Force on the key.", "kN", "F"),
            Output("chord_length", "Length of the key at the shaft surface.", "mm", "l"),
            Output("hub_area", "Side area of the key in the hub.", "mm**2", "A_2"),
            Output("shaft_area", "Side area of the key in the shaft.", "mm**2", "A_1"),
        ),
        formulas=(
            "S(y) = R²·arccos((R − y)/R) − (R − y)·√(y·(D − y)), R = D/2",
            "A_1 = S(t), A_2 = S(h) − S(t), l = 2·√(t·(D − t))",
            "F = 2·T/d",
            "p_1 = F/A_1, p_2 = F/A_2, τ = F/(b·l)",
            "u = max(p_1/p_W, p_2/p_N, τ/τ_zul), T_zul = T/u",
        ),
        assumptions=(
            "The pressure is even over each side area.",
            "The shaft surface is taken as flat across the key width; t is measured there.",
        ),
        limitations=(
            "The deep slot weakens the shaft more than a parallel key; check the shaft with a notch factor.",
            "For alternating torque use lower limits.",
            "Dimensions of standard keys are inputs; take them from the standard or the maker.",
        ),
        sources=(SEGMENT,),
        related=("mechanical/M-2205", "mechanical/M-1501", "mechanical/M-2503"),
        formula=_formula,
    )
)
