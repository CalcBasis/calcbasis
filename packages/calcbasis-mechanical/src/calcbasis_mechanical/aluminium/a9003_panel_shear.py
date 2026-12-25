"""mechanical/A-9003 — shear buckling of the webs of aluminium roof panels (GB 50429-2007)."""

from __future__ import annotations

from math import radians, sin, sqrt

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, PROOF, gb50429, load, passes, positive

CALC_ID = "mechanical/A-9003"


def _formula(v, ctx):
    height, thickness, proof = v["web_height"], v["thickness"], v["proof_strength"]
    ratio, change = height / thickness, 875.0 / sqrt(proof)
    critical = 320.0 * sqrt(proof) / ratio if ratio <= change else 280000.0 / ratio**2
    least = min(critical, v["shear_strength"])
    upright = height * thickness * sin(radians(v["web_angle"]))
    stress = v["shear"] * 1.0e3 / (v["webs"] * upright)
    passes(ctx, stress / least, "The web")
    return {
        "utilization": stress / least,
        "shear_stress": stress,
        "critical_stress": critical,
        "web_resistance": upright * least / 1.0e3,
        "resistance": v["webs"] * upright * least / 1.0e3,
        "ratio": ratio,
        "ratio_change": change,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear buckling of aluminium panel webs (GB 50429)",
        version="1.0.0",
        summary=(
            "Shear resistance of the thin webs of an aluminium roof or wall panel by GB 50429-2007, with elastic and "
            "inelastic shear buckling."
        ),
        keywords=(
            "aluminium panel web shear buckling",
            "aluminum trapezoidal sheet shear",
            "thin web aluminium roof sheet",
            "铝合金面板 腹板 剪切屈曲",
            "铝合金屋面板 抗剪",
        ),
        inputs=(
            load("shear", "Shear force on all webs together.", "kN", "V"),
            positive("webs", "Number of webs that carry it.", "1", "n_w", whole=True),
            positive("web_height", "Flat length of the web, along its slope.", "mm", "h"),
            positive("thickness", "Thickness of the sheet.", "mm", "t"),
            positive("web_angle", "Angle between the web and the flat of the panel.", "deg", "θ", hard_max=90.0),
            PROOF,
            positive("shear_strength", "Design shear strength of the alloy.", "MPa", "f_v"),
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("resistance", "Shear resistance of all webs.", "kN", "V_R"),
            Output("web_resistance", "Shear resistance of one web, for A-9006.", "kN", "V_u"),
            Output("shear_stress", "Mean shear stress.", "MPa", "τ"),
            Output("critical_stress", "Design stress for shear buckling.", "MPa", "τ_cr"),
            Output("ratio", "Height over thickness of the web.", "1", "β_w", intermediate=True),
            Output("ratio_change", "Ratio at which elastic buckling begins.", "1", "β_c", intermediate=True),
        ),
        formulas=(
            "β_w = h/t, β_c = 875/√(f_02)",
            "τ_cr = 320·√(f_02)/β_w for β_w ≤ β_c, 280000/β_w² above, in MPa",
            "τ = V/(n_w·h·t·sin(θ)), U = τ/min(τ_cr, f_v)",
            "V_u = h·t·sin(θ)·min(τ_cr, f_v), V_R = n_w·V_u",
        ),
        assumptions=(
            "Webs without upright stiffeners: buckling factor 5.34. The numbers include the partial factor 1.2.",
            "All webs share the force evenly.",
        ),
        limitations=(GB_NOTE, "For a curved web, h is the straight line between the ends of the curve."),
        sources=(gb50429("11.3.1 and 11.4.2, with commentary", "Critical shear stress and resistance of a web."),),
        related=("mechanical/A-9004", "mechanical/A-9006", "mechanical/A-3401"),
        formula=_formula,
    )
)
