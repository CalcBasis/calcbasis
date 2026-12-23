"""mechanical/A-9005 — T-shaped clip of standing seam aluminium roofs (GB 50429-2007)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._gb50429 import (
    COLUMN,
    EPS,
    GB_NOTE,
    HARDENING,
    PROOF,
    STRENGTH,
    YOUNG,
    bad,
    check_strength,
    choice,
    gb50429,
    load,
    passes,
    perry,
    positive,
)

CALC_ID = "mechanical/A-9005"


def _formula(v, ctx):
    check_strength(v, CALC_ID)
    thin, thick, length = v["least_thickness"], v["largest_thickness"], v["clip_length"]
    if thin > thick * (1.0 + EPS):
        raise bad("least_thickness is above largest_thickness.", "Swap the two values.")
    force, strength = v["reaction"] * 1.0e3, v["design_strength"]
    mean = (thin + thick) / 2.0
    free = v["length_factor"] * v["clip_height"]
    slenderness = free * sqrt(12.0) / mean
    factor = perry(slenderness / pi * sqrt(v["proof_strength"] / YOUNG), *COLUMN[v["hardening"]])
    by_strength = thin * length * strength / 1.0e3
    out = {
        "strength_resistance": by_strength,
        "stress": force / (thin * length),
        "strength_utilization": v["reaction"] / by_strength,
    }
    use = out["strength_utilization"]
    if v["direction"] == "pressure":
        by_buckling = factor * mean * length * strength / 1.0e3
        out |= {
            "buckling_resistance": by_buckling,
            "buckling_utilization": v["reaction"] / by_buckling,
            "column_factor": factor,
            "slenderness": slenderness,
            "effective_length": free,
            "mean_thickness": mean,
        }
        use = max(use, out["buckling_utilization"])
    passes(ctx, use, "The clip")
    return {"utilization": use, **out}


register(
    Calculation(
        id=CALC_ID,
        name="T-shaped clip of standing seam roofs (GB 50429)",
        version="1.0.0",
        summary=(
            "Strength and buckling of the T-shaped aluminium clip that holds a standing seam roof panel, for pressure "
            "and for wind that lifts, by GB 50429-2007."
        ),
        keywords=(
            "standing seam clip strength",
            "aluminum halter roof clip buckling",
            "T clip aluminium roof",
            "铝合金屋面 T形支托 强度 稳定",
            "直立锁边 T码 承载力",
            "铝合金支座 固定座",
        ),
        inputs=(
            choice("direction", "Pressure on the roof, or lift by wind.", "pressure", "lift"),
            load("reaction", "Force on the clip.", "kN", "R"),
            positive("least_thickness", "Least thickness of the web of the clip.", "mm", "t_1"),
            positive("largest_thickness", "Largest thickness of the web of the clip.", "mm", "t_2"),
            positive("clip_height", "Height of the clip.", "mm", "H"),
            positive("clip_length", "Length of the clip along the seam.", "mm", "L_s"),
            positive(
                "length_factor",
                "Factor for the buckling length, from tests.",
                "1",
                "μ",
                default=1.0,
                default_reason="Value of the code without tests. Theory gives 0.7 to 2.0, depending on the panel.",
            ),
            HARDENING,
            PROOF,
            STRENGTH,
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("strength_resistance", "Resistance of the thinnest section.", "kN", "R_s"),
            Output("buckling_resistance", "Buckling resistance under pressure.", "kN", "R_b"),
            Output("stress", "Stress in the thinnest section.", "MPa", "σ"),
            Output("strength_utilization", "Utilization in strength.", "1", "U_s"),
            Output("buckling_utilization", "Utilization in buckling.", "1", "U_b"),
            Output("column_factor", "Column factor.", "1", "φ", intermediate=True),
            Output("slenderness", "Slenderness of the web.", "1", "λ", intermediate=True),
            Output("effective_length", "Buckling length.", "mm", "l_0", intermediate=True),
            Output("mean_thickness", "Mean thickness of the web.", "mm", "t_m", intermediate=True),
        ),
        formulas=(
            "σ = R/(t_1·L_s) ≤ f, R_s = t_1·L_s·f",
            "t_m = (t_1 + t_2)/2, l_0 = μ·H, λ = l_0·√(12)/t_m",
            "R_b = φ·t_m·L_s·f, φ from λ and f_02 as in A-2101",
            "U = max(R/R_s, R/R_b); lift: R/R_s only",
        ),
        assumptions=("The web is a strip of even thickness that buckles sideways. E = 70000 MPa.",),
        limitations=(
            GB_NOTE,
            "The grip of the seam on the head of the clip and the screws at its foot need their own check, often a test.",
            "The thinner the panel, the less it holds the head of the clip sideways: take a larger length factor.",
        ),
        sources=(gb50429("11.2.3, 11.3.3 and 11.3.4, with commentary", "Strength and stability of the clip."),),
        related=("mechanical/A-9002", "mechanical/A-9004", "mechanical/A-2101"),
        formula=_formula,
    )
)
