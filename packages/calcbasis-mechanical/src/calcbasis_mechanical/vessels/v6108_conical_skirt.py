"""mechanical/V-6108 — conical (flared) skirt of a vertical vessel under weight and overturning moment."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6108"

THEORY = Source(
    title="Membrane forces in a conical shell under axial load and bending moment (shell statics), as applied "
    "to flared skirts in the vessel design texts (Bednar; Moss) and in NB/T 47041",
    license_status="public_domain_theory",
    note="At a section of mean diameter D the vertical load per length of circumference is W/(π·D) ± "
    "4·M/(π·D²), as for a cylindrical skirt (V-6101). In a cone of half apex angle α the meridional force has "
    "to carry it along the slope, so force and stress are larger by 1/cos α; the horizontal component, the "
    "vertical force times tan α, has to be taken by hoop action or a ring at each end of the cone. This is "
    "elementary statics, restated from first principles. The texts and NB/T 47041 were not read; the limit of "
    "about 15° usually quoted for flared skirts is from memory. Allowable stresses are code values and inputs.",
)


def _formula(v, ctx):
    d, t = v["mean_diameter"], v["thickness"]
    alpha = math.radians(v["half_apex_angle"])
    axial = v["weight"] * 1000.0 / (math.pi * d)  # N/mm
    bending = 4.0 * v["moment"] * 1.0e6 / (math.pi * d * d)  # N/mm
    vertical = axial + bending
    meridional = vertical / math.cos(alpha)
    tension = (bending - axial) / math.cos(alpha)
    thrust = vertical * math.tan(alpha)
    out = {
        "compressive_stress": meridional / t,
        "tensile_stress": tension / t,
        "meridional_force": meridional,
        "radial_thrust": thrust,
        "ring_force": thrust * d / 2.0 / 1000.0,
        "cone_factor": 1.0 / math.cos(alpha),
    }
    allowable = v["allowable_compressive_stress"]
    if allowable is not None:
        out["required_thickness"] = meridional / allowable
        out["utilisation"] = meridional / t / allowable
        if meridional / t > allowable * (1.0 + 1.0e-9):
            ctx.warn(
                "compression_above_allowable",
                f"The compressive stress ({meridional / t:.1f} MPa) exceeds the allowable ({allowable:.1f} MPa): "
                f"at least {meridional / allowable:.1f} mm is needed at this section.",
            )
    if tension <= 0.0:
        ctx.warn(
            "no_net_tension",
            "The weight outweighs the moment: the section stays in compression all round and the tensile "
            "stress is returned as a negative number.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conical skirt stresses under weight and overturning moment",
        version="1.0.0",
        summary=(
            "Meridional compressive and tensile stress at a section of a flared (conical) skirt, the thickness "
            "needed for an allowable compressive stress, and the horizontal thrust and ring force the junction "
            "has to take because the load path is inclined."
        ),
        keywords=(
            "conical skirt",
            "flared skirt",
            "skirt support",
            "overturning moment",
            "radial thrust",
            "锥形裙座",
            "裙座",
            "倾覆力矩",
            "水平推力",
        ),
        inputs=(
            Param("weight", "Weight carried at the section.", unit="kN", symbol="W", hard_min=0.0),
            Param("moment", "Overturning moment at the section.", unit="kN*m", symbol="M", hard_min=0.0),
            Param(
                "mean_diameter",
                "Mean diameter of the cone at the section (top or bottom of the skirt).",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Skirt thickness at the section, less corrosion.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "half_apex_angle",
                "Angle between the skirt and the vessel axis (0 for a cylindrical skirt).",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=45.0,
                soft_max=15.0,
                range_reason="flared skirts are usually kept to about 15° or less; steeper cones need a check of "
                "the junction as a cone-cylinder transition.",
            ),
            Param(
                "allowable_compressive_stress",
                "Allowable compressive (buckling) stress of the skirt (optional). A code value; no default.",
                unit="MPa",
                symbol="σ_c,allow",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("compressive_stress", "Largest meridional compressive stress (leeward side).", "MPa", "σ_c"),
            Output("tensile_stress", "Meridional stress on the windward side, tension positive.", "MPa", "σ_t"),
            Output("required_thickness", "Thickness for the allowable compressive stress.", "mm", "t_r"),
            Output("utilisation", "Compressive stress over the allowable.", "1", "σ_c/σ_c,allow"),
            Output("radial_thrust", "Horizontal force per length of circumference at the junction.", "N/mm", "H"),
            Output("ring_force", "Hoop force a ring at the junction would carry, H·D/2.", "kN", "Q"),
            Output("meridional_force", "Largest meridional force per length.", "N/mm", "N_s", intermediate=True),
            Output("cone_factor", "1/cos α.", "1", "1/cos α", intermediate=True),
        ),
        formulas=(
            "N_s = [W/(π·D) + 4·M/(π·D²)]/cos α",
            "σ_c = N_s/t, σ_t = [4·M/(π·D²) − W/(π·D)]/(t·cos α)",
            "t_r = N_s/σ_c,allow",
            "H = [W/(π·D) + 4·M/(π·D²)]·tan α, Q = H·D/2",
        ),
        assumptions=(
            "Thin shell; membrane forces only, no local bending at the junctions.",
            "The ring force is compressive at the wide end and tensile at the narrow end for a load pushing down.",
        ),
        limitations=(
            "Run it at the top and at the bottom of the skirt; the smaller diameter usually governs.",
            "Buckling of the cone, the skirt-to-vessel weld and the base ring are separate checks.",
        ),
        sources=(THEORY,),
        related=("mechanical/V-6101", "mechanical/V-6104", "mechanical/V-6107"),
        formula=_formula,
    )
)
