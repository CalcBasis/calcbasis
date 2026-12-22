"""mechanical/M-2307 — splined joint: tooth pressure, tooth shear and torsion of the core."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-2307"
STATICS = Source(
    title="Equilibrium of a splined joint",
    license_status="own_derivation",
    note="The torque acts as tangential forces at the middle of the tooth contact, shared by the teeth that carry. On a sloping "
    "flank the normal force grows by 1/cos α and so does the flank area, so the pressure is the same as on a straight tooth of "
    "the same contact height. The core is the full circle at the foot of the shaft teeth.",
)


def _formula(v, ctx):
    outer, inner, length = v["outer_contact_diameter"], v["inner_contact_diameter"], v["contact_length"]
    if inner >= outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the contact has no height.",
            hint="outer_contact_diameter is the tip of the shaft teeth, inner_contact_diameter the tip of the hub teeth, without chamfers.",
        )
    teeth = whole(CALC_ID, v["tooth_count"], "the number of teeth", 2)
    share = v["load_share"] / 100.0
    height, mean = (outer - inner) / 2.0, (outer + inner) / 2.0
    force = 2e3 * v["torque"] / mean
    pressure = force / (share * teeth * height * length)
    out = {"pressure": pressure, "tangential_force": force / 1e3, "contact_height": height, "mean_diameter": mean}
    uses = {}
    if v["allowable_pressure"] is not None:
        uses["pressure_utilization"] = pressure / v["allowable_pressure"]
        out["required_length"] = length * uses["pressure_utilization"]
    if v["tooth_thickness"] is not None:
        if v["tooth_thickness"] * teeth >= math.pi * outer:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the teeth leave no room for the hub.",
                hint="tooth_thickness is the width of one shaft tooth along the circle.",
            )
        out["tooth_shear_stress"] = force / (share * teeth * v["tooth_thickness"] * length)
        if v["allowable_shear_stress"] is not None:
            uses["tooth_shear_utilization"] = out["tooth_shear_stress"] / v["allowable_shear_stress"]
    core = v["root_diameter"]
    if core is not None:
        if not v["bore_diameter"] < core <= inner:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the foot circle of the shaft teeth does not fit.",
                hint="root_diameter lies between bore_diameter and inner_contact_diameter.",
            )
        modulus = math.pi * core**3 / 16.0 * (1.0 - (v["bore_diameter"] / core) ** 4)
        out["core_shear_stress"] = 1e3 * v["torque"] / modulus
        if v["allowable_shear_stress"] is not None:
            uses["core_utilization"] = out["core_shear_stress"] / v["allowable_shear_stress"]
    out |= uses
    if uses:
        out["allowable_torque"] = v["torque"] / max(uses.values())
        if max(uses.values()) > 1.0 + 1e-9:
            ctx.warn("overloaded", "The joint is overloaded; at least one utilization is above 1.")
    if length > 1.5 * mean:
        ctx.warn("long_spline", "The spline is longer than 1.5 diameters; the far end carries little of the torque.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Splined joint: tooth pressure and shear",
        version="1.0.0",
        summary="Pressure on the flanks of a straight-sided or involute spline, shear in the teeth and in the core of the shaft, with "
        "the length and the torque for given limits.",
        keywords=(
            "spline pressure",
            "splined shaft torque",
            "involute spline strength",
            "straight-sided spline",
            "sliding spline",
            "花键挤压强度",
            "矩形花键强度",
            "渐开线花键强度",
            "滑移花键比压",
            "花键轴扭转",
        ),
        inputs=(
            positive("torque", "Torque.", "N*m", "T"),
            positive("tooth_count", "Number of teeth.", None, "z"),
            positive(
                "outer_contact_diameter", "Outer end of the contact: tip of the shaft teeth less chamfer.", "mm", "d_a"
            ),
            positive("inner_contact_diameter", "Inner end of the contact: tip of the hub teeth.", "mm", "d_i"),
            positive("contact_length", "Length over which the teeth touch.", "mm", "l"),
            Param(
                "load_share",
                "Share of the teeth that carry. Tooth spacing errors keep some teeth off; ask for a value that fits the accuracy.",
                unit="percent",
                symbol="ψ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            optional("tooth_thickness", "Thickness of a shaft tooth where it could shear off.", "mm", "s"),
            optional("root_diameter", "Diameter at the foot of the shaft teeth.", "mm", "d_f"),
            Param(
                "bore_diameter",
                "Bore of a hollow shaft.",
                unit="mm",
                symbol="d_0",
                default=0.0,
                default_reason="solid shaft",
                hard_min=0.0,
            ),
            optional(
                "allowable_pressure",
                "Allowable pressure. It is much lower if the joint slides under load.",
                "MPa",
                "p_zul",
            ),
            optional("allowable_shear_stress", "Allowable shear stress of the shaft.", "MPa", "τ_zul"),
        ),
        outputs=(
            Output("pressure", "Mean pressure on the flanks that carry.", "MPa", "p"),
            Output("pressure_utilization", "Pressure over allowable value.", "1", "u_p"),
            Output("required_length", "Length for the allowable pressure.", "mm", "l_req"),
            Output("tooth_shear_stress", "Mean shear stress in the teeth.", "MPa", "τ_z"),
            Output("tooth_shear_utilization", "Tooth shear stress over allowable value.", "1", "u_z"),
            Output("core_shear_stress", "Torsional stress at the foot circle, without notch effect.", "MPa", "τ_t"),
            Output("core_utilization", "Torsional stress over allowable value.", "1", "u_t"),
            Output("allowable_torque", "Torque for the given limits.", "N*m", "T_zul"),
            Output("tangential_force", "Force at the mean diameter.", "kN", "F"),
            Output("contact_height", "Height of the contact.", "mm", "h"),
            Output("mean_diameter", "Mean diameter of the contact.", "mm", "d_m"),
        ),
        formulas=(
            "h = (d_a − d_i)/2, d_m = (d_a + d_i)/2, F = 2·T/d_m",
            "p = F/(ψ·z·h·l)",
            "τ_z = F/(ψ·z·s·l)",
            "τ_t = 16·T/(π·d_f³·(1 − (d_0/d_f)⁴))",
            "u_p = p/p_zul, u_z = τ_z/τ_zul, u_t = τ_t/τ_zul",
            "l_req = l·u_p, T_zul = T/max(u_p, u_z, u_t)",
        ),
        assumptions=(
            "The pressure is even over the length and the height of the teeth that carry.",
            "Only torque acts; side loads and tilting add pressure at the ends.",
        ),
        limitations=(
            "The notch effect at the foot of the teeth is not in the torsional stress; it matters for fatigue.",
            "The bursting stress of a thin hub is not checked.",
            "Standards such as DIN 5466 and GB/T 17855 have finer methods; they were not read.",
        ),
        sources=(STATICS,),
        related=("mechanical/M-2205", "mechanical/M-2005", "mechanical/M-7109"),
        formula=_formula,
    )
)
