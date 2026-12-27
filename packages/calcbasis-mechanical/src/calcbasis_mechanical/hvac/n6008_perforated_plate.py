"""mechanical/N-6008 — holes of a perforated plate supply."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_JETS, own

CALC_ID = "mechanical/N-6008"


def _formula(v, ctx):
    flow, velocity = v["flow"], v["hole_velocity"]
    free = flow / (3600.0 * velocity)
    hole = math.pi * (v["hole_diameter"] / 1000.0) ** 2 / 4.0
    holes = free / hole
    plate = v["plate_area"]
    ratio = free / plate
    out = {
        "free_area": free,
        "holes": holes,
        "open_ratio": ratio,
        "pressure_drop": v["density"] * velocity**2 / (2.0 * v["discharge"] ** 2),
        "hole_area": hole * 1e6,
        "pitch": 1000.0 * math.sqrt(plate / holes),
        "face_velocity": flow / (3600.0 * plate),
    }
    distance = v["distance"]
    if distance is not None and distance > 0.0:
        out["jet_velocity"] = velocity * min(1.0, 7.41 * math.sqrt(hole) / distance)
    if ratio > 0.05:
        ctx.warn(
            "very_open",
            "More than 5 % of the plate is open, so the plenum above it may no longer spread the air evenly.",
        )
    if ratio < 0.005:
        ctx.warn("very_closed", "Less than 0.5 % of the plate is open, which takes a large pressure and makes noise.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name=("Perforated plate supply: the velocity through the holes, how many there are and the pressure they take"),
        version="1.0.1",
        summary=(
            "Perforated plate or perforated ceiling supply: the free area that the air needs for the velocity the "
            "holes are to run at, the number of holes of a given size that makes it up, the share of the plate "
            "that is open, the pressure the plate takes, and the velocity that is left a short way below the "
            "plate, which is what the room feels."
        ),
        keywords=(
            "perforated plate supply",
            "perforated ceiling",
            "hole velocity",
            "free area ratio",
            "number of holes",
            "孔板送风",
            "孔板风口",
            "孔口速度",
            "开孔率",
            "孔数",
        ),
        inputs=(
            Param(
                "flow",
                "Air the plate supplies.",
                unit="m**3/h",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "hole_velocity",
                "Velocity the air is to have in a hole. 2 to 5 m/s is usual for a ceiling that serves people.",
                unit="m/s",
                symbol="v_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
                default=3.0,
                default_reason="a usual ceiling over people",
            ),
            Param(
                "hole_diameter",
                "Diameter of one hole.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                default=6.0,
                default_reason="a usual perforated ceiling",
            ),
            Param(
                "plate_area",
                "Area of the plate or of the part of the ceiling that is perforated.",
                unit="m**2",
                symbol="A_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge",
                "Discharge coefficient of a hole, which is how much less air goes through than the hole would let past. 0.6 to 0.8 for a plain drilled hole, up to 0.95 for a bell mouth.",
                unit="1",
                symbol="μ",
                hard_min=0.3,
                hard_max=1.0,
                default=0.7,
                default_reason="a plain drilled hole in a thin plate",
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "distance",
                "How far below the plate the velocity is reported. Leave it out not to report it.",
                unit="m",
                symbol="x",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
                required=False,
            ),
        ),
        outputs=(
            Output("free_area", "Free area the holes have to make up in all.", "m**2", "A_0"),
            Output("holes", "Holes of that diameter that are needed.", "1", "n"),
            Output("open_ratio", "Share of the plate that is open.", "1", "f"),
            Output("pressure_drop", "Pressure the plate takes.", "Pa", "Δp"),
            Output("hole_area", "Area of one hole.", "mm**2", "a"),
            Output("pitch", "Spacing of the holes on a square grid.", "mm", "s"),
            Output("face_velocity", "Velocity over the whole face of the plate.", "m/s", "v_f"),
            Output("jet_velocity", "Velocity on the axis of a hole at the distance that was given.", "m/s", "v_x"),
        ),
        formulas=(
            "A_0 = L/(3600·v_0), n = A_0/(π·d²/4)",
            "f = A_0/A_p, s = √(A_p/n)",
            "Δp = ρ·v_0²/(2·μ²)",
            "v_x = 7.41·v_0·√(a)/x for a round jet, not above v_0",
        ),
        assumptions=(
            (
                "The air is spread over the plate evenly, so every hole takes the same flow. That holds where the "
                "plenum above the plate is deep enough that it loses little pressure across the plate."
            ),
            (
                "The holes are far enough apart that each one makes its own jet, which is what the velocity below the "
                "plate is worked out from."
            ),
            "The air is at the same density on both sides of the plate.",
        ),
        limitations=(
            (
                "The velocity below the plate is for one jet on its own, with the constant 7.41 of a round jet as in "
                "mechanical/N-6001. The constant of a real hole can be lower. Where the holes are close together the jets "
                "join a short way down into one stream, which falls off far more slowly. Take that value as the most "
                "the room feels, not as what it really feels."
            ),
            (
                "A free area below about 1 % of the plate takes a large pressure and makes noise; above about 5 % the "
                "plenum no longer spreads the air evenly."
            ),
            (
                "The discharge coefficient depends on how thick the plate is against the size of the hole and on "
                "whether the edge is sharp. Use the value of the maker where there is one."
            ),
            (
                "The throw and the drop of the whole plate, and the air that is drawn back up into it, are not in "
                "this. Use mechanical/N-6001 to mechanical/N-6006 for a jet from an outlet."
            ),
        ),
        sources=(
            NPTEL_JETS,
            own(
                "Perforated plate supply",
                "The flow divided by the velocity in a hole gives the free area; the pressure follows from the velocity in a hole and the discharge coefficient.",
            ),
        ),
        related=(
            "mechanical/N-6001",
            "mechanical/N-6003",
            "mechanical/N-6106",
            "mechanical/N-6204",
        ),
        formula=_formula,
    )
)
