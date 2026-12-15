"""mechanical/P-209 — Lamé stresses in a thick-walled cylinder under internal and external pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-209"
END_CONDITIONS = ("closed", "open", "plane_strain")

LAME = Source(
    title="Lamé equations for a thick-walled cylinder under internal and external pressure (Lamé and Clapeyron, 1833)",
    license_status="public_domain",
    note="σ_θ, σ_r = A ± B/r² with A = (p_i·r_i² − p_o·r_o²)/(r_o² − r_i²) and B = (p_i − p_o)·r_i²·r_o²/"
    "(r_o² − r_i²). In every text on elasticity or strength of materials.",
)


def stresses(pi: float, po: float, ri: float, ro: float, r: float, ends: str, nu: float) -> tuple[float, float, float]:
    a = (pi * ri**2 - po * ro**2) / (ro**2 - ri**2)
    b = (pi - po) * ri**2 * ro**2 / (ro**2 - ri**2)
    hoop, radial = a + b / r**2, a - b / r**2
    axial = {"closed": a, "open": 0.0, "plane_strain": 2.0 * nu * a}[ends]
    return hoop, radial, axial


def von_mises(s1: float, s2: float, s3: float) -> float:
    return math.sqrt(0.5 * ((s1 - s2) ** 2 + (s2 - s3) ** 2 + (s3 - s1) ** 2))


def _formula(v, ctx):
    ro, t = v["outside_diameter"] / 2.0, v["wall_thickness"]
    if t >= ro:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the wall ({t:g} mm) is not smaller than the outside "
            f"radius ({ro:g} mm), so there is no bore. No result is returned.",
            hint="Check the wall thickness and its unit.",
        )
    ri = ro - t
    pi, po, ends, nu = v["internal_pressure"], v["external_pressure"], v["end_condition"], v["poisson_ratio"]
    hi, radi, axi = stresses(pi, po, ri, ro, ri, ends, nu)
    ho, rado, axo = stresses(pi, po, ri, ro, ro, ends, nu)
    out = {
        "hoop_stress_inner": hi,
        "hoop_stress_outer": ho,
        "radial_stress_inner": radi,
        "radial_stress_outer": rado,
        "axial_stress": axi,
        "von_mises_inner": von_mises(hi, radi, axi),
        "von_mises_outer": von_mises(ho, rado, axo),
        "tresca_inner": max(hi, radi, axi) - min(hi, radi, axi),
        "radius_ratio": ro / ri,
        "thin_wall_hoop_stress": (pi - po) * v["outside_diameter"] / (2.0 * t),
    }
    if out["von_mises_outer"] > out["von_mises_inner"]:
        ctx.warn(
            "outer_surface_governs",
            "The equivalent stress is higher at the outer surface than at the bore, as happens under "
            "external pressure with some end conditions. Check both.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thick-walled cylinder stresses (Lamé)",
        version="1.0.0",
        summary=(
            "Elastic stresses in a thick-walled pipe or cylinder under internal and external pressure by the "
            "Lamé equations: hoop and radial stress at the bore and at the outer surface, the axial stress for "
            "closed ends, open ends or plane strain, and the von Mises and Tresca equivalent stresses. Use it "
            "where the wall is too thick for the thin-wall formulas (D/t below about 10, or t ≥ D/6)."
        ),
        keywords=(
            "Lame equations",
            "thick wall cylinder",
            "thick walled pipe stress",
            "hoop stress radial stress",
            "von Mises pressure cylinder",
            "high pressure tubing",
            "拉梅公式",
            "厚壁圆筒",
            "环向应力",
            "径向应力",
            "当量应力",
        ),
        inputs=(
            Param(
                "outside_diameter", "Outside diameter.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("wall_thickness", "Wall thickness.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("internal_pressure", "Internal gauge pressure.", unit="MPa", symbol="p_i", hard_min=0.0),
            Param(
                "external_pressure",
                "External gauge pressure.",
                unit="MPa",
                symbol="p_o",
                default=0.0,
                default_reason="pipe in air, no external pressure",
                hard_min=0.0,
            ),
            Param(
                "end_condition",
                "closed: capped ends, the pressure thrust is carried by the wall; open: no axial stress; "
                "plane_strain: axial strain prevented.",
                kind="choice",
                choices=END_CONDITIONS,
                default="closed",
                default_reason="a pressurised pipe with closed ends or elbows carries the end thrust in its wall",
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio, used only for plane_strain.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("von_mises_inner", "von Mises equivalent stress at the bore.", "MPa", "σ_e"),
            Output("hoop_stress_inner", "Hoop stress at the bore.", "MPa", "σ_θi"),
            Output("hoop_stress_outer", "Hoop stress at the outer surface.", "MPa", "σ_θo"),
            Output("radial_stress_inner", "Radial stress at the bore (equals −p_i).", "MPa", "σ_ri"),
            Output("axial_stress", "Axial stress, uniform over the wall.", "MPa", "σ_z"),
            Output(
                "radial_stress_outer", "Radial stress at the outer surface (equals −p_o).", "MPa", intermediate=True
            ),
            Output("von_mises_outer", "von Mises equivalent stress at the outer surface.", "MPa", intermediate=True),
            Output("tresca_inner", "Tresca stress intensity at the bore.", "MPa", intermediate=True),
            Output("radius_ratio", "Outer over inner radius.", "1", intermediate=True),
            Output(
                "thin_wall_hoop_stress",
                "Barlow value (p_i − p_o)·D/(2·t), for comparison.",
                "MPa",
                intermediate=True,
            ),
        ),
        formulas=(
            "A = (p_i·r_i² − p_o·r_o²)/(r_o² − r_i²)",
            "B = (p_i − p_o)·r_i²·r_o²/(r_o² − r_i²)",
            "σ_θ(r) = A + B/r²",
            "σ_r(r) = A − B/r²",
            "σ_z = A (closed ends), 0 (open ends), 2·ν·A (plane strain)",
            "σ_e = √(((σ_θ − σ_r)² + (σ_r − σ_z)² + (σ_z − σ_θ)²)/2)",
        ),
        assumptions=(
            "Linear elastic, homogeneous, isotropic material; long cylinder away from the ends.",
            "Pressure loading only: no bending, torsion, thermal gradient or residual stress.",
        ),
        limitations=(
            "Elastic stresses only; no yielding, autofrettage, creep or fatigue assessment.",
            "No allowable stress or code check is applied; compare the result with the limit that applies.",
        ),
        sources=(LAME,),
        related=("mechanical/P-208", "mechanical/P-201", "mechanical/P-202"),
        formula=_formula,
    )
)
