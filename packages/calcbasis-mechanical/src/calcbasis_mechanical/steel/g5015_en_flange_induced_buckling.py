"""mechanical/G-5015 — EN 1993-1-5 web slenderness limit against flange induced buckling."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5015"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="8(1) and (2) (2006 edition with corrigendum AC:2009)",
    note="h_w/t_w ≤ k·(E/f_yf)·√(A_w/A_fc), with k = 0.3 when plastic rotation is utilized, 0.4 when the plastic "
    "moment resistance is utilized and 0.55 when the elastic moment resistance is utilized; for a girder curved "
    "in elevation with the compression flange on the concave face the limit is divided by "
    "√(1 + h_w·E/(3·r·f_yf)). Method cited; text not reproduced. Checked against the text of EN 1993-1-5:2006 "
    "(BS EN copy with the corrigendum) on 2026-12-18.",
)

FACTORS = {"plastic_rotation": 0.3, "plastic_moment": 0.4, "elastic_moment": 0.55}


def slenderness_limit(k: float, modulus: float, fyf: float, web_area: float, flange_area: float) -> float:
    """Right-hand side of expression (8.1)."""
    return k * modulus / fyf * math.sqrt(web_area / flange_area)


def _formula(v, ctx):
    hw, tw, fyf, modulus = v["web_depth"], v["web_thickness"], v["flange_yield_strength"], v["elastic_modulus"]
    k = FACTORS[v["resistance_utilized"]]
    web_area = hw * tw
    limit = slenderness_limit(k, modulus, fyf, web_area, v["compression_flange_area"])
    curvature = 1.0
    if v["radius"] is not None:
        curvature = math.sqrt(1.0 + hw * modulus / (3.0 * v["radius"] * 1e3 * fyf))
        limit /= curvature
    ratio = hw / tw
    if ratio > limit:
        ctx.warn(
            "flange_induced_buckling",
            f"h_w/t_w = {ratio:.1f} exceeds the limit {limit:.1f}: the compression flange can buckle into the "
            "web. Use a thicker web or a smaller compression flange.",
        )
    out = {
        "slenderness_limit": limit,
        "web_slenderness": ratio,
        "utilization": ratio / limit,
        "factor": k,
        "web_area": web_area,
        "curvature_factor": curvature,
    }
    if v["radius"] is None:
        # the limit depends on t_w through A_w: h_w/t ≤ K·√(h_w·t/A_fc) gives t ≥ (h_w·A_fc/K²)^(1/3)
        out["minimum_web_thickness"] = (hw * v["compression_flange_area"] / (k * modulus / fyf) ** 2) ** (1.0 / 3.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="EN 1993-1-5 flange induced buckling limit for a web",
        version="1.0.0",
        summary=(
            "Limit on the web depth-to-thickness ratio that keeps the compression flange of a plate girder "
            "from buckling into the web, EN 1993-1-5 section 8: h_w/t_w ≤ k·(E/f_yf)·√(A_w/A_fc), with k "
            "depending on how much of the bending resistance is used, and the reduced limit for a girder "
            "curved in elevation. Returns the limit, the ratio provided and the thinnest web that passes."
        ),
        keywords=(
            "flange induced buckling",
            "web slenderness limit plate girder",
            "EN 1993-1-5 section 8",
            "vertical buckling of compression flange",
            "maximum web depth to thickness",
            "翼缘诱发腹板屈曲",
            "腹板高厚比限值",
            "受压翼缘压入腹板",
            "欧标板梁腹板最小厚度",
        ),
        inputs=(
            Param("web_depth", "Depth of the web.", unit="mm", symbol="h_w", **_POS),
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param(
                "compression_flange_area",
                "Effective cross-section area of the compression flange.",
                unit="mm**2",
                symbol="A_fc",
                **_POS,
            ),
            Param(
                "flange_yield_strength", "Yield strength of the compression flange.", unit="MPa", symbol="f_yf", **_POS
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="the value of EN 1993-1-1 clause 3.2.6 for structural steel",
                **_POS,
            ),
            Param(
                "resistance_utilized",
                "What the design relies on: plastic rotation (k = 0.3), the plastic moment resistance "
                "(k = 0.4) or the elastic moment resistance (k = 0.55).",
                kind="choice",
                choices=("plastic_rotation", "plastic_moment", "elastic_moment"),
            ),
            Param(
                "radius",
                "Radius of curvature of the compression flange, for a girder curved in elevation with the "
                "compression flange on the concave face. Leave out for a straight girder.",
                unit="m",
                symbol="r",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("slenderness_limit", "Largest permitted h_w/t_w.", "1", "(h_w/t_w)_max"),
            Output("web_slenderness", "h_w/t_w provided.", "1", "h_w/t_w"),
            Output("utilization", "Ratio provided divided by the limit.", "1", "η"),
            Output(
                "minimum_web_thickness",
                "Thinnest web that meets the limit, for a straight girder.",
                "mm",
                "t_w,min",
            ),
            Output("factor", "Factor k.", "1", "k", intermediate=True),
            Output("web_area", "Cross-section area of the web.", "mm**2", "A_w", intermediate=True),
            Output("curvature_factor", "Divisor for a curved girder.", "1", "k_r", intermediate=True),
        ),
        formulas=(
            "(h_w/t_w)_max = k·(E/f_yf)·√(A_w/A_fc)/k_r",
            "A_w = h_w·t_w",
            "k_r = √(1 + h_w·E/(3·r·f_yf))",
            "t_w,min = (h_w·A_fc·(f_yf/(k·E))²)^(1/3)",
        ),
        assumptions=(
            "k = 0.3 when plastic rotation is utilized, 0.4 when the plastic moment resistance is utilized "
            "and 0.55 when the elastic moment resistance is utilized.",
            "k_r = 1 for a straight girder.",
            "The minimum thickness follows from the limit with A_w = h_w·t_w, since the limit itself grows "
            "with the web thickness; it is given for a straight girder only.",
        ),
        limitations=(
            "This is only the flange induced buckling criterion. Bending, shear buckling and transverse "
            "forces on the web are separate checks (G-5004, G-5101, G-5103).",
            "The National Annex may give further information on flange induced buckling.",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5101", "mechanical/G-5004", "mechanical/G-5401"),
        formula=_formula,
    )
)
