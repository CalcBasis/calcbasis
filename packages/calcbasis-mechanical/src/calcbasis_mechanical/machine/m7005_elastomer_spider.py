"""mechanical/M-7005 — jaw coupling with an elastomer spider."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-7005"
LOBES = Source(
    title="Lobes of a spider pressed between jaws",
    license_status="own_derivation",
    note="The pressure is even over the face of a lobe between the diameters d_i and D, so z lobes carry T = z·p·b·(D² − d_i²)/8. The jaw is a short "
    "beam with the force at its middle; its root is a ring sector.",
)


def _factor(name: str, text: str, symbol: str) -> Param:
    return positive(name, text, None, symbol, default=1.0, default_reason="no extra load")


def _formula(v, ctx):
    big, small, width = v["outside_diameter"], v["inside_diameter"], v["lobe_width"]
    if small >= big:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the inside diameter of the lobes is not below the outside diameter.",
            hint="The lobes reach from inside_diameter to outside_diameter.",
        )
    lobes = whole(CALC_ID, v["loaded_lobes"], "the number of loaded lobes", 1)
    peak = v["torque"] * v["service_factor"] * v["temperature_factor"] * v["start_factor"]
    lever = (big**2 - small**2) / 8.0 * width * lobes
    pressure = peak * 1e3 / lever
    face = (big - small) / 2.0 * width
    out = {
        "design_torque": peak,
        "lobe_pressure": pressure,
        "lobe_force": pressure * face,
        "force_radius": (big + small) / 4.0,
    }
    if v["allowable_pressure"] is not None:
        out["torque_capacity"] = v["allowable_pressure"] * lever / 1e3
        out["safety"] = out["torque_capacity"] / peak
        if out["safety"] < 1.0:
            ctx.warn("pressure_too_high", "The lobes are pressed too hard. Take a harder spider or a larger coupling.")
    if v["lobe_thickness"] is not None and v["compression_modulus"] is not None:
        squeeze = pressure / v["compression_modulus"] * v["lobe_thickness"]
        out["squeeze"] = squeeze
        out["twist"] = math.degrees(squeeze / out["force_radius"])
        out["torsional_stiffness"] = peak / (squeeze / out["force_radius"])
        if squeeze > 0.2 * v["lobe_thickness"]:
            ctx.warn("large_squeeze", "The lobes are squeezed by more than a fifth. The rubber then gets much stiffer.")
    if v["jaw_angle"] is not None:
        turn = math.radians(v["jaw_angle"])
        if turn * lobes >= 2.0 * math.pi:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the jaws fill the whole circle.",
                hint="jaw_angle is the angle of one jaw; the lobes need room between the jaws.",
            )
        root = turn / 2.0 * (big**2 - small**2) / 4.0
        out["jaw_shear"] = out["lobe_force"] / root
        thick = turn * out["force_radius"]
        out["jaw_bending"] = 6.0 * out["lobe_force"] * width / 2.0 / ((big - small) / 2.0 * thick**2)
    if v["speed"] is not None:
        out["rim_speed"] = math.pi * big * v["speed"] / 6e4
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Jaw coupling with elastomer spider: lobe pressure and twist",
        version="1.0.0",
        summary="Pressure on the lobes of a spider coupling under a torque with its service factors, the torque it carries at an allowable pressure, the "
        "twist angle, and the stress at the root of the jaws.",
        keywords=(
            "spider coupling",
            "jaw coupling elastomer",
            "curved jaw coupling",
            "spider pressure",
            "elastomer insert coupling",
            "shore hardness spider",
            "梅花联轴器",
            "爪式弹性联轴器",
            "弹性体挤压",
            "弹性块联轴器",
            "梅花垫",
            "联轴器弹性体压力",
        ),
        inputs=(
            positive("torque", "Torque of the drive.", "N*m", "T"),
            _factor("service_factor", "Factor for shocks from motor and machine.", "K_A"),
            _factor("temperature_factor", "Factor for the temperature of the elastomer.", "K_t"),
            _factor("start_factor", "Factor for frequent starts.", "K_z"),
            positive("outside_diameter", "Outside diameter of the lobes in contact.", "mm", "D"),
            positive("inside_diameter", "Inside diameter of the lobes in contact.", "mm", "d_i"),
            positive("lobe_width", "Length of the lobes along the axis in contact.", "mm", "b"),
            positive(
                "loaded_lobes",
                "Lobes that carry in one direction: half of all lobes, equal to the jaws of a hub.",
                None,
                "z",
            ),
            optional("allowable_pressure", "Allowable pressure of the elastomer.", "MPa", "p_zul"),
            optional("lobe_thickness", "Thickness of a lobe around the circle, at the mean diameter.", "mm", "s"),
            optional("compression_modulus", "Modulus of the elastomer in compression, with its shape.", "MPa", "E_c"),
            optional("jaw_angle", "Angle that a jaw takes on the circle.", "deg", "θ"),
            optional("speed", "Speed.", "rpm", "n"),
        ),
        outputs=(
            Output("lobe_pressure", "Pressure on a lobe.", "MPa", "p"),
            Output("torque_capacity", "Torque at the allowable pressure.", "N*m", "T_zul"),
            Output("safety", "Allowable over existing pressure.", "1", "S"),
            Output("design_torque", "Torque with all factors.", "N*m", "T_d"),
            Output("lobe_force", "Force on a lobe.", "N", "F"),
            Output("force_radius", "Mean radius of the lobes.", "mm", "r_m"),
            Output("squeeze", "How far a lobe is squeezed.", "mm", "Δ s"),
            Output("twist", "Angle between both hubs.", "deg", "φ"),
            Output("torsional_stiffness", "Torsional stiffness.", "N*m/rad", "c"),
            Output("jaw_shear", "Mean shear stress at the root of a jaw.", "MPa", "τ"),
            Output("jaw_bending", "Bending stress at the root of a jaw.", "MPa", "σ_b"),
            Output("rim_speed", "Speed of the rim.", "m/s", "v"),
        ),
        formulas=(
            "T_d = T·K_A·K_t·K_z, p = 8·T_d/[z·b·(D² − d_i²)]",
            "T_zul = p_zul·z·b·(D² − d_i²)/8, S = T_zul/T_d",
            "F = p·b·(D − d_i)/2, r_m = (D + d_i)/4",
            "Δs = s·p/E_c, φ = Δs/r_m, c = T_d/φ",
            "τ = 8·F/[θ·(D² − d_i²)], σ_b = 6·F·b/[(D − d_i)·(θ·r_m)²]",
            "v = π·D·n",
        ),
        assumptions=(
            "All loaded lobes carry alike and lie flat on the jaws.",
            "The lobes press on the jaws over their full length, which is also the height of a jaw.",
        ),
        limitations=(
            "Offset and angle between the shafts press some lobes harder; use the tables of the maker.",
            "The factors and the allowable pressure come from the maker for the hardness of the spider.",
            "Curved jaws and barrel-shaped lobes touch on a smaller area.",
        ),
        sources=(LOBES,),
        related=("mechanical/M-7001", "mechanical/M-7004", "mechanical/M-7109", "mechanical/M-7009"),
        formula=_formula,
    )
)
