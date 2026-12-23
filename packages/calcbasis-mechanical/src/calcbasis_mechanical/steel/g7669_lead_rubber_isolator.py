"""mechanical/G-7669 — circular lead rubber isolator with steel shims: strength, stiffness, strains and stability, after FHWA-NHI-15-004, 9.5."""

from __future__ import annotations

from math import acos, pi, sin, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7669"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    bonded, lead = v["bonded_diameter"], v["lead_diameter"]
    if lead >= bonded:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the lead core is as wide as the bearing. No result is returned.",
            hint="Check lead_diameter and bonded_diameter.",
        )
    layers, layer, shear = v["layers"], v["layer_thickness"], v["shear_modulus"]
    rubber = layers * layer
    height = rubber + (layers - 1.0) * v["shim_thickness"] + 2.0 * v["plate_thickness"]
    area = pi * (bonded**2 - lead**2) / 4.0
    strength = 0.9 * v["lead_yield"] * pi * lead**2 / 4.0 / 1000.0
    soft = 1.1 * shear * area / rubber / 1000.0
    move = v["displacement"]
    force = strength + soft * move
    shape = (bonded**2 - lead**2) / (4.0 * bonded * layer)
    squeeze = 1.0 / (
        1.0 / (6.0 * shear * shape**2) + (4.0 / (3.0 * v["bulk_modulus"]) if v["bulk_modulus"] is not None else 0.0)
    )
    inertia, whole = pi * bonded**4 / 64.0, pi * bonded**2 / 4.0
    buckling = sqrt(pi**2 * squeeze * inertia * shear * whole / (3.0 * rubber**2)) / 1000.0
    service, quake = v["service_load"], v["seismic_load"] if v["seismic_load"] is not None else v["service_load"]
    pressed = service * 1000.0 / area / (shear * shape)
    sheared = move / rubber
    turned = 0.375 * bonded**2 * v["rotation"] / (layer * rubber)
    far = v["stability_factor"] * move
    overlap = 0.0
    if far < bonded:
        angle = 2.0 * acos(far / bonded)
        overlap = (angle - sin(angle)) / pi
    out = {
        "characteristic_strength": strength,
        "stiffness_after_yield": soft,
        "isolator_force": force,
        "effective_stiffness": force / move,
        "damping_ratio": 2.0 * strength / (pi * force),
        "strain_ratio": (pressed + sheared + 0.5 * turned) / 5.5,
        "shear_strain": sheared,
        "compression_strain": pressed,
        "rotation_strain": turned,
        "service_stability": buckling / service,
        "displaced_stability": buckling * overlap / quake,
        "rollover_displacement": max(0.0, (quake * bonded - strength * height) / (quake + soft * height)),
        "height": height,
        "rubber_thickness": rubber,
        "shape_factor": shape,
        "vertical_stiffness": squeeze * area / rubber / 1000.0,
        "buckling_load": buckling,
    }
    out["rollover_safety"] = out["rollover_displacement"] / move
    if out["strain_ratio"] > 1.0:
        ctx.warn("strain_limit", "The sum of the shear strains in the rubber is above 5.5.")
    if out["service_stability"] < 3.0:
        ctx.warn("service_stability", "The safety factor against buckling without displacement is below 3.")
    if out["displaced_stability"] < 1.0:
        ctx.warn("displaced_stability", "The displaced bearing is not stable under the seismic load.")
    if out["rollover_displacement"] < far:
        ctx.warn("rollover", "A bearing held only by dowels or keeper plates would roll over. Bolt it to both plates.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lead rubber seismic isolator: strength, stiffness, strain and stability",
        version="1.0.0",
        summary="Characteristic strength and stiffness of a circular lead rubber bearing with steel shims, the shear strains of the rubber and the safety against buckling and rollover.",
        keywords=(
            "lead rubber bearing isolator design",
            "characteristic strength lead core Qd Kd",
            "elastomeric isolator buckling displaced overlap area",
            "rubber shear strain limit isolator",
            "铅芯橡胶支座 隔震 设计",
            "铅芯隔震支座 屈服后刚度 特征强度",
            "橡胶隔震支座 稳定 剪应变",
        ),
        inputs=(
            Param("bonded_diameter", "Diameter of the bonded rubber.", unit="mm", symbol="d_b", **_POS),
            Param("lead_diameter", "Diameter of the lead core.", unit="mm", symbol="d_L", **_POS),
            Param("layers", "Number of rubber layers.", unit="1", symbol="n", whole=True, hard_max=200.0, **_POS),
            Param("layer_thickness", "Thickness of one rubber layer.", unit="mm", symbol="t_i", **_POS),
            Param(
                "shim_thickness",
                "Thickness of the steel shims between the layers.",
                unit="mm",
                symbol="t_s",
                default=3.0,
                default_reason="Common shim, near the 1/8 in of the example.",
                **_POS,
            ),
            Param(
                "plate_thickness",
                "Thickness of the cover plate at each end.",
                unit="mm",
                symbol="t_p",
                default=13.0,
                default_reason="Near the 1/2 in of the example.",
                **_POS,
            ),
            Param("shear_modulus", "Shear modulus of the rubber.", unit="MPa", symbol="G", **_POS),
            Param(
                "bulk_modulus",
                "Bulk modulus of the rubber. Without it the rubber is taken as incompressible.",
                unit="MPa",
                symbol="κ",
                required=False,
                **_POS,
            ),
            Param(
                "lead_yield",
                "Shear yield stress of the lead.",
                unit="MPa",
                symbol="f_yL",
                default=9.0,
                default_reason="Value of the manual, 1.3 ksi.",
                **_POS,
            ),
            Param("service_load", "Dead plus live load on the bearing.", unit="kN", symbol="P", **_POS),
            Param(
                "seismic_load",
                "Vertical load for the seismic check: 1.2 times the dead load plus overturning. The service load is used without it.",
                unit="kN",
                symbol="P_E",
                required=False,
                **_POS,
            ),
            Param("displacement", "Seismic design displacement across the bearing.", unit="mm", symbol="D", **_POS),
            Param(
                "rotation",
                "Design rotation.",
                unit="rad",
                symbol="θ",
                default=0.0,
                default_reason="Level bearing.",
                hard_min=0.0,
                hard_max=0.1,
            ),
            Param(
                "stability_factor",
                "Multiple of the design displacement for the stability check: 1.5 for a 1000 year event with S_D1 above 0.3, 2 below it, 1.1 for the maximum considered event.",
                unit="1",
                symbol="k_D",
                default=1.5,
                default_reason="Regions with strong earthquakes.",
                hard_max=3.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("characteristic_strength", "Characteristic strength.", "kN", "Q_d"),
            Output("stiffness_after_yield", "Stiffness after yield.", "kN/mm", "K_d"),
            Output("isolator_force", "Force at the design displacement.", "kN", "F"),
            Output("effective_stiffness", "Effective stiffness.", "kN/mm", "K_eff"),
            Output("damping_ratio", "Equivalent damping ratio.", "1", "h"),
            Output("strain_ratio", "Sum of the shear strains over the limit of 5.5.", "1", "η"),
            Output("shear_strain", "Shear strain from the displacement.", "1", "γ_s"),
            Output(
                "service_stability", "Safety factor against buckling without displacement. At least 3.", "1", "SF_1"
            ),
            Output(
                "displaced_stability",
                "Safety factor against buckling at the enlarged displacement. At least 1.",
                "1",
                "SF_2",
            ),
            Output(
                "rollover_safety",
                "Rollover displacement over design displacement, for a bearing that is not bolted.",
                "1",
                "SF_3",
            ),
            Output("rollover_displacement", "Rollover displacement.", "mm", "D_cr"),
            Output("height", "Height with the plates.", "mm", "H"),
            Output("vertical_stiffness", "Vertical stiffness.", "kN/mm", "K_c"),
            Output("rubber_thickness", "Total rubber thickness.", "mm", "T_r", intermediate=True),
            Output("shape_factor", "Shape factor of a layer.", "1", "S", intermediate=True),
            Output("compression_strain", "Shear strain from the vertical load.", "1", "γ_c", intermediate=True),
            Output("rotation_strain", "Shear strain from the rotation.", "1", "γ_r", intermediate=True),
            Output("buckling_load", "Buckling load without displacement.", "kN", "P_cr", intermediate=True),
        ),
        formulas=(
            "Q_d = 0.9·f_yL·π·d_L²/4",
            "K_d = 1.1·G·A_b/T_r; A_b = π·(d_b² − d_L²)/4; T_r = n·t_i",
            "F = Q_d + K_d·D; K_eff = F/D; h = 2·Q_d/(π·F)",
            "S = (d_b² − d_L²)/(4·d_b·t_i)",
            "γ_c = P/(A_b·G·S); γ_s = D/T_r; γ_r = 0.375·d_b²·θ/(t_i·T_r)",
            "η = (γ_c + γ_s + 0.5·γ_r)/5.5",
            "E_c = 1/(1/(6·G·S²) + 4/(3·κ)); K_c = E_c·A_b/T_r",
            "P_cr = √(π²·E_c·I·G·A/(3·T_r²)); SF_1 = P_cr/P",
            "SF_2 = P_cr·(δ − sin δ)/(π·P_E); δ = 2·acos(k_D·D/d_b)",
            "D_cr = (P_E·d_b − Q_d·H)/(P_E + K_d·H)",
        ),
        assumptions=(
            "Round bearing of low damping natural rubber with one lead core.",
            "The yield displacement is neglected in the damping ratio. The factor 1.1 counts the lead after yield.",
            "Buckling uses the full bonded circle for area and inertia, as in the printed short form.",
        ),
        limitations=(
            "Service strains with cyclic live load follow the bearing article of the bridge code and are a separate check.",
            "The buckling load of a displaced bearing rests on an intuitive reduction with the overlap area.",
            "Isolators must be proven by prototype and production tests, and the design repeated with the lowest and highest probable properties.",
            "The manual follows the 2010 AASHTO guide specification for seismic isolation. Check the edition that your project uses.",
        ),
        sources=(fhwa("bridge_seismic", "9.5.1 and 9.4.6", "Equations 9-25 to 9-46, Figure 9-14 and Example 9-3."),),
        related=(
            "mechanical/G-7668",
            "mechanical/G-7670",
            "mechanical/G-7628",
        ),
        formula=_formula,
    )
)
