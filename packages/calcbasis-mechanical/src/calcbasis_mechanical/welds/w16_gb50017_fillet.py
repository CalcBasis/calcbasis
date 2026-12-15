"""mechanical/W-16 — fillet weld check to GB 50017."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from .._gb import GB_50017


def _formula(v, ctx):
    leg, length = v["leg_size"], v["effective_length"]
    transverse, longitudinal = v["transverse_force"], v["longitudinal_force"]
    if transverse is None and longitudinal is None:
        raise CalcError(
            "missing_input",
            "Give transverse_force, longitudinal_force or both.",
            hint="transverse_force acts across the weld length, longitudinal_force along it.",
            details={"missing": ["transverse_force or longitudinal_force"]},
        )
    beta = 1.22 if v["loading"] == "static" else 1.0
    throat = 0.7 * leg
    area = throat * length
    sigma = (transverse or 0.0) / area
    tau = (longitudinal or 0.0) / area
    equivalent = math.hypot(sigma / beta, tau)
    strength = v["weld_strength"]
    out = {
        "equivalent_stress": equivalent,
        "utilization": equivalent / strength,
        "normal_stress": sigma,
        "shear_stress": tau,
        "throat_thickness": throat,
        "strength_factor": beta,
        "capacity_transverse": beta * strength * area,
        "capacity_longitudinal": strength * area,
    }
    if length < max(8.0 * leg, 40.0):
        ctx.warn(
            "short_weld",
            f"The effective length of {length:g} mm is below the minimum for a load-carrying fillet weld "
            f"(8 leg sizes and 40 mm, here {max(8.0 * leg, 40.0):g} mm), if this is a single weld.",
        )
    if length > 60.0 * leg:
        ctx.warn(
            "long_weld",
            f"The effective length of {length:g} mm is more than 60 leg sizes ({60.0 * leg:g} mm). For a side "
            "fillet weld of a lap joint the standard then reduces the strength by 1.5 − l_w / (120 · h_f), not "
            "below 0.5. That reduction is not applied here; it does not apply where the force enters along the "
            "whole length, as in a beam flange-to-web weld.",
        )
    if out["utilization"] > 1.0:
        ctx.warn("strength_exceeded", f"The weld does not satisfy the check: utilization {out['utilization']:.2f}.")
    return out


register(
    Calculation(
        id="mechanical/W-16",
        name="Fillet weld check (GB 50017)",
        version="1.0.1",
        summary=(
            "Checks a right-angle fillet weld to the Chinese steel design standard GB 50017: stress across the "
            "weld length (σ_f), stress along it (τ_f) and their combination, on the effective throat 0.7 · h_f, "
            "against the design strength of the fillet weld f_f^w. Welds loaded across their length under "
            "static load get the 1.22 increase. The design strength comes from the table of the standard and "
            "is an input (for example 160 MPa for E43 electrodes on Q235 steel)."
        ),
        keywords=(
            "GB 50017",
            "钢结构设计标准",
            "角焊缝",
            "直角角焊缝",
            "正面角焊缝",
            "侧面角焊缝",
            "焊脚尺寸",
            "计算长度",
            "fillet weld",
            "Chinese steel code",
        ),  # fmt: skip
        inputs=(
            Param(
                "leg_size",
                "Leg size h_f of the fillet weld.",
                unit="mm",
                symbol="h_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "effective_length",
                "Total calculated length Σl_w of the welds that share the force: for each "
                "weld the actual length minus 2 · h_f.",
                unit="mm",
                symbol="l_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "weld_strength",
                "Design strength of the fillet weld f_f^w, from the standard.",
                unit="MPa",
                symbol="f_fw",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=100.0,
                soft_max=300.0,
                range_reason="The standard gives values between 160 and about 240 MPa.",
            ),
            Param(
                "loading",
                "static: static load, or dynamic load that is carried indirectly (β_f = 1.22). dynamic: the weld "
                "carries dynamic load directly (β_f = 1.0). No default.",
                kind="choice",
                choices=("static", "dynamic"),
            ),
            Param(
                "transverse_force",
                "Design force across the weld length, through the centroid of the welds.",
                unit="N",
                symbol="N",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "longitudinal_force",
                "Design force along the weld length.",
                unit="N",
                symbol="V",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("utilization", "equivalent_stress / weld_strength.", "1"),
            Output("equivalent_stress", "√((σ_f / β_f)² + τ_f²).", "MPa"),
            Output("normal_stress", "σ_f, from the force across the weld.", "MPa", "σ_f"),
            Output("shear_stress", "τ_f, from the force along the weld.", "MPa", "τ_f"),
            Output("capacity_transverse", "Force across the weld that it can carry alone.", "N"),
            Output("capacity_longitudinal", "Force along the weld that it can carry alone.", "N"),
            Output("throat_thickness", "Effective throat h_e = 0.7 · h_f.", "mm", "h_e", intermediate=True),
            Output("strength_factor", "β_f.", "1", "β_f", intermediate=True),
        ),
        formulas=(
            "h_e = 0.7 · h_f",
            "σ_f = N / (h_e · Σl_w) ≤ β_f · f_fw;   τ_f = V / (h_e · Σl_w) ≤ f_fw",
            "√((σ_f / β_f)² + τ_f²) ≤ f_fw",
            "β_f = 1.22 (static or indirect dynamic load),   β_f = 1.0 (direct dynamic load)",
        ),
        assumptions=(
            "Right-angle fillet weld with no gap between the parts; the forces act through the centroid of the "
            "welds, so the stress is uniform.",
        ),
        limitations=(
            "Skewed fillet welds and welds with a root gap above 1.5 mm have a smaller throat; not covered.",
            "The reduction for lap welds longer than 60 leg sizes is not applied.",
            "For weld groups with eccentric load get the forces per unit length from mechanical/W-03 first.",
        ),
        sources=(GB_50017,),
        related=("mechanical/W-01", "mechanical/W-03", "mechanical/W-24", "mechanical/B-55"),
        formula=_formula,
    )
)
