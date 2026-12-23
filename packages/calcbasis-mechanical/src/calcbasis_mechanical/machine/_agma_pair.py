"""Inputs and forces of a pair of external spur or helical gears for the AGMA stress equations (M-4301, M-4302)."""

from __future__ import annotations

import math
from typing import NamedTuple

from calcbasis import CalcError, Param

from ._drive import positive, whole
from ._strength import need


class Pair(NamedTuple):
    pinion: float  # pitch diameter in mm
    ratio: float
    force: float  # tangential force in N
    speed: float | None  # pitch line speed in m/s
    module: float  # transverse module in mm
    helix: float  # rad
    overlap: float  # face width over axial pitch


def factor(name: str, text: str, symbol: str, default: float | None = None, reason: str = "") -> Param:
    more = {} if default is None else {"default": default, "default_reason": reason}
    return positive(name, text, None, symbol, **more)


POWER = positive("power", "Power that the pair passes on; needs pinion_speed.", "kW", "P", required=False)
SPEED = positive("pinion_speed", "Speed of the pinion.", "rpm", "n_P", required=False)
FORCE = positive(
    "tangential_force", "Tangential force at the pitch circle, instead of the power.", "kN", "W_t", required=False
)
GEOMETRY = (
    positive("normal_module", "Normal module; for spur gears the module.", "mm", "m_n"),
    factor("pinion_teeth", "Number of teeth of the pinion.", "z_P"),
    factor("gear_teeth", "Number of teeth of the gear.", "z_G"),
    Param(
        "helix_angle",
        "Helix angle at the pitch circle; 0 for spur gears.",
        unit="deg",
        symbol="ψ",
        default=0.0,
        default_reason="spur gears",
        hard_min=0.0,
        hard_max=45.0,
    ),
    positive("face_width", "Net face width of the narrower gear.", "mm", "F"),
)
LOAD = (
    factor("dynamic_factor", "Dynamic factor, for example from mechanical/M-4305.", "K_v"),
    factor("distribution_factor", "Load distribution factor, for example from mechanical/M-4306.", "K_m"),
    factor("overload_factor", "Overload factor for shocks from the motor and the machine.", "K_o", 1.0, "uniform load"),
    factor("size_factor", "Size factor.", "K_s", 1.0, "usual size of teeth"),
)


def pair(calc_id: str, v) -> Pair:
    zp, zg = whole(calc_id, v["pinion_teeth"], "pinion_teeth", 5), whole(calc_id, v["gear_teeth"], "gear_teeth", 5)
    if zg < zp:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the gear has {zg} teeth and the pinion {zp}.",
            hint="Name the smaller wheel the pinion.",
        )
    helix = math.radians(v["helix_angle"])
    module = v["normal_module"] / math.cos(helix)
    diameter = module * zp
    speed = None if v["pinion_speed"] is None else math.pi * diameter * v["pinion_speed"] / 60000.0
    if v["tangential_force"] is not None:
        if v["power"] is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{calc_id}: both power and tangential_force are given.",
                hint="Give one of them.",
            )
        force = v["tangential_force"] * 1e3
    else:
        need(calc_id, v, "the tangential force", "power", "pinion_speed")
        force = v["power"] * 1e3 / speed
    overlap = v["face_width"] * math.sin(helix) / (math.pi * v["normal_module"])
    return Pair(diameter, zg / zp, force, speed, module, helix, overlap)


def warn_overlap(ctx, p: Pair) -> None:
    if p.helix > 0.0 and p.overlap < 1.0 - 1e-9:
        ctx.warn(
            "low_overlap",
            f"The face width covers only {p.overlap:.2g} of the axial pitch. The helical factors are meant for an overlap of at "
            "least 1; with less, the gears act more like spur gears.",
        )


def basic_outputs(p: Pair, power: bool) -> dict:
    out = {"pinion_diameter": p.pinion, "axial_overlap": p.overlap}
    if power:
        out |= {"force": p.force / 1e3, "pitch_line_velocity": p.speed}
    return out
