"""mechanical/Z-9002 — volume and mass of a long or curved stockpile."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import REPOSE, bisect, one_of, scope_error

CALC_ID = "mechanical/Z-9002"


def _formula(v, ctx):
    slope, radius = math.tan(math.radians(v["repose_angle"])), v["ridge_radius"]
    one_of(CALC_ID, v, ("ridge_length", "ridge_radius"))
    if (radius is None) != (v["swing_angle"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: a curved ridge needs ridge_radius and swing_angle.", hint="Give both."
        )
    ring = radius is not None and v["swing_angle"] == 360.0
    ridge = v["ridge_length"] if radius is None else radius * math.radians(v["swing_angle"])

    def volume(height: float) -> float:
        half = height / slope
        return half * height * ridge + (0.0 if ring else math.pi * half**2 * height / 3.0)

    if one_of(CALC_ID, v, ("height", "mass")) == "height":
        height = v["height"]
    else:
        wanted = 1000.0 * v["mass"] / v["bulk_density"]
        # each part alone gives a height that is too large
        tops = [math.sqrt(wanted * slope / ridge)] if ridge > 0.0 else []
        if not ring:
            tops.append((3.0 * wanted * slope**2 / math.pi) ** (1.0 / 3.0))
        height = bisect(lambda h: volume(h) - wanted, 0.0, min(tops) * (1.0 + 1e-12))
    half = height / slope
    if radius is not None:
        if half > radius:
            raise scope_error(CALC_ID, "the pile reaches over the centre of the swing.", "Reduce the height.")
        turn, cap = math.radians(v["swing_angle"]), 2.0 * math.asin(min(1.0, half / radius))
        if not ring and turn + cap > 2.0 * math.pi:
            raise scope_error(CALC_ID, "both ends of the pile run into each other.", "Reduce the swing angle.")
    total = volume(height)
    ends = 0.0 if ring else math.pi * half**2 * height / 3.0
    return {
        "pile_height": height,
        "base_width": 2.0 * half,
        "pile_volume": total,
        "pile_mass": v["bulk_density"] * total / 1000.0,
        "ridge": ridge,
        "mass_per_metre": v["bulk_density"] * half * height / 1000.0,
        "footprint": 2.0 * half * ridge + (0.0 if ring else math.pi * half**2),
        "end_share": ends / total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Volume and mass of a long or curved stockpile",
        version="1.0.0",
        summary="Volume, mass, width and footprint of a windrow with a straight or curved ridge and half cones at both ends, or its height for a wanted mass.",
        keywords=(
            "windrow stockpile",
            "radial stacker",
            "kidney shaped pile",
            "ridge pile",
            "stockyard",
            "长条料堆",
            "环形料堆",
            "料场",
            "堆料机",
            "弧形料堆",
        ),
        inputs=(
            Param(
                "repose_angle",
                "Angle of repose.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=80.0,
            ),
            Param(
                "ridge_length",
                "Length of a straight ridge between the tips of both ends. Give this, or radius and swing angle.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "ridge_radius",
                "Radius of a curved ridge.",
                unit="m",
                symbol="r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "swing_angle",
                "Angle over which the ridge swings; 360 for a full ring.",
                unit="deg",
                symbol="ψ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=360.0,
            ),
            Param(
                "height",
                "Height. Give the height or the mass.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("mass", "Mass wanted.", unit="t", symbol="M", required=False, hard_min=0.0, hard_min_exclusive=True),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
        ),
        outputs=(
            Output("pile_height", "Height.", "m", "H_p"),
            Output("base_width", "Width at the ground.", "m", "B"),
            Output("pile_volume", "Volume.", "m**3", "V"),
            Output("pile_mass", "Mass.", "t", "M_p"),
            Output("ridge", "Length of the ridge.", "m", "L_r"),
            Output("mass_per_metre", "Mass per metre of ridge.", "t/m", "m_L"),
            Output("footprint", "Ground covered.", "m**2", "A_g"),
            Output("end_share", "Share of both ends in the mass.", "1", "e"),
        ),
        formulas=(
            "B = 2·H/tan α, L_r = L or r·ψ",
            "V = B·H/2·L_r + π·B²·H/12",
            "A_g = B·L_r + π·B²/4, M = ρ·V",
            "full ring: V = B·H/2·2·π·r, A_g = 2·π·r·B",
        ),
        assumptions=(
            "Level ground and one angle of repose.",
            "A curved ridge is an arc of a circle; the pile does not reach its centre.",
        ),
        limitations=(
            "Waves of the ridge between the drops of a stacker reduce the volume.",
            "Take the bulk density in the pile, not that of loose material.",
        ),
        sources=(REPOSE,),
        related=(
            "mechanical/Z-9001",
            "mechanical/Z-9003",
        ),
        formula=_formula,
    )
)
