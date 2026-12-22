"""mechanical/M-1113 — equivalent stress and safety factor by the classical strength theories."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..vessels.v7103_equivalent_stress import principal_stresses
from ._contact import positive

CALC_ID = "mechanical/M-1113"

THEORIES = Source(
    title="Strength theories of the mechanics of materials: largest normal stress, largest strain, largest shear "
    "stress, distortion energy and Mohr",
    license_status="public_domain",
    note="Rankine, Saint-Venant, Tresca (Guest), von Mises (Huber, Hencky) and Mohr with a straight envelope between "
    "the tension and compression tests (Coulomb-Mohr). Each turns a stress state into the uniaxial tension that is "
    "equally dangerous.",
)


def _formula(v, ctx):
    nu = v["poisson_ratio"]
    parts = [v[f"stress_{a}"] for a in "xyz"] + [v[f"shear_{a}"] for a in ("xy", "yz", "zx")]
    if not any(parts):
        raise CalcError("invalid_value", f"{CALC_ID}: all stresses are zero.", hint="Give at least one stress.")
    s1, s2, s3 = principal_stresses(*parts)
    tresca = s1 - s3
    mises = math.sqrt(0.5 * ((s1 - s2) ** 2 + (s2 - s3) ** 2 + (s3 - s1) ** 2))
    out = {
        "von_mises_stress": mises,
        "tresca_stress": tresca,
        "rankine_stress": s1,
        "max_strain_stress": s1 - nu * (s2 + s3),
        "principal_stress_1": s1,
        "principal_stress_2": s2,
        "principal_stress_3": s3,
    }
    yielding = v["yield_strength"]
    if yielding is not None:
        if mises > 0.0:
            out["safety_von_mises"] = yielding / mises
            out["safety_tresca"] = yielding / tresca
        if mises > yielding:
            ctx.warn("yielding", f"The von Mises stress {mises:.4g} MPa is above the yield strength {yielding:g} MPa.")
    tension, compression = v["tensile_strength"], v["compressive_strength"]
    if compression is not None and tension is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: compressive_strength is given without tensile_strength.",
            hint="Give both strengths for the Mohr theory of brittle materials.",
        )
    if tension is not None:
        if compression is None:
            compression = tension
        # with all principal stresses of one sign only the larger one counts
        mohr = max(s1, 0.0) - tension / compression * min(s3, 0.0)
        out["mohr_stress"] = mohr
        out["safety_mohr"] = tension / mohr
        if s1 > 0.0:
            out["safety_rankine"] = tension / s1
        if mohr > tension:
            ctx.warn("fracture", f"The Mohr stress {mohr:.4g} MPa is above the tensile strength {tension:g} MPa.")
    return out


def _stress(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, default=0.0, default_reason="no such stress")


register(
    Calculation(
        id=CALC_ID,
        name="Strength theories: equivalent stress and safety factor",
        version="1.0.0",
        summary=(
            "Equivalent stress of any stress state by the largest normal stress, largest strain, Tresca, von Mises and "
            "Mohr theories side by side, with the safety factor against yielding of a ductile or fracture of a "
            "brittle part."
        ),
        keywords=(
            "strength theory",
            "failure theory",
            "equivalent stress",
            "von Mises",
            "Tresca",
            "Coulomb Mohr",
            "Rankine",
            "brittle material",
            "safety factor",
            "强度理论",
            "第一强度理论",
            "第二强度理论",
            "第三强度理论",
            "第四强度理论",
            "莫尔强度理论",
            "当量应力",
            "脆性材料",
            "安全系数",
        ),
        inputs=(
            _stress("stress_x", "Normal stress in x, tension positive.", "σ_x"),
            _stress("stress_y", "Normal stress in y, tension positive.", "σ_y"),
            _stress("stress_z", "Normal stress in z, tension positive.", "σ_z"),
            _stress("shear_xy", "Shear stress in the xy plane.", "τ_xy"),
            _stress("shear_yz", "Shear stress in the yz plane.", "τ_yz"),
            _stress("shear_zx", "Shear stress in the zx plane.", "τ_zx"),
            positive(
                "yield_strength", "Yield strength of a ductile material (optional).", "MPa", "R_e", required=False
            ),
            positive(
                "tensile_strength", "Tensile strength of a brittle material (optional).", "MPa", "R_m", required=False
            ),
            positive(
                "compressive_strength",
                "Compressive strength of a brittle material as a positive number (optional; taken equal to the tensile "
                "strength if left out).",
                "MPa",
                "R_c",
                required=False,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio, for the largest strain theory.",
                symbol="ν",
                default=0.3,
                default_reason="steel; about 0.25 for grey cast iron",
                hard_min=0.0,
                hard_max=0.5,
                range_reason="Poisson's ratio of solids lies between 0 and 0.5",
            ),
        ),
        outputs=(
            Output("von_mises_stress", "Distortion energy theory (fourth theory).", "MPa", "σ_e4"),
            Output("tresca_stress", "Largest shear stress theory (third theory).", "MPa", "σ_e3"),
            Output("rankine_stress", "Largest normal stress theory (first theory).", "MPa", "σ_e1"),
            Output("max_strain_stress", "Largest strain theory (second theory).", "MPa", "σ_e2"),
            Output("mohr_stress", "Mohr theory.", "MPa", "σ_eM"),
            Output("safety_von_mises", "Safety against yielding, von Mises.", "1", "S_4"),
            Output("safety_tresca", "Safety against yielding, Tresca.", "1", "S_3"),
            Output("safety_mohr", "Safety against fracture, Mohr.", "1", "S_M"),
            Output("safety_rankine", "Safety against fracture, largest normal stress.", "1", "S_1"),
            Output("principal_stress_1", "Largest principal stress.", "MPa", "σ_1"),
            Output("principal_stress_2", "Middle principal stress.", "MPa", "σ_2"),
            Output("principal_stress_3", "Smallest principal stress.", "MPa", "σ_3"),
        ),
        formulas=(
            "σ_1 ≥ σ_2 ≥ σ_3: eigenvalues of the stress tensor",
            "σ_e1 = σ_1, σ_e2 = σ_1 − ν·(σ_2 + σ_3)",
            "σ_e3 = σ_1 − σ_3",
            "σ_e4 = √{[(σ_1 − σ_2)² + (σ_2 − σ_3)² + (σ_3 − σ_1)²]/2}",
            "σ_eM = max(σ_1, 0) − (R_m/R_c)·min(σ_3, 0)",
            "S_4 = R_e/σ_e4, S_3 = R_e/σ_e3, S_M = R_m/σ_eM, S_1 = R_m/σ_1",
        ),
        assumptions=(
            "Isotropic material; the six stresses act at the same point and time.",
            "The Mohr envelope is the straight line between the tension and the compression test.",
        ),
        limitations=(
            "Von Mises and Tresca are for ductile, Mohr and the largest normal stress for brittle materials. The "
            "largest strain theory is given for comparison only.",
            "Under tension in all three directions a ductile material can break without yielding first.",
            "Stress peaks at notches and fatigue need their own check, see mechanical/M-1303.",
        ),
        sources=(THEORIES,),
        related=("mechanical/V-7103", "mechanical/M-2006", "mechanical/M-1303"),
        formula=_formula,
    )
)
