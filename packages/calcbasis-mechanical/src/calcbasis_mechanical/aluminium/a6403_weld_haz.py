"""mechanical/A-6403 — heat-affected zone at an aluminium weld (GB 50429-2007)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, choice, gb50429, load, need, passes, positive

CALC_ID = "mechanical/A-6403"


def _formula(v, ctx):
    if v["plane"] == "fusion_face":
        depth = need(v, "leg", "The fusion face of a fillet weld")
    else:
        depth = need(v, "thickness", "The section at the weld toe")
    area = depth * v["length"] * v["plane_count"]
    normal, shear = v["normal_force"] * 1.0e3 / area, v["shear_force"] * 1.0e3 / area
    combined = sqrt(normal**2 + 3.0 * shear**2)
    strength, shear_strength = v["haz_strength"], v["haz_shear_strength"]
    use = max(normal / strength, shear / shear_strength, combined / strength)
    passes(ctx, use, "The heat-affected zone")
    return {
        "utilization": use,
        "normal_stress": normal,
        "shear_stress": shear,
        "combined_stress": combined,
        "normal_resistance": area * strength / 1.0e3,
        "shear_resistance": area * shear_strength / 1.0e3,
        "failure_area": area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat-affected zone at an aluminium weld (GB 50429)",
        version="1.0.0",
        summary=(
            "Strength of the softened aluminium next to a butt or fillet weld by GB 50429-2007: at the weld toe "
            "through the plate, or along the leg of a fillet weld, in tension, shear or both."
        ),
        keywords=(
            "heat affected zone check weld aluminium",
            "HAZ failure plane weld toe aluminum",
            "fusion face fillet weld aluminium",
            "焊接热影响区 强度校核 铝合金",
            "铝合金焊缝 临界失效面",
            "焊趾 热影响区 强度",
        ),
        inputs=(
            choice(
                "plane",
                "Section to check: through the plate at the weld toe (butt and fillet welds), or the leg face where a "
                "fillet weld joins the plate.",
                "weld_toe",
                "fusion_face",
            ),
            load("normal_force", "Force at right angles to this section.", "kN", "N"),
            load("shear_force", "Force in this section, along the weld.", "kN", "V"),
            positive("length", "Length of the section along the weld.", "mm", "l"),
            positive("plane_count", "Number of equal sections that share the force.", "1", "m", whole=True),
            positive("thickness", "Plate thickness, for the weld toe.", "mm", "t", required=False),
            positive("leg", "Leg of the fillet weld, for the fusion face.", "mm", "h_f", required=False),
            positive("haz_strength", "Design strength of the heat-affected zone (A-1001).", "MPa", "f_uhaz"),
            positive("haz_shear_strength", "Design shear strength of the zone (A-1001).", "MPa", "f_vhaz"),
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("normal_stress", "Normal stress.", "MPa", "σ_haz"),
            Output("shear_stress", "Shear stress.", "MPa", "τ_haz"),
            Output("combined_stress", "Combined stress.", "MPa", "σ_v"),
            Output("normal_resistance", "Normal force that the zone carries alone.", "kN", "N_R"),
            Output("shear_resistance", "Shear force that the zone carries alone.", "kN", "V_R"),
            Output("failure_area", "Area of the sections.", "mm**2", "A_f", intermediate=True),
        ),
        formulas=(
            "A_f = m·l·t at the weld toe, m·l·h_f at the fusion face",
            "σ_haz = N/A_f ≤ f_uhaz, τ_haz = V/A_f ≤ f_vhaz",
            "σ_v = √(σ_haz² + 3·τ_haz²) ≤ f_uhaz",
            "U = max(σ_haz/f_uhaz, τ_haz/f_vhaz, σ_v/f_uhaz)",
        ),
        assumptions=("The stress is even over the section.",),
        limitations=(
            GB_NOTE,
            "At a fillet weld check both the weld toe and the fusion face.",
            "The weld itself needs A-6401 or A-6402. The code prefers welds that are stronger than the zone.",
        ),
        sources=(gb50429("9.2.4 and figure 9.2.4", "Failure sections and stress checks in the heat-affected zone."),),
        related=("mechanical/A-6401", "mechanical/A-6402", "mechanical/A-1201"),
        formula=_formula,
    )
)
