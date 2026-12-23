"""mechanical/G-7632 — disc bearing of a bridge, AASHTO LRFD 14.7.8 after the FHWA superstructure manual."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7632"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_LIMIT = 5.0 * 6.894757293168361


def _formula(v, ctx):
    outer, hole = v["disc_diameter"], v["hole_diameter"]
    if hole >= outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hole must be smaller than the disc. No result is returned.",
            hint="Check hole_diameter and disc_diameter.",
        )
    load = v["service_load"] * 1000.0
    stress = load / (pi / 4.0 * (outer**2 - hole**2))
    shear = max(v["strength_shear"], v["extreme_shear"], 0.15 * v["service_load"])
    out = {
        "stress_ratio": stress / _LIMIT,
        "plate_thickness": (0.06 if v["support"] == "concrete" else 0.045) * outer,
        "ring_depth": 0.03 * outer,
        "design_shear": shear,
        "disc_stress": stress,
        "minimum_diameter": sqrt(4.0 * load / (pi * _LIMIT) + hole**2),
    }
    if stress > _LIMIT:
        ctx.warn("disc_stress", "The pressure on the disc is above 34.5 MPa (5.0 ksi): use a larger disc.")
    thickness = v["disc_thickness"]
    if thickness is not None:
        out["deflection_limit"] = 0.10 * thickness
        out["creep_limit"] = 0.08 * thickness
        ratios = []
        if v["deflection"] is not None:
            ratios.append(v["deflection"] / out["deflection_limit"])
        if v["creep_deflection"] is not None:
            ratios.append(v["creep_deflection"] / out["creep_limit"])
        if ratios:
            out["deflection_ratio"] = max(ratios)
            if out["deflection_ratio"] > 1.0:
                ctx.warn("deflection", "The disc is compressed too much: use a thicker or wider disc.")
    elif v["deflection"] is not None or v["creep_deflection"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the deflection check needs disc_thickness. No result is returned.",
            hint="Enter the thickness of the unloaded disc.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Disc bearing of a bridge: urethane disc, steel plates, limiting ring and shear force (AASHTO LRFD)",
        version="1.0.0",
        summary="Pressure and deflection of the elastomeric disc of a disc bearing, the smallest thickness of its steel plates, the depth of the limiting ring and the force for the shear pin.",
        keywords=(
            "disc bearing design AASHTO 14.7.8",
            "polyether urethane disc bridge bearing",
            "shear resisting mechanism disc bearing",
            "limiting ring depth disc bearing",
            "桥梁 盘式支座 设计 AASHTO",
            "聚氨酯 圆盘支座 压应力",
            "盘式支座 剪力销 水平力",
        ),
        inputs=(
            Param("disc_diameter", "Diameter of the disc at its smallest section.", unit="mm", symbol="D_d", **_POS),
            Param(
                "hole_diameter",
                "Diameter of the hole in the disc for the shear pin.",
                unit="mm",
                symbol="d_o",
                default=0.0,
                default_reason="Solid disc.",
                hard_min=0.0,
            ),
            Param("service_load", "Largest vertical service load.", unit="kN", symbol="P_s", **_POS),
            Param(
                "support",
                "What the steel plates bear on: concrete or grout, or a steel girder or plate.",
                kind="choice",
                choices=("concrete", "steel"),
            ),
            Param(
                "strength_shear",
                "Horizontal load for strength.",
                unit="kN",
                symbol="H_u",
                default=0.0,
                default_reason="None.",
                hard_min=0.0,
            ),
            Param(
                "extreme_shear",
                "Horizontal load for the extreme event.",
                unit="kN",
                symbol="H_EQ",
                default=0.0,
                default_reason="None.",
                hard_min=0.0,
            ),
            Param("disc_thickness", "Thickness of the unloaded disc.", unit="mm", symbol="t_d", required=False, **_POS),
            Param(
                "deflection",
                "Instant deflection under the total load.",
                unit="mm",
                symbol="δ_i",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "creep_deflection",
                "Added deflection from creep.",
                unit="mm",
                symbol="δ_cr",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("stress_ratio", "Pressure on the disc over 34.5 MPa.", "1", "σ_s/σ_lim"),
            Output("plate_thickness", "Smallest thickness of the upper and lower steel plate.", "mm", "t_PL"),
            Output("ring_depth", "Smallest depth of the limiting ring, if one is used.", "mm", "h_ring"),
            Output("design_shear", "Horizontal force for the shear-resisting mechanism, in any direction.", "kN", "H"),
            Output("deflection_ratio", "Largest deflection over its limit.", "1", "η_δ"),
            Output("disc_stress", "Pressure on the disc.", "MPa", "σ_s", intermediate=True),
            Output("minimum_diameter", "Disc diameter at the pressure limit.", "mm", "D_min", intermediate=True),
            Output("deflection_limit", "Limit of the instant deflection.", "mm", "δ_i,lim", intermediate=True),
            Output("creep_limit", "Limit of the creep deflection.", "mm", "δ_cr,lim", intermediate=True),
        ),
        formulas=(
            "σ_s = 4·P_s/[π·(D_d² − d_o²)] ≤ 34.5 MPa (5.0 ksi)",
            "On steel: t_PL = 0.045·D_d",
            "On concrete: t_PL = 0.06·D_d",
            "h_ring = 0.03·D_d",
            "H = max(H_u, H_EQ, 0.15·P_s)",
            "δ_i ≤ 0.10·t_d, δ_cr ≤ 0.08·t_d",
        ),
        assumptions=(
            "The disc has a hardness of 45 to 65 Shore D.",
            "No part of the bearing lifts off.",
        ),
        limitations=(
            "The moment from the disc and the shear pin itself are not worked out.",
            "A PTFE sliding surface needs its own stress check.",
            "The deflections come from tests or from the maker.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("superstructures", "8.2.4.2.2 (pages 8.40 to 8.41)"),),
        related=(
            "mechanical/G-7629",
            "mechanical/G-7633",
        ),
        formula=_formula,
    )
)
