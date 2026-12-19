"""mechanical/G-5305 — EN 1993-1-5 intermediate transverse stiffener: minimum stiffness and axial force."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5305"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="9.1(2), 9.3.3(3) with its note, figure 9.1 (2006 edition with corrigendum AC:2009)",
    note="I_st ≥ 1.5·h_w³·t³/a² when a/h_w < √2 and I_st ≥ 0.75·h_w·t³ otherwise. The stiffener section may include a "
    "width of web of 15·ε·t on each side. Rigid intermediate stiffeners may be designed for an axial force "
    "V_Ed − f_yw·h_w·t/(λ_w²·√3·γ_M1). Method cited; text not reproduced. Checked against the text of "
    "EN 1993-1-5:2006 (BS EN copy with the corrigendum) on 2026-12-18.",
)


def required_inertia(hw: float, t: float, a: float) -> float:
    """Minimum I_st of expression (9.6)."""
    if a / hw < math.sqrt(2.0):
        return 1.5 * hw**3 * t**3 / a**2
    return 0.75 * hw * t**3


def _formula(v, ctx):
    hw, t, a, fyw = v["web_depth"], v["web_thickness"], v["stiffener_spacing"], v["web_yield_strength"]
    bs, ts = v["stiffener_outstand"], v["stiffener_thickness"]
    eps = math.sqrt(235.0 / fyw)
    web_width = min(30.0 * eps * t + ts, a)
    # double-sided flats, symmetric about the mid-plane of the web
    provided = ts * (2.0 * bs + t) ** 3 / 12.0 + (web_width - ts) * t**3 / 12.0
    area = 2.0 * bs * ts + web_width * t
    required = required_inertia(hw, t, a)
    out = {
        "required_inertia": required,
        "provided_inertia": provided,
        "stiffness_ratio": required / provided,
        "effective_area": area,
        "web_width": web_width,
        "aspect_ratio": a / hw,
    }
    if provided < required:
        ctx.warn(
            "stiffener_too_flexible",
            f"The stiffener provides {provided / required:.2f} of the second moment of area needed to act as "
            "a rigid support for the web panels.",
        )
    if v["design_shear"] is not None and v["web_slenderness"] is not None:
        buckling = fyw * hw * t / (v["web_slenderness"] ** 2 * math.sqrt(3.0) * v["gamma_m1"]) * 1e-3
        out["axial_force"] = max(0.0, v["design_shear"] - buckling)
    elif (v["design_shear"] is None) != (v["web_slenderness"] is None):
        ctx.warn(
            "axial_force_not_computed",
            "The axial force in the stiffener needs both the design shear and the web slenderness λ_w.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="EN 1993-1-5 intermediate transverse stiffener: stiffness and axial force",
        version="1.0.0",
        summary=(
            "Checks whether a double-sided flat transverse stiffener is stiff enough to act as a rigid "
            "support for the web panels of a plate girder in shear, EN 1993-1-5 clause 9.3.3(3): I_st ≥ "
            "1.5·h_w³·t³/a² for a/h_w < √2, otherwise 0.75·h_w·t³. The stiffener section includes 15·ε·t of web "
            "on each side. Also returns the axial force from shear for which the stiffener may be designed."
        ),
        keywords=(
            "intermediate transverse stiffener",
            "stiffener minimum second moment of area",
            "rigid transverse stiffener",
            "EN 1993-1-5 clause 9.3.3",
            "stiffener axial force from shear",
            "中间横向加劲肋",
            "加劲肋最小惯性矩",
            "欧标加劲肋刚度",
            "加劲肋轴力",
        ),
        inputs=(
            Param("web_depth", "Clear depth of the web.", unit="mm", symbol="h_w", **_POS),
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t", **_POS),
            Param("stiffener_spacing", "Distance between transverse stiffeners.", unit="mm", symbol="a", **_POS),
            Param("web_yield_strength", "Yield strength of the web.", unit="MPa", symbol="f_yw", **_POS),
            Param(
                "stiffener_outstand",
                "Width of the flat on each side of the web.",
                unit="mm",
                symbol="b_s",
                **_POS,
            ),
            Param("stiffener_thickness", "Thickness of the flats.", unit="mm", symbol="t_s", **_POS),
            Param(
                "design_shear",
                "Design shear force, for the axial force in the stiffener.",
                unit="kN",
                symbol="V_Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "web_slenderness",
                "Modified slenderness of the web panel, from G-5101; needed for the axial force.",
                symbol="λ_w",
                required=False,
                **_POS,
            ),
            Param(
                "gamma_m1",
                "Partial factor γ_M1.",
                symbol="γ_M1",
                default=1.0,
                default_reason="the value recommended by EN 1993-1-1 for buildings; the National Annex and "
                "the application part (for bridges, EN 1993-2) may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("required_inertia", "Minimum second moment of area of the stiffener.", "mm**4", "I_st,min"),
            Output("provided_inertia", "Second moment of area provided, about the web mid-plane.", "mm**4", "I_st"),
            Output("stiffness_ratio", "Required divided by provided; it should not exceed 1.0.", "1", "I_st,min/I_st"),
            Output("axial_force", "Axial force from shear for the design of the stiffener.", "kN", "N_st"),
            Output("effective_area", "Area of the stiffener section with the web strip.", "mm**2", "A_st"),
            Output("web_width", "Width of web counted with the stiffener.", "mm", "b_w,eff", intermediate=True),
            Output("aspect_ratio", "Stiffener spacing divided by web depth.", "1", "a/h_w", intermediate=True),
        ),
        formulas=(
            "I_st,min = 1.5·h_w³·t³/a²",
            "I_st,min = 0.75·h_w·t³",
            "I_st = t_s·(2·b_s + t)³/12 + (b_w,eff − t_s)·t³/12",
            "b_w,eff = 30·ε·t + t_s",
            "N_st = V_Ed − f_yw·h_w·t/(λ_w²·√3·γ_M1)",
            "A_st = 2·b_s·t_s + b_w,eff·t",
        ),
        assumptions=(
            "The first expression for I_st,min applies when a/h_w < √2 and the second when a/h_w ≥ √2.",
            "The stiffener is a pair of equal flats, one on each side of the web, so its centroid lies in the "
            "web mid-plane. The web strip is 15·ε·t on each side of the stiffener with ε = √(235/f_yw), not "
            "more than the stiffener spacing in total.",
            "The axial force is not taken below zero. With a varying shear it is worked out for the shear at "
            "0.5·h_w from the edge of the panel with the largest shear.",
        ),
        limitations=(
            "Single-sided and other asymmetric stiffeners, whose eccentricity has to be allowed for, are not covered.",
            "The buckling check of the stiffener as a strut (clause 9.4, buckling curve c, length not less "
            "than 0.75·h_w), external loads on it, the requirements of clause 9.2.1 for stiffeners of plates "
            "in compression and the torsional buckling criterion (G-5309) are separate checks.",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5101", "mechanical/G-5309", "mechanical/G-5302"),
        formula=_formula,
    )
)
