"""mechanical/A-3602 — shear force together with torsion in aluminium sections (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, GAMMA_1, PROOF, bad, choice, en1999, load, outside, passes, positive

CALC_ID = "mechanical/A-3602"


def _formula(v, ctx):
    kind, strength = v["section"], v["proof_strength"] / v["gamma_m1"] / sqrt(3.0)
    twist, warp = v["torsion_shear"] / strength, v["warping_shear"] / strength
    if kind != "channel" and warp > 0.0:
        raise bad(
            "The shear stress from warping enters only for channels.", "Leave warping_shear out for this section."
        )
    if kind == "hollow":
        factor = 1.0 - twist
    else:
        factor = sqrt(max(0.0, 1.0 - twist / 1.25)) - warp
    if factor <= 0.0:
        raise outside(CALC_ID, "torsion alone uses up the shear strength.", "Use a thicker or a hollow section.")
    resistance = factor * v["shear_resistance"]
    use = v["shear"] / resistance
    passes(ctx, use, "The section")
    return {
        "utilization": use,
        "resistance": resistance,
        "torsion_factor": factor,
        "torsion_ratio": twist,
        "warping_ratio": warp,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear and torsion together in aluminium sections (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Shear resistance of I-sections, channels and hollow sections of aluminium that are twisted at "
            "the same time, by Eurocode 9."
        ),
        keywords=(
            "combined shear and torsion aluminium",
            "VT,Rd reduced shear resistance torsion aluminum",
            "shear force torsional moment EN 1999 6.2.7.3",
            "铝合金 剪扭 共同作用",
            "欧标 铝合金 受剪受扭 承载力",
        ),
        inputs=(
            choice("section", "Shape of the section.", "i_section", "channel", "hollow"),
            load("shear", "Design shear force.", "kN", "V_Ed"),
            positive("shear_resistance", "Shear resistance without torsion (A-3402).", "kN", "V_Rd"),
            load("torsion_shear", "Shear stress from uniform torsion.", "MPa", "τ_t"),
            load(
                "warping_shear",
                "Shear stress from warping, channels only.",
                "MPa",
                "τ_w",
                default=0.0,
                default_reason="No warping shear.",
            ),
            PROOF,
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("resistance", "Shear resistance with torsion.", "kN", "V_T,Rd"),
            Output("torsion_factor", "Factor for the torsion.", "1", "k_T"),
            Output("torsion_ratio", "Torsion stress over shear strength.", "1", "r_t", intermediate=True),
            Output("warping_ratio", "Warping shear stress over shear strength.", "1", "r_w", intermediate=True),
        ),
        formulas=(
            "r_t = √3·τ_t/(f_o/γ_M1), r_w = √3·τ_w/(f_o/γ_M1)",
            "I-section: k_T = √(1 − r_t/1.25)",
            "channel: k_T = √(1 − r_t/1.25) − r_w",
            "hollow: k_T = 1 − r_t",
            "V_T,Rd = k_T·V_Rd, U = V_Ed/V_T,Rd",
        ),
        assumptions=("The section keeps its shape.",),
        limitations=(
            EN_NOTE,
            "Use the reduced value also for bending with shear (A-3403).",
            "With a shear force through the shear centre there is no torsion from that load.",
        ),
        sources=(en1999("6.2.7.3", "Combined shear force and torsional moment."),),
        related=(
            "mechanical/A-3601",
            "mechanical/A-3402",
            "mechanical/A-3403",
        ),
        formula=_formula,
    )
)
