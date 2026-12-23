"""mechanical/M-1209 — stress gradient and support factor at a notch (Siebel and Stieler; DIN 743 and FKM guideline)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._notch_factors import FAMILIES, FAMILY, FKM, LECTURE, RULE, choice, din_support, fkm_support
from ._strength import need, optional

CALC_ID = "mechanical/M-1209"
FLAT = ("plate_groove", "plate_shoulder", "plate_hole")
NOTCHES = ("shaft_groove", "shaft_shoulder", *FLAT, "given_gradient")


def related_gradient(v) -> tuple[float, float | None]:
    """Stress gradient over peak stress in 1/mm, and the depth term φ."""
    notch, r = v["notch"], v["notch_radius"]
    if notch == "given_gradient":
        need(CALC_ID, v, "a given gradient", "stress_gradient")
        return v["stress_gradient"], None
    need(CALC_ID, v, f"the notch {notch}", "notch_radius")
    if notch == "plate_hole":
        return 2.3 / r, None
    shoulder = notch.endswith("shoulder")
    if v["loading"] == "torsion":
        # DIN 743 and the FKM guideline give the same values
        return (1.15 if shoulder else 1.0) / r, None
    need(CALC_ID, v, f"the notch {notch}", "small_diameter", "large_diameter")
    d, big = v["small_diameter"], v["large_diameter"]
    if big <= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the larger size {big:g} mm is not above the size {d:g} mm at the notch.",
            hint="small_diameter is the size at the notch, large_diameter the size beside it.",
        )
    deep = (big - d) / 2.0
    phi = 1.0 / (4.0 * math.sqrt(deep / r) + 2.0) if deep / d <= 0.25 * (1.0 + 1e-12) else 0.0
    return (2.3 if shoulder else 2.0) / r * (1.0 + phi), phi


def _formula(v, ctx):
    fkm, twist = v["rule"] == "fkm", v["loading"] == "torsion"
    if v["notch"] in FLAT:
        if not fkm:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: DIN 743 is for shafts, not for the notch {v['notch']}.",
                hint="Choose rule fkm for flat bars.",
            )
        if twist:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a flat bar in torsion is not covered.",
                hint="Give the stress gradient with notch given_gradient.",
            )
    slope, phi = related_gradient(v)
    out = {"gradient": slope}
    if phi is not None:
        out["depth_term"] = phi
    if fkm:
        need(CALC_ID, v, "the FKM guideline", "tensile_strength")
        if slope > 100.0 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the stress gradient {slope:.3g} 1/mm is above 100 1/mm.",
                hint="So sharp a notch is better treated as a crack.",
            )
        strength = v["tensile_strength"] * (FAMILIES[v["material"]][0] if twist else 1.0)
        n = fkm_support(slope, strength, v["material"])
    else:
        hard = v["surface"] == "hard"
        if not hard:
            need(CALC_ID, v, "DIN 743 without a hard layer", "yield_strength")
        n = din_support(slope, v["yield_strength"] or 0.0, hard)
    out["support_factor"] = n
    if v["stress_concentration"] is not None:
        out["fatigue_factor"] = max(v["stress_concentration"] / n, 1.0)
        out["sensitivity"] = (
            (out["fatigue_factor"] - 1.0) / (v["stress_concentration"] - 1.0)
            if v["stress_concentration"] > 1.0
            else 0.0
        )
        if v["stress_concentration"] < n:
            ctx.warn(
                "no_notch_effect", "The support takes up the whole stress peak; the fatigue notch factor is set to 1."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stress gradient and support factor at a notch",
        version="1.0.0",
        summary="Related stress gradient at a groove, shoulder or hole and the support factor that turns the stress concentration "
        "factor into the fatigue notch factor, by DIN 743 or by the FKM guideline.",
        keywords=(
            "support factor",
            "support number n",
            "stress gradient",
            "Siebel Stieler",
            "Stützzahl",
            "fatigue notch factor from Kt",
            "relative stress gradient",
            "DIN 743 support",
            "应力梯度",
            "支撑系数",
            "支撑数",
            "疲劳缺口系数",
            "相对应力梯度",
        ),
        inputs=(
            RULE,
            choice(
                "notch",
                "Notch: groove or shoulder in a round shaft or in a flat bar, a hole in a flat bar, or a given gradient.",
                NOTCHES,
            ),
            choice(
                "loading",
                "tension_bending for normal stress, torsion for shear stress.",
                ("tension_bending", "torsion"),
                "tension_bending",
                "most notches are bent",
            ),
            optional("notch_radius", "Radius of the notch or of the hole.", "mm", "r"),
            optional("small_diameter", "Diameter or width at the notch.", "mm", "d"),
            optional("large_diameter", "Diameter or width beside the notch.", "mm", "D"),
            positive("stress_gradient", "Gradient over peak stress, for given_gradient.", "1/mm", "G", required=False),
            optional("yield_strength", "Yield strength of the part, for DIN 743.", "MPa", "R_e"),
            choice(
                "surface",
                "hard: nitrided, case hardened or induction hardened at the notch, for DIN 743.",
                ("soft", "hard"),
                "soft",
                "no hard layer",
            ),
            optional("tensile_strength", "Tensile strength of the part, for the FKM guideline.", "MPa", "R_m"),
            FAMILY,
            Param(
                "stress_concentration",
                "Stress concentration factor of the notch, for the fatigue notch factor.",
                symbol="K_t",
                required=False,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("support_factor", "Support factor.", "1", "n"),
            Output("gradient", "Gradient over peak stress.", "1/mm", "G'"),
            Output("fatigue_factor", "Fatigue notch factor, at least 1.", "1", "K_f"),
            Output("sensitivity", "Notch sensitivity (K_f − 1)/(K_t − 1).", "1", "q"),
            Output("depth_term", "Correction for shallow notches.", "1", "φ", intermediate=True),
        ),
        formulas=(
            "groove: G' = 2·(1 + φ)/r, shoulder: G' = 2.3·(1 + φ)/r, hole: G' = 2.3/r",
            "torsion: groove G' = 1/r, shoulder G' = 1.15/r",
            "φ = 1/(4·√(t/r) + 2) for t ≤ d/4, otherwise 0; t = (D − d)/2",
            "DIN 743: n = 1 + √G'·10^−(0.33 + R_e/712); hard layer: n = 1 + √G'·10^−0.7",
            "FKM: n = 1 + G'^k·10^−(a_G + R/b_G); k = 1/2 up to 1/mm, 1/4 above; R = R_m or f_τ·R_m",
            "FKM, G' ≤ 0.1/mm: n = 1 + G'·10^−(a_G − 0.5 + R/b_G)",
            "K_f = max(K_t/n, 1), q = (K_f − 1)/(K_t − 1)",
        ),
        assumptions=(
            "The strengths belong to the real part, after the size factor (mechanical/M-1109).",
            "G' in 1/mm; the constants hold for this unit.",
        ),
        limitations=(
            "Not for keyways, press fits and splines, whose fatigue notch factors come from tests.",
            "In bending the FKM guideline also counts the gradient of the section itself, 2/d; it is not in this result.",
            "DIN 743 is for steel; choose fkm for cast iron and aluminium.",
        ),
        sources=(LECTURE, FKM),
        related=("mechanical/M-1208", "mechanical/M-1201", "mechanical/M-1202"),
        formula=_formula,
    )
)
