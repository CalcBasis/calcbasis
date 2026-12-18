"""mechanical/G-3406 — plastic shear resistance of a cross-section, EN 1993-1-1 clause 6.2.6."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3406"

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.6 (2005 edition)",
    note="V_pl,Rd = A_v·(f_y/√3)/γ_M0 with the shear area A_v of the section; for rolled I and H sections loaded parallel to the web A_v = A − 2·b·t_f + (t_w + 2·r)·t_f, not less than η·h_w·t_w. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def plastic_shear(av: float, fy: float, gamma: float) -> float:
    """V_pl,Rd in kN from A_v in mm² and f_y in MPa."""
    return av * fy / math.sqrt(3.0) / gamma / 1000.0


def _formula(v, ctx):
    resistance = plastic_shear(v["shear_area"], v["yield_strength"], v["gamma_m0"])
    out = {"shear_resistance": resistance}
    if v["design_shear"] is not None:
        out["utilization"] = v["design_shear"] / resistance
        if out["utilization"] > 1.0:
            ctx.warn("resistance_exceeded", f"The design shear is {out['utilization']:.2f} times the shear resistance.")
        elif out["utilization"] > 0.5:
            ctx.warn(
                "high_shear",
                "The design shear is above half the plastic shear resistance: the bending resistance must be "
                "reduced for shear (clause 6.2.8).",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Plastic shear resistance V_pl,Rd (EN 1993-1-1)",
        version="1.0.0",
        summary=(
            "Design plastic shear resistance of a steel cross-section by EN 1993-1-1 clause 6.2.6: "
            "V_pl,Rd = A_v·(f_y/√3)/γ_M0, with the shear area A_v from the section tables or from the rules of "
            "the clause. With the design shear it also flags when the shear is above half the resistance, the "
            "point from which the bending resistance has to be reduced."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "shear resistance",
            "Vpl,Rd",
            "shear area Av",
            "plastic shear",
            "欧标",
            "受剪承载力",
            "塑性受剪承载力",
            "受剪面积",
            "抗剪",
        ),
        inputs=(
            Param(
                "shear_area",
                "Shear area A_v. Rolled I and H sections loaded parallel to the web: A − 2·b·t_f + (t_w + 2·r)·t_f, "
                "at least η·h_w·t_w; section tables list it. Rectangular hollow sections loaded parallel to the "
                "depth: A·h/(b + h). Circular hollow sections: 2·A/π.",
                unit="mm**2",
                symbol="A_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength f_y for the steel grade and thickness, for example 355 MPa for S355 up to 40 mm. "
                "No default: it depends on the steel.",
                unit="MPa",
                symbol="f_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=700.0,
                range_reason="EN 1993-1-1 covers grades S235 to S460; EN 1993-1-12 extends it to S700.",
            ),
            Param(
                "gamma_m0",
                "Partial factor γ_M0 for cross-section resistance.",
                symbol="γ_M0",
                default=1.0,
                default_reason="the value recommended by EN 1993-1-1; the National Annex may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "design_shear",
                "Design shear force V_Ed. Optional.",
                unit="kN",
                symbol="V_Ed",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("shear_resistance", "Design plastic shear resistance.", "kN", "V_pl,Rd"),
            Output("utilization", "V_Ed/V_pl,Rd (when the shear is given).", "1"),
        ),
        formulas=("V_pl,Rd = A_v·(f_y/√3)/γ_M0",),
        assumptions=("No torsion, and the web is stocky enough not to buckle in shear (h_w/t_w ≤ 72·ε/η).",),
        limitations=(
            "Slender webs need the shear buckling resistance of EN 1993-1-5.",
            "The shear area is an input; it is not derived from the section dimensions here.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-3103", "mechanical/G-3101", "mechanical/G-3401"),
        formula=_formula,
    )
)
