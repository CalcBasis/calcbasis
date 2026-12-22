"""mechanical/M-4404 — oil film between gear teeth at the pitch point."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._contact import FULLY_FLOODED, LUBRICANT, MATERIAL, effective_modulus
from ._drive import positive
from ._gear import HELIX, INVOLUTE, MODULE, PRESSURE, gear
from ._strength import need, optional

CALC_ID = "mechanical/M-4404"


def _formula(v, ctx):
    data = {**v, "none": 0.0}
    first, second = gear(CALC_ID, data, "teeth_1", "none"), gear(CALC_ID, data, "teeth_2", "none")
    base = (first.d_b + second.d_b) / 2.0
    centre = v["centre_distance"] or (first.d + second.d) / 2.0
    if centre <= base:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: at a centre distance of {centre:g} mm the base circles leave no line of action.",
            hint=f"The centre distance has to be more than {base:.6g} mm.",
        )
    angle = math.acos(base / centre)
    near, far = first.d_b * math.tan(angle) / 2.0, second.d_b * math.tan(angle) / 2.0
    radius = near * far / (near + far) / math.cos(first.beta_b)
    entry = math.pi * v["speed"] / 30.0 * near / 1e3
    line = 2e3 * v["torque"] * v["load_factor"] / (first.d_b * v["face_width"])
    modulus = effective_modulus(v)
    speed = v["dynamic_viscosity"] * 1e-9 * entry * 1e3 / (modulus * radius)
    material = v["pressure_viscosity_coefficient"] * 1e-3 * modulus
    load = line / (modulus * radius)
    out = {
        "min_film_thickness": 2.65 * speed**0.70 * material**0.54 * load**-0.13 * radius * 1e3,
        "central_film_thickness": 3.06 * speed**0.69 * material**0.56 * load**-0.10 * radius * 1e3,
        "entrainment_speed": entry,
        "pitch_line_speed": entry / math.sin(angle),
        "relative_radius": radius,
        "line_load": line,
        "contact_pressure": math.sqrt(line * modulus / (2.0 * math.pi * radius)),
        "working_pressure_angle": math.degrees(angle),
    }
    if v["roughness_1"] is not None or v["roughness_2"] is not None:
        need(CALC_ID, v, "the film ratio", "roughness_1", "roughness_2")
        out["film_parameter"] = out["min_film_thickness"] / math.hypot(v["roughness_1"], v["roughness_2"])
        if out["film_parameter"] < 1.0:
            ctx.warn(
                "teeth_touch", "The film is thinner than the roughness. The flanks touch; the oil needs wear additives."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gear tooth oil film thickness",
        version="1.0.0",
        summary="Elastohydrodynamic oil film between spur or helical gear teeth at the pitch point and its ratio to the roughness.",
        keywords=(
            "gear EHL film thickness",
            "gear tooth lubrication film",
            "lambda ratio gear",
            "specific film thickness gear",
            "gear oil film",
            "scuffing micropitting film",
            "齿轮油膜厚度",
            "齿面膜厚比",
            "齿轮弹流润滑",
            "齿面润滑",
            "节点油膜",
        ),
        inputs=(
            MODULE,
            positive("teeth_1", "Number of teeth of the pinion.", None, "z_1"),
            positive("teeth_2", "Number of teeth of the gear.", None, "z_2"),
            HELIX,
            PRESSURE,
            optional("centre_distance", "Centre distance, if it differs because of profile shift.", "mm", "a_w"),
            positive("face_width", "Width of the teeth in mesh.", "mm", "b"),
            positive("torque", "Torque of the pinion.", "N*m", "T_1"),
            positive("speed", "Speed of the pinion.", "rpm", "n_1"),
            positive(
                "load_factor",
                "Factor for shocks and uneven load along the tooth.",
                None,
                "K",
                required=False,
                default=1.0,
                default_reason="evenly spread load",
            ),
            *LUBRICANT[1:],
            *MATERIAL,
            optional("roughness_1", "Root mean square roughness R_q of the pinion flank.", "um", "R_q1"),
            optional("roughness_2", "Root mean square roughness R_q of the gear flank.", "um", "R_q2"),
        ),
        outputs=(
            Output("min_film_thickness", "Smallest film thickness.", "um", "h_min"),
            Output("central_film_thickness", "Film thickness in the middle of the contact.", "um", "h_c"),
            Output("film_parameter", "Smallest film over the roughness of both flanks.", "1", "Λ"),
            Output("entrainment_speed", "Mean rolling speed at the pitch point.", "m/s", "u"),
            Output("pitch_line_speed", "Pitch line speed.", "m/s", "v_t"),
            Output("relative_radius", "Relative radius of curvature in the normal section.", "mm", "ρ_n"),
            Output("line_load", "Load per length of contact.", "N/mm", "w"),
            Output("contact_pressure", "Hertz pressure at the pitch point.", "MPa", "σ_H"),
            Output("working_pressure_angle", "Transverse working pressure angle.", "deg", "α_wt"),
        ),
        formulas=(
            "cos α_wt = (d_b1 + d_b2)/(2·a), ρ_i = d_bi·tan α_wt/2, ρ_n = ρ_1·ρ_2/((ρ_1 + ρ_2)·cos β_b)",
            "u = π·n_1·ρ_1/30, v_t = u/sin α_wt, w = 2·T_1·K/(d_b1·b)",
            "E' = 2/[(1 − ν_1²)/E_1 + (1 − ν_2²)/E_2], σ_H = √(w·E'/(2·π·ρ_n))",
            "U = η_0·u/(E'·ρ_n), G = α·E', W = w/(E'·ρ_n)",
            "h_min = 2.65·ρ_n·U^0.70·G^0.54·W^(−0.13), h_c = 3.06·ρ_n·U^0.69·G^0.56·W^(−0.10)",
            "Λ = h_min/√(R_q1² + R_q2²)",
        ),
        assumptions=(
            "The teeth are two rollers with the radii of curvature at the pitch point, where they roll without sliding.",
            "One pair of teeth carries the load. Enough oil, no heating in the inlet, smooth surfaces for the film itself.",
        ),
        limitations=(
            "Take the viscosity at the temperature of the teeth, which is higher than that of the oil in the sump.",
            "ISO/TS 6336-22 and AGMA 925 were not read; their film ratios are defined in another way and cannot be compared directly.",
            "Away from the pitch point the teeth slide and the film differs a little.",
        ),
        sources=(FULLY_FLOODED, INVOLUTE),
        related=("mechanical/M-1413", "mechanical/M-1415", "mechanical/M-4203", "mechanical/M-1419"),
        formula=_formula,
    )
)
