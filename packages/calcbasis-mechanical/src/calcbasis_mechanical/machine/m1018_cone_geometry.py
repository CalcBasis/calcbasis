"""mechanical/M-1018 — cone: taper, angles and axial shift."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._strength import optional

CALC_ID = "mechanical/M-1018"
CONE = Source(
    title="Geometry of a cone",
    license_status="own_derivation",
    note="The taper C = (D − d)/L is the change of the diameter along the axis and equals 2·tan(α/2). A change of the diameter by x moves the "
    "contact by x/C along the axis. Two cones with different angles touch at one end and gape at the other by L times the difference of their tapers.",
)


def _formula(v, ctx):
    big, length = v["large_diameter"], v["length"]
    given = exactly_one(CALC_ID, v, "small_diameter", "taper_number", "cone_angle")
    if given == "small_diameter":
        taper = (big - v["small_diameter"]) / length
    elif given == "taper_number":
        taper = 1.0 / v["taper_number"]
    else:
        taper = 2.0 * math.tan(math.radians(v["cone_angle"]) / 2.0)
    small = big - taper * length
    if taper <= 0.0 or small < -1e-9 * big:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: these sizes do not make a cone.",
            hint="The small diameter has to be below the large one, and the cone must not end before its length does.",
        )
    small = max(small, 0.0)
    half = math.atan(taper / 2.0)
    out = {
        "taper": taper,
        "taper_denominator": 1.0 / taper,
        "full_angle": 2.0 * math.degrees(half),
        "setting_angle": math.degrees(half),
        "small_end": small,
        "slant_length": length / math.cos(half),
        "volume": math.pi * length / 12.0 * (big**2 + big * small + small**2) / 1e3,
    }
    if v["diameter_change"] is not None:
        out["axial_shift"] = v["diameter_change"] / taper
    if v["mating_angle"] is not None:
        gap = (2.0 * math.tan(math.radians(v["mating_angle"]) / 2.0) - taper) * length
        out["end_gap"] = 1e3 * abs(gap)
        out["angle_difference"] = v["mating_angle"] - out["full_angle"]
        if out["end_gap"] > 1e-6:
            ctx.warn(
                "one_end_only",
                "The cones touch only at the "
                + ("small" if gap > 0.0 else "large")
                + " end until they are pressed together.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cone and taper: angle, diameters and axial shift",
        version="1.0.0",
        summary="Taper 1:x, cone angle, setting angle and small end of a cone from any one of them, how far a cone moves along its axis for a "
        "change of diameter, and the gap from an angle error.",
        keywords=(
            "taper ratio to angle",
            "cone angle",
            "taper 1:10",
            "axial displacement of a taper",
            "taper turning angle",
            "cone gauge",
            "锥度",
            "锥角",
            "圆锥配合",
            "轴向位移",
            "莫氏锥度角度",
            "锥度求角度",
        ),
        inputs=(
            positive("large_diameter", "Diameter at the large end.", "mm", "D"),
            positive("length", "Length of the cone along the axis.", "mm", "L"),
            Param("small_diameter", "Diameter at the small end.", unit="mm", symbol="d", required=False, hard_min=0.0),
            optional("taper_number", "The x of a taper 1:x.", None, "x"),
            optional("cone_angle", "Full angle of the cone.", "deg", "α"),
            Param(
                "diameter_change",
                "Difference of the diameter, such as a tolerance or a wanted interference.",
                unit="mm",
                symbol="Δ D",
                required=False,
            ),
            Param(
                "mating_angle",
                "Full angle of the hub, if it differs from the angle of the shaft.",
                unit="deg",
                symbol="α_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=170.0,
            ),
        ),
        outputs=(
            Output("taper_denominator", "The x of the taper 1:x.", "1", "x"),
            Output("taper", "Taper, change of diameter over length.", "1", "C"),
            Output("full_angle", "Full cone angle.", "deg", "α"),
            Output("setting_angle", "Angle between cone and axis, for the lathe slide.", "deg", "α_h"),
            Output("small_end", "Diameter at the small end.", "mm", "d"),
            Output("axial_shift", "Way along the axis for the change of diameter.", "mm", "E_a"),
            Output("end_gap", "Gap at the free end from the angle error, on the diameter.", "um", "g"),
            Output("angle_difference", "Angle of the hub less that of the shaft.", "deg", "Δ α"),
            Output("slant_length", "Length along the cone.", "mm", "L_s"),
            Output("volume", "Volume of the cone.", "cm**3", "V"),
        ),
        formulas=(
            "C = (D − d)/L = 1/x = 2·tan(α/2), α_h = α/2",
            "d = D − C·L, L_s = L/cos(α/2), V = π·L·(D² + D·d + d²)/12",
            "E_a = ΔD/C",
            "g = L·|2·tan(α_2/2) − 2·tan(α/2)|, Δα = α_2 − α",
        ),
        assumptions=("Both cones are straight, round and on one axis.",),
        limitations=(
            "Tolerance grades of cones are in ISO 1947 and ISO 5166, which were not read; enter their limits as diameter_change.",
            "The force and the torque of a taper joint are in mechanical/M-2413.",
        ),
        sources=(CONE,),
        related=("mechanical/M-2413", "mechanical/M-1011"),
        formula=_formula,
    )
)
