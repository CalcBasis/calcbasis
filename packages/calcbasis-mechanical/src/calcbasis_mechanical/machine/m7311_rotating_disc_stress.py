"""mechanical/M-7311 — stresses in a flat spinning disc, solid or with a bore."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._motion import DENSITY, DISC, POISSON, RPM, disc_stress

CALC_ID = "mechanical/M-7311"


def _formula(v, ctx):
    outer, inner = v["outer_diameter"] / 2.0, v["bore"] / 2.0
    if inner >= outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bore is not smaller than the disc.",
            hint="bore has to be smaller than outer_diameter.",
        )
    omega, nu = v["speed"] * RPM, v["poisson_ratio"]

    def at(r: float) -> tuple[float, float]:
        return disc_stress(v["density"], omega, nu, outer, inner, r)

    top = math.sqrt(outer * inner)
    hoop = at(inner)[1]
    rim = at(outer)[1]
    square = (outer**2 + outer * inner + inner**2) / 3.0
    mean = v["density"] * omega**2 * square * 1e-12
    result = {
        "largest_hoop_stress": hoop,
        "largest_radial_stress": at(top)[0],
        "radial_stress_diameter": 2.0 * top,
        "rim_hoop_stress": rim,
        "mean_hoop_stress": mean,
        "outer_growth": 2.0 * outer * rim / v["modulus"] * 1000.0,
        "rim_speed": omega * outer / 1000.0,
    }
    if inner > 0.0:
        result["bore_growth"] = 2.0 * inner * hoop / v["modulus"] * 1000.0
    if v["position"] is not None:
        r = v["position"] / 2.0
        if not inner <= r <= outer:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the diameter of {v['position']:g} mm does not lie on the disc.",
                hint="position is a diameter between bore and outer_diameter.",
            )
        radial, tangential = at(r)
        result["radial_stress"], result["hoop_stress"] = radial, tangential
        result["equivalent_stress"] = math.sqrt(radial**2 - radial * tangential + tangential**2)
    if v["allowable_stress"] is not None:
        result["utilization"] = 100.0 * hoop / v["allowable_stress"]
        result["allowable_speed"] = v["speed"] * math.sqrt(v["allowable_stress"] / hoop)
        if hoop > v["allowable_stress"] * (1.0 + 1e-9):
            ctx.warn("stress_too_high", f"The stress of {hoop:.4g} MPa is above {v['allowable_stress']:g} MPa.")
    if v["tensile_strength"] is not None:
        result["bursting_speed"] = v["speed"] * math.sqrt(v["tensile_strength"] / mean)
    if v["thickness"] is not None and v["thickness"] > 0.25 * outer:
        ctx.warn("thick_disc", "The disc is thick, so the stress also changes through the thickness by some percent.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stresses in a rotating disc",
        version="1.0.0",
        summary=(
            "Radial and hoop stress in a flat disc from its own rotation, solid or with a bore, the growth of bore and rim, the "
            "allowable speed and the bursting speed."
        ),
        keywords=(
            "rotating disk stress",
            "spinning disc",
            "centrifugal stress",
            "hoop stress of a rotor",
            "disc bore growth",
            "旋转圆盘应力",
            "离心应力",
            "转盘应力",
            "等厚圆盘",
        ),
        inputs=(
            positive("outer_diameter", "Outer diameter.", "mm", "D"),
            Param("bore", "Bore.", unit="mm", symbol="d", default=0.0, default_reason="solid disc", hard_min=0.0),
            positive("speed", "Speed.", "rpm", "n"),
            DENSITY,
            POISSON,
            positive(
                "modulus",
                "Modulus of elasticity.",
                "MPa",
                "E",
                required=False,
                default=206000.0,
                default_reason="steel",
            ),
            positive("thickness", "Thickness, only to check that the disc is thin.", "mm", "t", required=False),
            Param(
                "position",
                "Diameter at which the stresses are wanted.",
                unit="mm",
                symbol="d_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("allowable_stress", "Allowable stress.", "MPa", "σ_zul", required=False),
            positive("tensile_strength", "Tensile strength, for the bursting speed.", "MPa", "R_m", required=False),
        ),
        outputs=(
            Output("largest_hoop_stress", "Largest hoop stress, at the bore or in the centre.", "MPa", "σ_tmax"),
            Output("largest_radial_stress", "Largest radial stress.", "MPa", "σ_rmax"),
            Output("radial_stress_diameter", "Diameter at which it occurs.", "mm", "d_r"),
            Output("rim_hoop_stress", "Hoop stress at the outer edge.", "MPa", "σ_ta"),
            Output("mean_hoop_stress", "Hoop stress averaged over the section.", "MPa", "σ_m"),
            Output("radial_stress", "Radial stress at the given diameter.", "MPa", "σ_r"),
            Output("hoop_stress", "Hoop stress at the given diameter.", "MPa", "σ_t"),
            Output("equivalent_stress", "Von Mises stress at the given diameter.", "MPa", "σ_v"),
            Output("bore_growth", "Growth of the bore diameter.", "um", "Δ_d"),
            Output("outer_growth", "Growth of the outer diameter.", "um", "Δ_D"),
            Output("utilization", "Largest stress over the allowable one.", "percent", "U"),
            Output("allowable_speed", "Speed at which the allowable stress is reached.", "rpm", "n_zul"),
            Output("bursting_speed", "Speed at which the mean stress reaches the tensile strength.", "rpm", "n_B"),
            Output("rim_speed", "Speed at the outer edge.", "m/s", "v_o"),
        ),
        formulas=(
            "σ_r = (3 + ν)/32·ρ·ω²·(D² + d² − D²·d²/d_x² − d_x²)",
            "σ_t = ρ·ω²/32·((3 + ν)·(D² + d² + D²·d²/d_x²) − (1 + 3·ν)·d_x²)",
            "σ_tmax = ρ·ω²/16·((3 + ν)·D² + (1 − ν)·d²) with a bore, half of it for a solid disc",
            "σ_rmax = (3 + ν)/32·ρ·ω²·(D − d)², at d_r = √(D·d)",
            "σ_m = ρ·ω²·(D² + D·d + d²)/12, n_B = n·√(R_m/σ_m), n_zul = n·√(σ_zul/σ_tmax)",
            "Δ_d = d·σ_tmax/E, Δ_D = D·σ_ta/E, ω = π·n/30",
        ),
        assumptions=(
            "Thin disc of constant thickness with free edges, elastic material and constant speed and temperature.",
        ),
        limitations=(
            "Blades, a shrunk-on ring or the pressure of an interference fit add stresses that are not included.",
            "For bursting the material has to be ductile enough to even out the stress.",
        ),
        sources=(DISC,),
        related=("mechanical/M-7310", "mechanical/M-1303", "mechanical/M-2116"),
        formula=_formula,
    )
)
