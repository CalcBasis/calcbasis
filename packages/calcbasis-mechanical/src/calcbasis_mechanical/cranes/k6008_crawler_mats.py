"""mechanical/K-6008 — mats below the tracks of a crawler crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6008"


def _formula(v, ctx):
    line = v["track_pressure"] * v["track_width"]  # kN per m of track
    width, length = v["track_width"], v["mat_length"]
    if length < width:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the mat is shorter than the track is wide.",
            hint="mat_length is measured across the track.",
        )
    depth = v["thickness"] / 1000.0
    own = v["density"] * GRAVITY / 1000.0 * depth
    bend, shear = v["allowable_bending"] * 1000.0, v["allowable_shear"]
    # largest overhang that the mat can hold: line/(b + 2c)·c²/2 = f·t²/6 per meter of track
    hold = bend * depth**2 / 6.0
    reach = (2.0 * hold + math.sqrt(4.0 * hold**2 + 2.0 * line * hold * width)) / line
    if shear is not None:
        force = shear * 1000.0 * depth / 1.5  # line/(b + 2c)·c = force
        if line > 2.0 * force:
            reach = min(reach, force * width / (line - 2.0 * force))
    useful = min(length, width + 2.0 * reach)
    over = (useful - width) / 2.0
    pressure = line / useful
    moment = pressure * over**2 / 2.0
    result = {
        "track_load": line,
        "useful_length": useful,
        "overhang": over,
        "ground_pressure": pressure + own,
        "moment": moment,
        "bending_stress": 6.0 * moment / depth**2 / 1000.0,
        "shear_stress": 1.5 * pressure * over / depth / 1000.0,
        "pressure_ratio": 100.0 * (pressure + own) / v["track_pressure"],
    }
    if useful < length * (1.0 - 1e-9):
        ctx.warn("mat_partly_used", "The mat is too weak to use its whole length. The outer ends carry nothing.")
    soil = v["soil_pressure"]
    if soil is not None:
        result["utilization"] = 100.0 * (pressure + own) / soil
        if pressure + own > soil * (1.0 + 1e-9):
            ctx.warn("ground_overloaded", "The pressure under the mat is above the allowable ground pressure.")
        if soil > own:
            result["needed_length"] = max(line / (soil - own), width)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crawler crane mats: length and bending",
        version="1.0.0",
        summary="Ground pressure, bending and shear of timber or steel mats laid across the tracks of a crawler crane, with the length that the mat can really use.",
        keywords=(
            "crawler crane mat",
            "timber mat crane",
            "crane mat ground pressure",
            "effective mat length",
            "履带起重机 路基箱",
            "路基箱 钢板 木垫 受弯",
            "履带吊 地基压力 垫板",
        ),
        inputs=(
            positive("track_pressure", "Largest pressure below the track.", "kPa", "p"),
            positive("track_width", "Width of the track.", "m", "b"),
            positive("mat_length", "Length of the mat across the track.", "m", "L_m"),
            positive(
                "thickness",
                "Thickness of a solid mat. For a hollow steel mat, the solid plate with the same section modulus.",
                "mm",
                "t",
            ),
            positive("allowable_bending", "Allowable bending stress of the mat.", "MPa", "f_b"),
            positive(
                "allowable_shear",
                "Allowable shear stress of the mat, important for timber.",
                "MPa",
                "f_v",
                required=False,
            ),
            optional_zero("density", "Density of the mat, to add its weight.", "kg/m**3", "ρ", "weight left out"),
            positive("soil_pressure", "Allowable ground pressure.", "kPa", "p_s", required=False),
        ),
        outputs=(
            Output("track_load", "Load per meter of track.", "kN/m", "q"),
            Output("useful_length", "Length of the mat that carries.", "m", "L_e"),
            Output("overhang", "Useful overhang on each side of the track.", "m", "c"),
            Output("ground_pressure", "Pressure on the ground.", "kPa", "p_g"),
            Output("moment", "Bending moment per meter of track.", "kN*m/m", "M"),
            Output("bending_stress", "Bending stress in the mat.", "MPa", "σ"),
            Output("shear_stress", "Largest shear stress at the edge of the track.", "MPa", "τ"),
            Output("pressure_ratio", "Pressure on the ground over the pressure below the track.", "percent", "k_p"),
            Output("utilization", "Pressure on the ground over the allowable pressure.", "percent", "U"),
            Output("needed_length", "Useful length needed for the ground.", "m", "L_req"),
        ),
        formulas=(
            "q = p·b",
            "c_b = [2·m_b + √(4·m_b² + 2·q·m_b·b)]/q, m_b = f_b·t²/6",
            "c_v = v·b/(q − 2·v), v = f_v·t/1.5",
            "L_e = min(L_m, b + 2·c_b, b + 2·c_v), c = (L_e − b)/2",
            "p_g = q/L_e + ρ·g·t",
            "M = q/L_e·c²/2, σ = 6·M/t², τ = 1.5·q/L_e·c/t",
            "L_req = q/(p_s − ρ·g·t)",
        ),
        assumptions=(
            "The ground presses evenly on the useful length, and the track presses evenly on the mat.",
            "The mats lie side by side along the whole track, square to it, on a level and even bed.",
            "Moment and shear are taken at the edge of the track.",
        ),
        limitations=(
            "Soft mats on stiff ground spread the load less than this, because they bend. Limit the deflection too.",
            "Settlement and layers of soil below are not covered.",
            "A crane that turns or travels over the end of a mat loads it in another way.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-6007", "mechanical/K-6004", "mechanical/K-6001"),
        formula=_formula,
    )
)
