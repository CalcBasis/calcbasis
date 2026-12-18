"""mechanical/G-5002 — elastic critical shear stress of a rectangular plate."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .g5001_plate_buckling_stress import euler_stress

CALC_ID = "mechanical/G-5002"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

THEORY = Source(
    title="Shear buckling of flat rectangular plates (Timoshenko & Gere, Theory of Elastic Stability; Bleich, "
    "Buckling Strength of Metal Structures; Gerard & Becker, NACA TN 3781)",
    license_status="public_domain",
    note="τ_cr = k_τ·π²·E/(12·(1 − ν²))·(t/b)², b the shorter side. Simply supported edges: k_τ = 5.34 + "
    "4.00/α²; clamped edges: k_τ = 8.98 + 5.60/α², with α = longer side / shorter side.",
)


def shear_factor(a: float, b: float, clamped: bool) -> float:
    """k_τ referred to the shorter side of an a × b panel."""
    alpha = max(a, b) / min(a, b)
    return 8.98 + 5.60 / alpha**2 if clamped else 5.34 + 4.00 / alpha**2


def _formula(v, ctx):
    a = v["length"] if v["length"] is not None else None
    d, t = v["depth"], v["thickness"]
    clamped = v["edges"] == "clamped"
    if a is None:
        k_short, short = (8.98 if clamped else 5.34), d
    else:
        k_short, short = shear_factor(a, d, clamped), min(a, d)
    tau_cr = k_short * euler_stress(v["elastic_modulus"], v["poisson_ratio"], t, short)
    # the same stress referred to the depth, as used for girder webs
    k_depth = k_short * (d / short) ** 2
    out = {
        "critical_shear_stress": tau_cr,
        "shear_buckling_factor": k_depth,
        "depth_to_thickness": d / t,
        "critical_shear_force": tau_cr * d * t * 1e-3,
    }
    if a is not None:
        out["aspect_ratio"] = a / d
    fy = v["yield_strength"]
    if fy is not None:
        tau_y = fy / math.sqrt(3.0)
        out["shear_slenderness"] = math.sqrt(tau_y / tau_cr)
        if tau_cr > tau_y:
            ctx.warn(
                "yields_before_buckling",
                "The elastic critical shear stress is above the shear yield stress f_y/√3: the panel "
                "yields before it buckles elastically.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Elastic shear buckling stress of a plate panel",
        version="1.0.0",
        summary=(
            "Elastic critical shear stress of a rectangular plate panel such as a girder web between "
            "transverse stiffeners, τ_cr = k_τ·π²·E/(12·(1 − ν²))·(t/d)², with the shear buckling factor for "
            "simply supported or clamped edges and any panel aspect ratio. Returns the critical shear "
            "stress and force and, when the yield strength is given, the shear slenderness."
        ),
        keywords=(
            "shear buckling stress",
            "shear buckling coefficient",
            "web panel shear buckling",
            "k tau",
            "stiffener spacing aspect ratio",
            "web shear slenderness",
            "剪切屈曲",
            "受剪板屈曲系数",
            "腹板剪切屈曲",
            "临界剪应力",
            "加劲肋间距",
        ),
        inputs=(
            Param("depth", "Depth of the panel (clear web depth).", unit="mm", symbol="d", **_POS),
            Param("thickness", "Thickness of the plate.", unit="mm", symbol="t", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
            Param(
                "length",
                "Length of the panel between transverse stiffeners. Leave out for a web without "
                "intermediate stiffeners.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "edges",
                "Support of all four edges of the panel.",
                kind="choice",
                choices=("simply_supported", "clamped"),
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                hard_min=0.0,
                hard_max=0.5,
                default=0.3,
                default_reason="0.3 is the usual value for steel in the elastic range.",
            ),
            Param(
                "yield_strength",
                "Yield strength, for the shear slenderness.",
                unit="MPa",
                symbol="f_y",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("critical_shear_stress", "Elastic critical shear stress.", "MPa", "τ_cr"),
            Output("shear_buckling_factor", "Shear buckling factor referred to the panel depth.", "1", "k_τ"),
            Output("critical_shear_force", "Critical shear stress times depth times thickness.", "kN", "V_cr"),
            Output(
                "shear_slenderness", "Shear slenderness √((f_y/√3)/τ_cr), when the yield strength is given.", "1", "λ_w"
            ),
            Output("aspect_ratio", "Panel length divided by depth.", "1", "a/d", intermediate=True),
            Output("depth_to_thickness", "Depth divided by thickness.", "1", "d/t", intermediate=True),
        ),
        formulas=(
            "τ_cr = k_τ·π²·E/(12·(1 − ν²))·(t/d)²",
            "k_τ = 5.34 + 4.00·(d/a)²",
            "k_τ = 4.00 + 5.34·(d/a)²",
            "V_cr = τ_cr·d·t",
            "λ_w = √(f_y/(√3·τ_cr))",
        ),
        assumptions=(
            "The panel is flat, isotropic and elastic and loaded in pure shear.",
            "The first expression for k_τ applies when a/d ≥ 1 and the second when a/d < 1, both for simply "
            "supported edges. With clamped edges the constants 5.34 and 4.00 become 8.98 and 5.60.",
            "Without intermediate stiffeners the panel is taken as infinitely long: k_τ = 5.34, or 8.98 with "
            "clamped edges.",
        ),
        limitations=(
            "This is the elastic critical stress, not a design shear resistance: post-buckling tension "
            "field action can add considerable strength (see G-3402), and stocky webs yield first.",
            "Longitudinal stiffeners and the rigidity required of transverse stiffeners are not covered.",
        ),
        sources=(THEORY,),
        related=("mechanical/G-5001", "mechanical/G-5003", "mechanical/G-3408", "mechanical/G-3402"),
        formula=_formula,
    )
)
