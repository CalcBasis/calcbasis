"""mechanical/A-6407 — soft zone beside aluminium welds (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, GAMMA_W, choice, en1999, load, need, passes, positive

CALC_ID = "mechanical/A-6407"
DEPTHS = {
    "toe": ("thickness", "The plane at the weld toe"),
    "fusion_boundary": ("leg", "The fusion boundary of a fillet weld"),
    "partial_butt": ("throat", "A butt weld with partial penetration"),
}


def _formula(v, ctx):
    name, what = DEPTHS[v["plane"]]
    area = need(v, name, what) * v["length"] * v["plane_count"]
    normal, shear = v["normal_force"] * 1.0e3 / area, v["shear_force"] * 1.0e3 / area
    combined = sqrt(normal**2 + 3.0 * shear**2)
    strength = v["haz_strength"] / v["gamma_mw"]
    use = combined / strength
    passes(ctx, use, "The soft zone")
    return {
        "utilization": use,
        "normal_stress": normal,
        "shear_stress": shear,
        "combined_stress": combined,
        "normal_resistance": area * strength / 1.0e3,
        "shear_resistance": area * strength / sqrt(3.0) / 1.0e3,
        "failure_area": area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Soft zone beside aluminium welds (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Strength of the softened aluminium next to a butt or fillet weld by Eurocode 9, at the weld toe or at the "
            "fusion boundary, in tension, shear or both."
        ),
        keywords=(
            "HAZ strength beside weld Eurocode 9",
            "heat affected zone aluminium weld toe fusion boundary",
            "fu,haz EN 1999 8.6.3.4",
            "欧标铝合金 焊缝旁热影响区",
            "EN 1999 热影响区 熔合线 铝",
        ),
        inputs=(
            choice(
                "plane",
                "toe: through the whole plate at the weld toe. fusion_boundary: along the leg of a fillet weld. "
                "partial_butt: beside a butt weld with partial penetration.",
                *DEPTHS,
            ),
            load("normal_force", "Design force at right angles to this plane.", "kN", "N_Ed"),
            load("shear_force", "Design shear force in this plane, along the weld.", "kN", "V_Ed"),
            positive("length", "Length of the plane along the weld.", "mm", "L"),
            positive(
                "plane_count",
                "Number of equal planes that share the forces.",
                "1",
                "m",
                whole=True,
                default=1,
                default_reason="One plane.",
            ),
            positive("thickness", "Plate thickness, for the weld toe.", "mm", "t", required=False),
            positive("leg", "Leg of the fillet weld on this part, for the fusion boundary.", "mm", "g", required=False),
            positive("throat", "Throat of the butt weld with partial penetration.", "mm", "t_e", required=False),
            positive(
                "haz_strength",
                "Characteristic tensile strength of the soft zone, table 3.2, or factor times f_u (A-1203).",
                "MPa",
                "f_u,haz",
            ),
            GAMMA_W,
        ),
        outputs=(
            Output("utilization", "Combined stress over design strength.", "1", "U"),
            Output("normal_stress", "Normal stress.", "MPa", "σ_haz"),
            Output("shear_stress", "Shear stress.", "MPa", "τ_haz"),
            Output("combined_stress", "Combined stress.", "MPa", "σ_c"),
            Output("normal_resistance", "Normal force that the zone carries alone.", "kN", "N_Rd"),
            Output("shear_resistance", "Shear force that the zone carries alone.", "kN", "V_Rd"),
            Output("failure_area", "Area of the planes.", "mm**2", "A_f", intermediate=True),
        ),
        formulas=(
            "A_f = m·L·t (toe), m·L·g (fusion boundary), m·L·t_e (partial butt weld)",
            "σ_haz = N_Ed/A_f, τ_haz = V_Ed/A_f",
            "σ_c = √(σ_haz² + 3·τ_haz²) ≤ f_u,haz/γ_Mw",
            "N_Rd = A_f·f_u,haz/γ_Mw, V_Rd = N_Rd/√3",
            "U = σ_c·γ_Mw/f_u,haz",
        ),
        assumptions=(
            "The stress is even over the plane.",
            "The shear strength of the zone is its tensile strength over √3.",
        ),
        limitations=(
            EN_NOTE,
            "At a fillet weld check both the toe and the fusion boundary.",
            "The weld metal needs A-6405 or A-6406. Members with welds need the checks of the member as well.",
        ),
        sources=(en1999("8.6.3.4", "Resistance of the heat-affected zone, formulas (8.38) to (8.43)."),),
        related=("mechanical/A-6405", "mechanical/A-6406", "mechanical/A-1203"),
        formula=_formula,
    )
)
