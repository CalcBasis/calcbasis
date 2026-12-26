"""mechanical/Z-6405 — bending of an apron pan under load and falling lumps."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import PAN, G

CALC_ID = "mechanical/Z-6405"


def _formula(v, ctx):
    span, module = v["span"], v["section_modulus"] * 1000.0
    stiff = 1000.0 * v["modulus"] * v["moment_of_inertia"] * 1e4  # N·mm²
    layer = v["bulk_density"] * v["layer_height"] * v["pan_pitch"] / 1000.0
    line = G * (layer + v["pan_mass"] / (span / 1000.0)) / 1000.0  # kN/m = N/mm
    moment = line * span**2 / 8.0
    sag = 5.0 * line * span**4 / (384.0 * stiff)
    out = {
        "line_load": line,
        "static_moment": moment / 1e6,
        "static_stress": moment / module,
        "static_deflection": sag,
        "total_stress": moment / module,
        "total_deflection": sag,
    }
    if v["lump_mass"] > 0.0:
        weight = v["lump_mass"] * G / v["sharing_pans"]
        rest = weight * span**3 / (48.0 * stiff)  # deflection under the lump at rest, mm
        factor = 1.0 + math.sqrt(1.0 + 2000.0 * v["drop_height"] / rest)
        out["impact_factor"] = factor
        out["impact_force"] = factor * weight / 1000.0
        out["impact_stress"] = factor * weight * span / (4.0 * module)
        out["total_stress"] += out["impact_stress"]
        out["total_deflection"] += factor * rest
    if v["allowed_stress"] is not None:
        out["utilization"] = out["total_stress"] / v["allowed_stress"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("overstressed", "The stress is above the allowed one: cushion the fall or take a stiffer pan.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending of an apron pan under load and falling lumps",
        version="1.0.0",
        summary="Stress and deflection of a pan between two chains from its own weight and the layer of material, and the force, stress and deflection when a lump falls on its middle.",
        keywords=(
            "apron pan",
            "slat bending",
            "impact of lumps",
            "apron feeder",
            "deflection",
            "链板",
            "板式给料机",
            "弯曲强度",
            "落料冲击",
            "承载板",
        ),
        inputs=(
            Param(
                "span",
                "Distance between the supports of the pan at the chains.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("pan_pitch", "Pitch of the pans.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("pan_mass", "Mass of one pan between the supports.", unit="kg", symbol="m_p", hard_min=0.0),
            Param("layer_height", "Height of the material over the pan.", unit="m", symbol="h_m", hard_min=0.0),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "moment_of_inertia",
                "Second moment of area of one pan.",
                unit="cm**4",
                symbol="I",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "section_modulus",
                "Section modulus of one pan.",
                unit="cm**3",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lump_mass",
                "Mass of the largest lump.",
                unit="kg",
                symbol="m_S",
                required=False,
                default=0.0,
                default_reason="no lumps",
                hard_min=0.0,
            ),
            Param(
                "drop_height",
                "Free fall of the lump onto the pan.",
                unit="m",
                symbol="h_f",
                required=False,
                default=0.0,
                default_reason="laid on",
                hard_min=0.0,
            ),
            Param(
                "sharing_pans",
                "Number of pans that catch the lump together.",
                symbol="z",
                required=False,
                default=1.0,
                default_reason="one pan alone",
                hard_min=1.0,
                whole=True,
                hard_max=5.0,
            ),
            Param(
                "allowed_stress",
                "Allowed stress for the lump case.",
                unit="MPa",
                symbol="σ_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Modulus of elasticity.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("line_load", "Load per length of the pan.", "kN/m", "q"),
            Output("static_moment", "Bending moment from it.", "kN*m", "M_s"),
            Output("static_stress", "Stress from it.", "MPa", "σ_s"),
            Output("static_deflection", "Deflection from it.", "mm", "y_s"),
            Output("impact_force", "Peak force of the lump on one pan.", "kN", "F_S"),
            Output("impact_factor", "Peak force over the weight of the lump.", "1", "k_S"),
            Output("impact_stress", "Stress from the lump.", "MPa", "σ_S"),
            Output("total_stress", "Sum of both stresses.", "MPa", "σ"),
            Output("total_deflection", "Sum of both deflections.", "mm", "y"),
            Output("utilization", "Total over allowed stress.", "1", "u"),
        ),
        formulas=(
            "q = g·(ρ·h_m·t/1000 + 1000·m_p/L)/1000",
            "M_s = q·L²/(8·10⁶), y_s = 5·q·L⁴/(384·E·I)",
            "k_S = 1 + √(1 + 2·h_f/y_0), y_0 = m_S·g·L³/(48·z·E·I)",
            "F_S = k_S·m_S·g/(1000·z), σ_S = F_S·L/(4·W)",
        ),
        assumptions=(
            "The pan is a simple beam on both chains, and the lump hits its middle.",
            "All energy of the fall bends the pan: chains, rails and a bed of material take none, which is on the safe side.",
        ),
        limitations=(
            "Very stiff pans get huge forces in this model. There the dent under the lump and the give of the rails decide.",
            "Pans carried by rollers in between have shorter spans: use the distance of the supports.",
        ),
        sources=(PAN,),
        related=(
            "mechanical/Z-6401",
            "mechanical/Z-6404",
            "mechanical/Z-4010",
            "mechanical/K-1111",
        ),
        formula=_formula,
    )
)
