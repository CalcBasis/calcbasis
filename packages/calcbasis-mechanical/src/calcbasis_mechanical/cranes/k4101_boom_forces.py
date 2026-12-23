"""mechanical/K-4101 — forces and stresses in a section of a telescopic boom."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4101"


def _formula(v, ctx):
    tilt = math.radians(v["boom_angle"])
    out, load, rope = v["distance"], v["load"], v["rope_pull"]
    if v["outer_center"] > out:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the center of the outer part lies beyond the boom head.",
            hint="outer_center is measured from the section and is at most distance.",
        )
    weight = v["outer_mass"] * GRAVITY
    axial = (load + weight) * math.sin(tilt) + rope
    shear = (load + weight) * math.cos(tilt)
    moment = (load * out + weight * v["outer_center"]) * math.cos(tilt) - rope * v["rope_offset"]
    side = v["side_force"] + v["side_wind"] * out
    side_moment = v["side_force"] * out + v["side_wind"] * out**2 / 2.0
    torsion = v["side_force"] * v["head_offset"]
    result = {
        "axial_force": axial,
        "shear_force": shear,
        "moment": moment,
        "side_shear": side,
        "side_moment": side_moment,
        "torsion": torsion,
    }
    names = ("area", "modulus_top", "modulus_bottom", "modulus_side")
    if all(v[n] is None for n in names):
        return result
    if any(v[n] is None for n in names):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the stresses need the area and all three section moduli.",
            hint="Enter area, modulus_top, modulus_bottom and modulus_side, or none of them.",
        )
    even = -axial * 10.0 / v["area"]
    across = side_moment * 1000.0 / v["modulus_side"]
    up = [even + moment * 1000.0 / v["modulus_top"] + s * across for s in (1.0, -1.0)]
    low = [even - moment * 1000.0 / v["modulus_bottom"] + s * across for s in (1.0, -1.0)]
    result["top_stress"] = max(up, key=abs)
    result["bottom_stress"] = max(low, key=abs)
    worst = max(map(abs, up + low))
    result["largest_stress"] = worst
    if v["web_height"] is not None and v["web_thickness"] is not None:
        shear_stress = shear * 1000.0 / (2.0 * v["web_height"] * v["web_thickness"])
        if torsion > 0.0:
            if v["enclosed_area"] is None:
                raise CalcError(
                    "missing_input", f"{CALC_ID}: enclosed_area is missing.", hint="Torsion needs the enclosed area."
                )
            shear_stress += torsion * 1e6 / (2.0 * v["enclosed_area"] * 100.0 * v["web_thickness"])
        result["shear_stress"] = shear_stress
        worst = math.sqrt(worst**2 + 3.0 * shear_stress**2)
        result["combined_stress"] = worst
    if v["allowable_stress"] is not None:
        result["utilization"] = 100.0 * worst / v["allowable_stress"]
        if worst > v["allowable_stress"] * (1.0 + 1e-9):
            ctx.warn("stress_too_high", "The stress is above the allowable stress.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Telescopic boom: forces and stresses in a section",
        version="1.0.0",
        summary="Axial force, shear, moments and torsion at any section of a telescopic boom from load, own weight, hoist rope and side force, with the stresses in its plates.",
        keywords=(
            "telescopic boom stress",
            "telescopic boom bending moment",
            "boom section forces",
            "mobile crane boom strength",
            "伸缩臂 内力 弯矩",
            "吊臂 应力 强度",
            "起重臂 轴力 剪力 扭矩",
        ),
        inputs=(
            Param(
                "boom_angle",
                "Angle of the boom above the horizontal.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=90.0,
            ),
            positive("distance", "Distance from the section to the boom head, along the boom.", "m", "s"),
            positive("load", "Load at the boom head with hook block and dynamic factor.", "kN", "P"),
            optional_zero("outer_mass", "Mass of the boom beyond this section.", "t", "m_o", "no own weight"),
            optional_zero("outer_center", "Its center from the section, along the boom.", "m", "s_o", "at the section"),
            optional_zero(
                "rope_pull", "Pull of the hoist rope that runs back along the boom.", "kN", "S", "not counted"
            ),
            optional_zero(
                "rope_offset",
                "Distance of this rope above the center line of the boom.",
                "m",
                "e_r",
                "on the center line",
            ),
            optional_zero("side_force", "Side force at the boom head.", "kN", "F_y", "none"),
            optional_zero("side_wind", "Side wind on the boom beyond the section.", "kN/m", "w_y", "no wind"),
            optional_zero(
                "head_offset",
                "Distance of the side force from the center line, below or above.",
                "m",
                "e_h",
                "no torsion",
            ),
            positive("area", "Area of the section.", "cm**2", "A", required=False),
            positive("modulus_top", "Section modulus for the top.", "cm**3", "W_o", required=False),
            positive("modulus_bottom", "Section modulus for the bottom.", "cm**3", "W_u", required=False),
            positive("modulus_side", "Section modulus for sideways bending.", "cm**3", "W_z", required=False),
            positive("web_height", "Height of the side plates.", "mm", "h_s", required=False),
            positive("web_thickness", "Thickness of one side plate.", "mm", "t_s", required=False),
            positive("enclosed_area", "Area enclosed by the mid-lines of the plates.", "cm**2", "A_0", required=False),
            positive("allowable_stress", "Allowable stress.", "MPa", "σ_a", required=False),
        ),
        outputs=(
            Output("axial_force", "Axial force, compression.", "kN", "N"),
            Output("shear_force", "Shear force in the luffing plane.", "kN", "V"),
            Output("moment", "Moment in the luffing plane. Positive: tension at the top.", "kN*m", "M"),
            Output("side_shear", "Side shear force.", "kN", "V_y"),
            Output("side_moment", "Sideways moment.", "kN*m", "M_z"),
            Output("torsion", "Torsion moment.", "kN*m", "T"),
            Output(
                "top_stress",
                "Stress at the top edge, the side with the larger value. Tension is positive.",
                "MPa",
                "σ_o",
            ),
            Output("bottom_stress", "Stress at the bottom edge, the side with the larger value.", "MPa", "σ_u"),
            Output("largest_stress", "Largest of these stresses, without sign.", "MPa", "σ"),
            Output("shear_stress", "Mean shear stress in a side plate, with torsion.", "MPa", "τ"),
            Output("combined_stress", "Combined stress.", "MPa", "σ_v"),
            Output("utilization", "Stress over the allowable stress.", "percent", "U"),
        ),
        formulas=(
            "N = (P + m_o·g)·sin θ + S, V = (P + m_o·g)·cos θ",
            "M = (P·s + m_o·g·s_o)·cos θ − S·e_r",
            "V_y = F_y + w_y·s, M_z = F_y·s + w_y·s²/2, T = F_y·e_h",
            "σ_o = −N/A + M/W_o ± M_z/W_z, σ_u = −N/A − M/W_u ± M_z/W_z",
            "τ = V/(2·h_s·t_s) + T/(2·A_0·t_s)",
            "σ_v = √(σ² + 3·τ²)",
        ),
        assumptions=(
            "The section lies beyond the point where the luffing cylinder holds the boom, so only the outer part loads it.",
            "The largest bending stress and the shear stress of the side plate are taken at one point, on the safe side.",
        ),
        limitations=(
            "The moments grow when the boom bends under its axial force. Multiply them by the factor from the page for boom buckling.",
            "Plate buckling and the local stress below the wear pads are not covered.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-4104",
            "mechanical/K-4102",
            "mechanical/K-4106",
            "mechanical/K-4109",
            "mechanical/K-2301",
        ),
        formula=_formula,
    )
)
