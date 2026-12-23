"""mechanical/G-7661 — plastic rotation per vee heat and number of heats, after FHWA-IF-99-004, chapters 5, 6 and 8."""

from __future__ import annotations

from math import ceil, degrees, radians, sin

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7661"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_STRAIN = 0.0147  # twice the plastic strain of 0.00735 at 650 °C


def _formula(v, ctx):
    ratio, section = v["jacking_ratio"], v["section"]
    shape, modulus = 1.0, 1.5
    if section != "plate":
        needed = ("modulus_ratio", "depth", "stiffener_width", "stiffener_distance")
        missing = [name for name in needed if v[name] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rolled shape needs {', '.join(missing)}. No result is returned.",
                hint="Enter the dimensions of the shape, or choose section 'plate'.",
            )
        if v["stiffener_distance"] > v["depth"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the stiffening element lies outside the heated element. No result is returned.",
                hint="stiffener_distance is measured from the tip of the vee and is at most the depth.",
            )
        shape = 1.0 + 0.5 * v["stiffener_width"] * v["stiffener_distance"] / v["depth"] ** 2
        modulus = v["modulus_ratio"] * (shape if section == "angle" else 1.0)
    load = 0.6 + 2.0 * ratio
    stress = (1.0 - 2.0 * (1.0 - 2.0 / 3.0 * modulus) * ratio) * (1.0 - v["axial_ratio"])
    heat = min(1.0, 0.5 + 0.00225 * (v["temperature"] - 427.0))
    basic = _STRAIN * sin(radians(v["vee_angle"]) / 3.0)
    rotation = load * shape * stress * heat * basic
    out = {
        "rotation": degrees(rotation),
        "rotation_mrad": 1000.0 * rotation,
        "basic_rotation": 1000.0 * basic,
        "load_factor": load,
        "shape_factor": shape,
        "stress_factor": stress,
        "temperature_factor": heat,
    }
    if v["damage_angle"] is not None:
        heats = radians(v["damage_angle"]) / rotation
        out["heats_exact"] = heats
        out["heats"] = float(ceil(heats - 1e-9))
    if ratio < 0.25:
        ctx.warn("low_jacking", "With little or no jacking force a single heat can move the member the wrong way.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Plastic rotation per vee heat and number of heats (heat straightening)",
        version="1.0.0",
        summary="Expected straightening angle of one vee heat in a plate, beam, channel or angle from the vee angle, the jacking ratio and the temperature, and the number of heats for a given damage.",
        keywords=(
            "heat straightening plastic rotation per heat",
            "number of vee heats to straighten beam",
            "vee angle jacking ratio temperature",
            "flame straightening steel estimate",
            "热矫正 V形加热 每次转角",
            "火焰矫正 加热次数",
            "钢梁 弯曲 修复 加热",
        ),
        inputs=(
            Param("vee_angle", "Angle of the vee heat.", unit="deg", symbol="θ", hard_max=60.0, **_POS),
            Param(
                "jacking_ratio",
                "Moment from the jacks over the plastic moment of the member.",
                unit="1",
                symbol="k",
                default=0.5,
                default_reason="Largest ratio of the manual.",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "temperature",
                "Heating temperature.",
                unit="degC",
                symbol="C",
                default=650.0,
                default_reason="Limit for carbon and low alloy steel.",
                hard_min=390.0,
                hard_max=650.0,
            ),
            Param(
                "section",
                "'plate' for a flat plate, 'beam_or_channel' for these shapes, 'angle' for an angle bent about the axis of one leg without sideways restraint.",
                kind="choice",
                choices=("plate", "beam_or_channel", "angle"),
                default="plate",
                default_reason="Basic case.",
            ),
            Param(
                "modulus_ratio",
                "Plastic over elastic section modulus about the bending axis.",
                unit="1",
                symbol="z",
                required=False,
                **_POS,
            ),
            Param(
                "depth",
                "Depth of the element with the vee heat: flange width for sideways bending of a beam, web depth for bending about the strong axis, leg length of an angle.",
                unit="mm",
                symbol="d",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_width",
                "Width of the element that stands across the heated one: the beam depth for sideways bending, the flange width for strong axis bending, the other leg of an angle.",
                unit="mm",
                symbol="b_s",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "stiffener_distance",
                "Distance from the tip of the vee to that element: half the flange width for sideways bending of a beam, the depth for strong axis bending, zero for an angle with the tip at the heel.",
                unit="mm",
                symbol="d_s",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "axial_ratio",
                "Axial compressive stress over the allowable compressive stress of a loaded column.",
                unit="1",
                symbol="f_r",
                default=0.0,
                default_reason="No axial load.",
                hard_min=0.0,
                hard_max=0.9,
            ),
            Param(
                "damage_angle",
                "Damage angle to remove at this place.",
                unit="deg",
                symbol="φ_d",
                required=False,
                hard_max=90.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("rotation", "Expected rotation of one heat.", "deg", "φ_p"),
            Output("rotation_mrad", "Expected rotation of one heat in milliradians.", "1", "φ_m"),
            Output("heats", "Number of heats, rounded up.", "1", "n"),
            Output("heats_exact", "Number of heats before rounding.", "1", "n_c", intermediate=True),
            Output("basic_rotation", "Basic rotation of a plate in milliradians.", "1", "φ_b", intermediate=True),
            Output("load_factor", "Factor for the jacking force.", "1", "F_l", intermediate=True),
            Output("shape_factor", "Factor for the shape.", "1", "F_s", intermediate=True),
            Output(
                "stress_factor", "Factor for the stress distribution and the axial load.", "1", "F_a", intermediate=True
            ),
            Output("temperature_factor", "Factor for the temperature.", "1", "F_t", intermediate=True),
        ),
        formulas=(
            "φ_p = F_l·F_s·F_a·F_t·φ_b; φ_b = 0.0147·sin(θ/3)",
            "F_l = 0.6 + 2·k",
            "F_s = 1 + b_s·d_s/(2·d²)",
            "F_a = (1 − 2·(1 − 2·Z_r/3)·k)·(1 − f_r)",
            "Z_r = 1.5 (plate), z (beam or channel), F_s·z (angle)",
            "F_t = 0.5 + 0.00225·(C − 427) ≤ 1, with C in °C",
            "n = φ_d/φ_p, rounded up",
        ),
        assumptions=(
            "The vee covers at least three quarters of the width and the full thickness is heated.",
            "Carbon steel with a yield strength of 230 to 345 MPa.",
            "Every heat gives the same rotation.",
        ),
        limitations=(
            "Single heats scatter widely: the manual shows variation coefficients of 0.16 to 0.39. The number of heats is an estimate.",
            "The reduction for axial load rests on four tests.",
            "Quenched and tempered steels must stay below 590 °C, and A709 grade 70W below 565 °C.",
            "During the first two heats the manual halves the jacking force, unless the residual moments are known.",
            "The manual advises against straightening the same place more than twice.",
            "The manual is from 1998. Check the current rules of the bridge owner and of AASHTO for heat straightening.",
        ),
        sources=(
            fhwa(
                "heat_straightening",
                "Chapters 5, 6 and 8",
                "Equations 5.15 to 5.21, 6.1 to 6.14 and the stress factor for axial load, with Examples 5.1 and 6.1.",
            ),
        ),
        related=(
            "mechanical/G-7660",
            "mechanical/G-7662",
            "mechanical/G-7664",
        ),
        formula=_formula,
    )
)
