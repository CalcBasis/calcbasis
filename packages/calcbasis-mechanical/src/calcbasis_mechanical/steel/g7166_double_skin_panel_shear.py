"""mechanical/G-7166 — shear in the flats of the bottom panel of a double-skinned roof or wall, AISI S310-20 D1.7."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_deck import s310
from ._aisi_s100 import E_STEEL, available, basis_param, s100
from .g7115_aisi_web_shear import buckling_coefficient, nominal_shear

CALC_ID = "mechanical/G-7166"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    width, t = v["flat_width"], v["thickness"]
    ratio = width / t
    if ratio > 500.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the flat has w/t = {ratio:.0f}, above 500 of AISI S100 table B4.1-1. No result is returned.",
            hint="Use a thicker panel, or a panel with narrower flats or stiffeners.",
        )
    yield_shear = 0.6 * v["yield_strength"]
    critical = math.pi**2 * E_STEEL * buckling_coefficient(None) / (12.0 * (1.0 - 0.3**2) * ratio**2)
    nominal = nominal_shear(yield_shear, critical, False) * t
    flat = available(nominal, v["design_basis"], (0.95, 1.60, 0.80))
    governing = min(flat, v["diaphragm_strength"])
    out = {
        "available_strength": governing,
        "flat_strength": flat,
        "nominal_flat_strength": nominal,
        "diaphragm_ratio": v["diaphragm_strength"] / flat,
        "yield_stress_shear": yield_shear,
        "critical_stress": critical,
    }
    if flat < v["diaphragm_strength"]:
        ctx.warn("flat_governs", "Shear in the flat of the bottom panel governs, not the diaphragm strength.")
    if v["shear"] is not None:
        out["utilisation"] = v["shear"] / governing
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The shear per length is above the available strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Double-skinned roof or wall panel: diaphragm shear with the flats of the bottom panel (AISI S310)",
        version="1.0.0",
        summary=(
            "Available diaphragm shear of a double-skinned roof or wall whose bottom panel is fixed to the supports, limited "
            "by shear yielding or buckling of the flat between the webs."
        ),
        keywords=(
            "double skin roof diaphragm shear",
            "liner panel diaphragm sub-purlin",
            "bottom panel flat shear buckling",
            "AISI S310 D1.7 double-skinned panels",
            "双层压型钢板 屋面 内板 抗剪",
            "双层墙板 衬板 横隔板 蒙皮 剪切屈曲",
            "夹层屋面 底板 剪力 AISI S310",
        ),
        inputs=(
            basis_param(),
            Param(
                "diaphragm_strength",
                "Available shear strength per length of the bottom panel alone, from mechanical/G-7131. Its λ may be taken as 1 here.",
                unit="kN/m",
                symbol="S_a",
                **_POS,
            ),
            Param("flat_width", "Flat width of the bottom panel between webs.", unit="mm", symbol="w", **_POS),
            Param("thickness", "Base steel thickness of the bottom panel.", unit="mm", symbol="t", **_POS),
            Param(
                "yield_strength",
                "Yield strength of the bottom panel for design.",
                unit="MPa",
                symbol="F_y",
                hard_min=165.0,
                hard_max=552.0,
            ),
            Param(
                "shear", "Shear per length, for the utilisation.", unit="kN/m", symbol="v", required=False, hard_min=0.0
            ),
        ),
        outputs=(
            Output("available_strength", "Available diaphragm shear strength, the smaller value.", "kN/m", "S"),
            Output("flat_strength", "Available shear strength of the flat.", "kN/m", "S_w"),
            Output("nominal_flat_strength", "Nominal shear strength of the flat.", "kN/m", "S_nw"),
            Output("diaphragm_ratio", "Diaphragm strength over the strength of the flat.", "1", "r"),
            Output("utilisation", "Shear over the available strength.", "1", "η"),
            Output("yield_stress_shear", "Shear yield stress.", "MPa", "τ_y", intermediate=True),
            Output("critical_stress", "Shear buckling stress of the flat.", "MPa", "τ_cr", intermediate=True),
        ),
        formulas=(
            "S = min(S_a, S_w)",
            "S_w = 0.95·S_nw (LRFD), 0.80·S_nw (LSD), S_nw/1.60 (ASD)",
            "S_nw = t·τ_y (λ ≤ 0.815), 0.815·t·√(τ_cr·τ_y) (λ ≤ 1.227), t·τ_cr (λ > 1.227)",
            "τ_y = 0.6·F_y, τ_cr = 5.34·π²·E/(12·(1 − μ²)·(w/t)²), λ = √(τ_y/τ_cr)",
        ),
        assumptions=(
            "E = 203 000 MPa, μ = 0.3. The flat is long, without cross stiffeners.",
            "The bottom panel is fixed to the supports, and sub-purlins on it carry the top panel. The top panel adds nothing.",
        ),
        limitations=(
            "Flat without holes.",
            "The strength of the top panel counts only with an end closure and with tests.",
        ),
        sources=(s310("D1.7"), s100("G2.1, G2.3")),
        related=("mechanical/G-7131", "mechanical/G-7115", "mechanical/G-7165"),
        formula=_formula,
    )
)
