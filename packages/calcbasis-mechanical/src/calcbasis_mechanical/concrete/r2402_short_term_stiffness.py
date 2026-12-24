"""mechanical/R-2402 — Bending stiffness of a cracked beam under short-term load (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    BOTTOM_FLANGE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    TOP_FLANGE,
    flanges,
    gb50010,
    modulus_of_concrete,
    statics,
    strain_factor,
)

CALC_ID = "mechanical/R-2402"


def _formula(v, ctx):
    if v["effective_depth"] >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    b, h, h0, grade, area = v["width"], v["height"], v["effective_depth"], v["concrete"], v["tension_steel"]
    wide, thick, low_wide, low_thick = flanges(v, CALC_ID)
    modulus = STEEL[v["steel"]][2]
    ec = modulus_of_concrete(grade)
    zone = 0.5 * b * h + (low_wide - b) * low_thick
    ratio = max(area / zone, 0.01)
    stress = v["moment"] * 1e6 / (0.87 * h0 * area)
    uneven = strain_factor(grade, ratio, stress)
    gamma = (wide - b) * min(thick, 0.2 * h0) / (b * h0)
    share = modulus / ec * area / (b * h0)
    stiffness = modulus * area * h0**2 / (1.15 * uneven + 0.2 + 6.0 * share / (1.0 + 3.5 * gamma))
    pieces = ((b, h, h / 2.0), (wide - b, thick, h - thick / 2.0), (low_wide - b, low_thick, low_thick / 2.0))
    whole = sum(p * q for p, q, _ in pieces)
    centre = sum(p * q * y for p, q, y in pieces) / whole
    inertia = sum(p * q**3 / 12.0 + p * q * (y - centre) ** 2 for p, q, y in pieces)
    if stress > 400.0:
        ctx.warn(
            "steel_stress_high",
            "The steel stress is above 400 MPa under a service load. Check the strength of the section first.",
        )
    if stiffness > ec * inertia:
        ctx.warn(
            "above_uncracked",
            "The formula gives more than the uncracked section has. The moment is too small to crack the beam; use the uncracked stiffness.",
        )
    return {
        "stiffness": stiffness / 1e9,
        "uncracked_stiffness": ec * inertia / 1e9,
        "stiffness_share": 100.0 * stiffness / (ec * inertia),
        "steel_stress": stress,
        "strain_factor": uneven,
        "steel_ratio": 100.0 * area / (b * h0),
        "tension_ratio": 100.0 * ratio,
        "modulus_ratio": modulus / ec,
        "flange_factor": gamma,
        "concrete_modulus": ec,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bending stiffness of a cracked beam under short-term load (GB/T 50010)",
        version="1.0.0",
        summary="Short-term bending stiffness of a cracked reinforced concrete beam with a rectangular, T- or I-section, and its share of the uncracked stiffness, to GB/T 50010, 7.2.3.",
        keywords=(
            "stiffness",
            "cracked section",
            "short-term stiffness",
            "deflection",
            "tension stiffening",
            "短期刚度",
            "Bs",
            "挠度",
            "开裂截面刚度",
            "受弯构件刚度",
            "应变不均匀系数",
            "GB 50010",
        ),
        inputs=(
            positive("moment", "Largest moment under the quasi-permanent load.", "kN*m", "M_q"),
            positive("width", "Width of the beam, or of its web.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            positive("tension_steel", "Area of the tension bars.", "mm**2", "A_s"),
            CONCRETE_GRADE,
            BARS,
            *TOP_FLANGE,
            *BOTTOM_FLANGE,
        ),
        outputs=(
            Output("stiffness", "Short-term bending stiffness.", "kN*m**2", "B_s"),
            Output("uncracked_stiffness", "Stiffness of the whole concrete section, for comparison.", "kN*m**2", "B_0"),
            Output("stiffness_share", "Short-term stiffness over the uncracked stiffness.", "percent", "k_B"),
            Output("steel_stress", "Stress in the bars.", "MPa", "σ_sq"),
            Output("strain_factor", "Factor for the uneven steel strain between cracks.", "1", "ψ"),
            Output("steel_ratio", "Tension steel over b·h_0.", "percent", "ρ"),
            Output("tension_ratio", "Steel over the concrete in tension, at least 1 %.", "percent", "ρ_te"),
            Output("modulus_ratio", "Elastic modulus of steel over concrete.", "1", "α_E"),
            Output("flange_factor", "Area of the compressed flange over b·h_0.", "1", "γ'_f"),
            Output("concrete_modulus", "Elastic modulus of the concrete.", "MPa", "E_c"),
        ),
        formulas=(
            "B_s = E_s·A_s·h_0²/(1.15·ψ + 0.2 + 6·α_E·ρ/(1 + 3.5·γ'_f))",
            "σ_sq = M_q/(0.87·h_0·A_s)",
            "ψ = 1.1 − 0.65·f_tk/(ρ_te·σ_sq), 0.2 ≤ ψ ≤ 1",
            "ρ_te = A_s/A_te ≥ 0.01, A_te = 0.5·b·h + (b_f − b)·h_f",
            "α_E = E_s/E_c, ρ = A_s/(b·h_0)",
            "γ'_f = (b'_f − b)·h'_f/(b·h_0), h'_f ≤ 0.2·h_0",
            "B_0 = E_c·I of the concrete alone, k_B = B_s/B_0",
        ),
        assumptions=(
            "The beam is cracked at this section.",
            "The least value of 1 % for the steel in the tension zone is used here too, which gives a lower stiffness.",
        ),
        limitations=(
            SCOPE,
            "Creep and shrinkage are not in this value. Go on with R-2403.",
            "Reinforced concrete without prestress.",
            "The moment is the largest one in a part of the beam where it keeps its sign (7.2.1).",
        ),
        sources=(
            gb50010("7.2.1, 7.2.3, 7.1.2, 7.1.4 and Table 4.1.5", "Stiffness, steel stress and strain factor."),
            statics,
        ),
        related=(
            "mechanical/R-2403",
            "mechanical/R-2401",
            "mechanical/R-1409",
        ),
        formula=_formula,
    )
)
