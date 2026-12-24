"""mechanical/A-9101 — effective thickness of parts of aluminium sheeting (EN 1999-1-4)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, GAMMA_1, PROOF, YOUNG, bad, choice, need, outside, positive
from ._sheet_shell import SHEET_NOTE, en1999_4

CALC_ID = "mechanical/A-9101"


def _rho(slenderness):
    """(5.2)"""
    return 1.0 if slenderness <= 0.517 else 0.90 * (1.0 - 0.22 / slenderness) / slenderness


def _formula(v, ctx):
    width, t, proof, ratio = v["flat_width"], v["thickness"], v["proof_strength"], v["stress_ratio"]
    share = 1.0
    if v["stress"] is not None:
        share = v["stress"] * v["gamma_m1"] / proof
        if share > 1.0 + EPS:
            raise outside(
                CALC_ID, "the stress is above the design strength.", "Leave the stress out or use a thicker sheet."
            )
    if ratio >= 1.0 - EPS:
        factor = 4.0
    elif ratio >= 0.0:
        factor = 8.2 / (1.05 + ratio)
    elif ratio >= -1.0:
        factor = 7.81 - 6.26 * ratio + 9.78 * ratio**2
    else:
        factor = 5.98 * (1.0 - ratio) ** 2
    slender = 1.052 * width / t * sqrt(proof / (YOUNG * factor))
    reduced = _rho(slender * sqrt(share))
    out = {"buckling_factor": factor, "slenderness": slender, "reduction": reduced, "effective_thickness": reduced * t}
    count = int(v["stiffeners"])
    if not count:
        out["effective_area"] = width * t * reduced
        out["gross_area"] = width * t
        return out
    if ratio < 1.0 - EPS or v["stress"] is not None:
        raise bad(
            "Flanges with stiffeners are covered for even compression at the design strength.",
            "Set stress_ratio to 1 and leave out the stress.",
        )
    around, inertia = need(v, "stiffener_perimeter", "A stiffener"), need(v, "stiffener_inertia", "A stiffener")
    slant = v["web_slant_height"]
    if count == 1:
        inner, inner_t = width, reduced * t
        spread = 4.0 * width**2 * (2.0 * width + 3.0 * around)
        wave = 3.07 * (inertia * width**2 * (2.0 * width + 3.0 * around) / t**3) ** 0.25
        whole_ = 2.0 * width + around
        hold = sqrt((slant + 2.0 * whole_) / (slant + 0.5 * whole_)) if slant else 1.0
    else:
        inner = need(v, "middle_width", "Two stiffeners")
        inner_t = _rho(1.052 * inner / t * sqrt(proof / (4.0 * YOUNG))) * t
        whole_ = 2.0 * width + inner + 2.0 * around
        near = width + 0.5 * need(v, "stiffener_width", "Two stiffeners")
        rest = 3.0 * whole_ - 4.0 * near
        spread = 8.0 * near**2 * rest
        wave = 3.65 * (inertia * near**2 * rest / t**3) ** 0.25
        hold = (
            sqrt((2.0 * whole_ + slant) * rest / (near * (4.0 * whole_ - 6.0 * near) + slant * rest)) if slant else 1.0
        )
    if slant and wave < 2.0 * slant:
        x = wave / slant
        hold -= (hold - 1.0) * (2.0 * x - x * x)
    area = 0.5 * width * reduced * t + t * around + 0.5 * inner * inner_t
    critical = 4.2 * hold * YOUNG / area * sqrt(inertia * t**3 / spread)
    slender_s = sqrt(proof / critical)
    drop = 1.0 if slender_s <= 0.25 else 1.155 - 0.62 * slender_s if slender_s < 1.04 else 0.53 / slender_s
    out.update(
        restraint_factor=hold,
        stiffener_area=area,
        critical_stress=critical,
        stiffener_slenderness=slender_s,
        distortion_factor=drop,
    )
    out["reduced_thickness"] = drop * reduced * t
    out["effective_area"] = width * reduced * t + count * drop * area
    out["gross_area"] = t * (2.0 * width + count * around + (inner if count == 2 else 0.0))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective thickness of aluminium sheeting (EN 1999-1-4)",
        version="1.0.0",
        summary=(
            "Effective thickness of a flat part of cold-formed aluminium sheeting that buckles locally, and "
            "of a flange with one or two folded stiffeners, by Eurocode 9 part 1-4."
        ),
        keywords=(
            "effective thickness aluminium trapezoidal sheeting",
            "local buckling aluminum roof sheet flange",
            "intermediate stiffener distortional buckling EN 1999-1-4 5.5",
            "欧标 铝压型板 有效厚度",
            "EN 1999-1-4 中间加劲肋 畸变屈曲",
        ),
        inputs=(
            positive(
                "flat_width",
                (
                    "Flat width of the part between folds, along the slope for a web. With stiffeners: from the web "
                    "to the first stiffener."
                ),
                "mm",
                "b_p",
            ),
            positive("thickness", "Thickness of the sheet.", "mm", "t"),
            PROOF,
            Param(
                "stress_ratio",
                "Stress at the other edge over the largest compression; tension is negative.",
                unit="1",
                symbol="ψ",
                hard_min=-3.0,
                hard_max=1.0,
                default=1.0,
                default_reason="Even compression, as in a flange.",
            ),
            positive(
                "stress",
                "Largest compression in the part, if it stays below the design strength.",
                "MPa",
                "σ_com",
                required=False,
            ),
            GAMMA_1,
            choice(
                "stiffeners",
                "Folded stiffeners in the flange, equal and placed evenly about its middle.",
                "0",
                "1",
                "2",
                default="0",
                default_reason="A plain flat part.",
            ),
            positive(
                "stiffener_perimeter", "Width of one stiffener measured around its folds.", "mm", "b_s", required=False
            ),
            positive("stiffener_width", "Width of one stiffener in plan.", "mm", "b_r", required=False),
            positive(
                "stiffener_inertia",
                ("Second moment of area of one stiffener with 12·t of sheet at each side, about its own axis."),
                "mm**4",
                "I_s",
                required=False,
            ),
            positive("middle_width", "Flat width between two stiffeners.", "mm", "b_p2", required=False),
            positive(
                "web_slant_height",
                "Height of the web along its slope. Without it the web gives no hold, which is safe.",
                "mm",
                "s_w",
                required=False,
            ),
        ),
        outputs=(
            Output("effective_thickness", "Effective thickness of the part.", "mm", "t_eff"),
            Output(
                "reduced_thickness",
                "Thickness to use for the sheet beside the stiffener that counts with it.",
                "mm",
                "t_red",
            ),
            Output("effective_area", "Effective area of the part or of the whole flange.", "mm**2", "A_eff"),
            Output("gross_area", "Full area of the same part.", "mm**2", "A_g"),
            Output("distortion_factor", "Factor on a stiffener that gives way.", "1", "χ_d"),
            Output("critical_stress", "Elastic critical stress of a stiffener.", "MPa", "σ_cr,s"),
            Output("reduction", "Factor on the thickness.", "1", "ρ", intermediate=True),
            Output("slenderness", "Slenderness of the flat part.", "1", "λ_p", intermediate=True),
            Output("buckling_factor", "Buckling factor of the flat part.", "1", "k_σ", intermediate=True),
            Output(
                "stiffener_area", "Area of a stiffener with the sheet beside it.", "mm**2", "A_s", intermediate=True
            ),
            Output("stiffener_slenderness", "Slenderness of the stiffener.", "1", "λ_s", intermediate=True),
            Output("restraint_factor", "Hold of the webs on the flange.", "1", "κ_w", intermediate=True),
        ),
        formulas=(
            "λ_p = 1.052·(b_p/t)·√(f_o/(E·k_σ)); below the design strength times √(σ_com·γ_M1/f_o)",
            "ρ = 1 if λ_p ≤ 0.517, otherwise 0.90·(1 − 0.22/λ_p)/λ_p; t_eff = ρ·t",
            "k_σ = 4, 8.2/(1.05 + ψ), 7.81 − 6.26·ψ + 9.78·ψ² or 5.98·(1 − ψ)²",
            "A_s = t_eff·b_p/2 + t·b_s + t_eff,2·b_p2/2",
            "σ_cr,s = 4.2·κ_w·E/A_s·√(I_s·t³/(4·b_p²·(2·b_p + 3·b_s))) for one stiffener",
            "χ_d = 1, 1.155 − 0.62·λ_s or 0.53/λ_s, λ_s = √(f_o/σ_cr,s)",
        ),
        assumptions=(
            "Both edges of the flat part are held by folds.",
            "The stiffener is not refined by iteration, which is on the safe side.",
        ),
        limitations=(
            SHEET_NOTE,
            "Parts with a free edge and stiffeners in webs are not covered.",
            (
                "Flat parts under uneven stress need the neutral axis of the effective section, so repeat with "
                "the new stress ratio."
            ),
            "Rounded corners: measure the flat width between the mid-points of the corners.",
        ),
        sources=(
            en1999_4(
                "5.5.2, 5.5.3 and 5.5.4.2, tables 5.2 to 5.4",
                "Effective thickness of plane parts and of stiffened flanges.",
            ),
        ),
        related=(
            "mechanical/A-9102",
            "mechanical/A-9109",
            "mechanical/A-9001",
            "mechanical/A-9110",
        ),
        formula=_formula,
    )
)
