"""mechanical/M-2005 — torsional stress and twist of a solid or hollow round shaft."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._shaft import BORE_CHECK, INNER_DIAMETER, OUTER_DIAMETER, nasa_rp1123, section

CALC_ID = "mechanical/M-2005"


def _formula(v, ctx):
    torque, d = v["torque"] * 1e3, v["outer_diameter"]
    length, modulus = v["length"], v["shear_modulus"]
    ratio = v["inner_diameter"] / d
    polar, modulus_section = section(d, ratio)
    stress = torque / modulus_section
    rate = math.degrees(torque / (modulus * polar)) * 1e3  # deg/m
    out = {"shear_stress": stress, "twist_rate": rate, "polar_moment": polar, "polar_section_modulus": modulus_section}
    if length is not None:
        twist = rate * length / 1e3
        out["twist_angle"] = twist
        if twist > min(length / (20.0 * d), length / 3050.0):
            ctx.warn(
                "twist_above_common_limit",
                f"The twist is {twist:.3g}° over {length:g} mm, more than the often quoted limit of 1° in 20 "
                "diameters or 3.05 m, whichever is stricter. That is a rule of thumb for shafts that keep "
                "several machine parts in step.",
            )
    hollow = 1.0 - ratio**4
    needed = []
    if v["allowable_shear_stress"] is not None:
        out["stress_utilization"] = stress / v["allowable_shear_stress"]
        needed.append((16.0 * torque / (math.pi * hollow * v["allowable_shear_stress"])) ** (1.0 / 3.0))
    if v["allowable_twist_rate"] is not None:
        out["twist_utilization"] = rate / v["allowable_twist_rate"]
        limit = math.radians(v["allowable_twist_rate"]) / 1e3
        needed.append((32.0 * torque / (math.pi * hollow * modulus * limit)) ** 0.25)
    if needed:
        out["required_diameter"] = max(needed)
        if max(needed) > d * (1.0 + 1e-9):
            ctx.warn(
                "shaft_too_small",
                f"The shaft needs an outside diameter of {max(needed):.4g} mm at the same bore ratio to meet the "
                "given limits.",
            )
    if not all(math.isfinite(x) for x in out.values()):
        raise CalcError("invalid_value", f"{CALC_ID}: the wall is too thin to evaluate.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shaft in torsion: shear stress, angle of twist and required diameter",
        version="1.0.0",
        summary=(
            "Shear stress at the surface, twist per metre and total angle of twist of a solid or hollow round "
            "shaft under torque. With an allowable shear stress or an allowable twist it also gives the "
            "utilization and the outside diameter needed."
        ),
        keywords=(
            "shaft torsion",
            "torsional stress",
            "angle of twist",
            "torsional stiffness",
            "hollow shaft",
            "shaft diameter",
            "轴的扭转",
            "扭转强度",
            "扭转角",
            "扭转刚度",
            "空心轴",
            "轴径计算",
            "扭转切应力",
        ),
        inputs=(
            Param("torque", "Torque in the shaft.", unit="N*m", symbol="T", hard_min=0.0),
            OUTER_DIAMETER,
            INNER_DIAMETER,
            Param(
                "length",
                "Length over which the torque acts (optional; needed for the total twist).",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_modulus",
                "Shear modulus of the shaft material.",
                unit="MPa",
                symbol="G",
                default=79300.0,
                default_reason="steel, 79.3 GPa (NASA RP-1123, equation 32)",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=1e3,
                soft_max=2e5,
                range_reason="plastics are near 1 GPa, tungsten near 160 GPa",
            ),
            Param(
                "allowable_shear_stress",
                "Allowable shear stress, with the safety factor already in it (optional).",
                unit="MPa",
                symbol="τ_allow",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_twist_rate",
                "Allowable twist per length (optional), for example 0.25 deg/m.",
                unit="deg/m",
                symbol="θ'_allow",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("shear_stress", "Nominal shear stress at the surface.", "MPa", "τ"),
            Output("twist_rate", "Twist per length.", "deg/m", "θ'"),
            Output("twist_angle", "Angle of twist over the length, when it is given.", "deg", "θ"),
            Output("required_diameter", "Outside diameter for the given limits, same bore ratio.", "mm", "d_req"),
            Output("stress_utilization", "Shear stress over the allowable one.", "1", "u_τ"),
            Output("twist_utilization", "Twist per length over the allowable one.", "1", "u_θ"),
            Output("polar_moment", "Polar second moment of area.", "mm**4", "I_p", intermediate=True),
            Output("polar_section_modulus", "Polar section modulus.", "mm**3", "Z_p", intermediate=True),
        ),
        formulas=(
            "I_p = π·(d⁴ − d_i⁴)/32",
            "Z_p = 2·I_p/d",
            "τ = T/Z_p",
            "θ' = T/(G·I_p), θ = θ'·L",
            "k = d_i/d",
            "d_req ≥ [16·T/(π·(1 − k⁴)·τ_allow)]^(1/3)",
            "d_req ≥ [32·T/(π·(1 − k⁴)·G·θ'_allow)]^(1/4)",
        ),
        assumptions=("Round section, linear elastic, torque constant along the length.",),
        limitations=(
            "Nominal stress: no stress concentration at shoulders, keyways or cross holes.",
            "Bending and fatigue are not included; see mechanical/M-2006 for bending with torsion.",
            "A thin-walled tube can buckle in torsion; this is not checked.",
        ),
        checks=(BORE_CHECK,),
        sources=(
            nasa_rp1123(
                "Eqs. (2), (3) and (32)",
                "τ = 16·T/(π·d³·(1 − k⁴)); θ = 584·T·L/(d⁴·G) in degrees for a solid shaft, where 584 is "
                "32·180/π² rounded; G = 79.3 GPa for steel; the 1° in 20 diameters or 3.05 m rule.",
            ),
        ),
        related=("mechanical/M-2001", "mechanical/M-2006", "mechanical/M-2205", "mechanical/G-3509"),
        formula=_formula,
    )
)
