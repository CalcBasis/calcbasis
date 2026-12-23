"""mechanical/A-9507 — walers and ties of formwork (JGJ 386-2016)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, load, need, passes, positive
from ._jgj import J386_NOTE, jgj386

CALC_ID = "mechanical/A-9507"


def _formula(v, ctx):
    span, tall = v["tie_spacing"], v["waler_spacing"]
    line, line_k = v["design_pressure"] * tall / 1.0e3, v["characteristic_pressure"] * tall / 1.0e3
    moment, shear = line * span**2 / 8.0, line * span / 2.0
    limit = min(2.0, span / 500.0)
    out = {
        "moment": moment / 1.0e6,
        "shear": shear / 1.0e3,
        "stress": moment / v["section_modulus"],
        "deflection": 5.0 * line_k * span**4 / (384.0 * v["youngs_modulus"] * v["inertia"]),
        "deflection_limit": limit,
        "tie_force": v["design_pressure"] / 1.0e3 * span * tall / 1.0e3,
    }
    uses = [out["stress"] / v["design_strength"], out["deflection"] / limit]
    if v["web_thickness"] is not None:
        first = need(v, "first_moment", "The shear stress")
        strength = need(v, "shear_strength", "The shear stress")
        out["shear_stress"] = shear * first / (v["inertia"] * v["web_thickness"])
        uses.append(out["shear_stress"] / strength)
    if v["tie_resistance"] is not None:
        uses.append(out["tie_force"] / v["tie_resistance"])
    if v["wall_thickness"] is not None:
        out["least_tie_size"] = 22.0 if v["wall_thickness"] >= 600.0 * (1.0 - EPS) else 18.0
        if v["tie_size"] is not None and v["tie_size"] < out["least_tie_size"] * (1.0 - EPS):
            ctx.warn("small_tie", f"The tie should be at least {out['least_tie_size']:.0f} mm for this wall.")
    if v["continuous"] == "no":
        ctx.warn("one_span", "A waler with one span only: check it with the point loads of the panel edges as well.")
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The waler or the tie")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Walers and ties of aluminium wall formwork (JGJ 386)",
        version="1.0.0",
        summary=(
            "Bending, shear and deflection of the walers behind aluminium wall formwork, and the pull on "
            "the ties through the wall, by JGJ 386."
        ),
        keywords=(
            "formwork waler steel tube bending check",
            "wall tie load fresh concrete pressure",
            "aluminium formwork tie rod spacing",
            "铝合金模板 背楞",
            "铝模板 对拉螺栓 承载力",
        ),
        inputs=(
            positive("tie_spacing", "Spacing of the ties along the waler, which is its span.", "mm", "a"),
            positive("waler_spacing", "Spacing of the walers.", "mm", "b"),
            load("design_pressure", "Pressure for the strength, design value.", "kPa", "q_d"),
            load("characteristic_pressure", "Pressure for the deflection, characteristic value.", "kPa", "q_k"),
            positive("section_modulus", "Section modulus of the waler, all tubes together.", "mm**3", "W_s"),
            positive("inertia", "Second moment of area of the waler.", "mm**4", "I_s"),
            positive("design_strength", "Design bending strength of the steel.", "MPa", "f_s"),
            positive(
                "first_moment",
                "First moment of area of the half section, for the shear stress.",
                "mm**3",
                "S_0",
                required=False,
            ),
            positive(
                "web_thickness", "Thickness of all webs together, for the shear stress.", "mm", "t_w", required=False
            ),
            positive("shear_strength", "Design shear strength of the steel.", "MPa", "f_vs", required=False),
            positive("tie_resistance", "Tension resistance of a tie.", "kN", "N_t", required=False),
            positive(
                "wall_thickness", "Thickness of the concrete wall, for the least tie.", "mm", "h_w", required=False
            ),
            positive("tie_size", "Nominal diameter of the ties.", "mm", "d_t", required=False),
            choice(
                "continuous",
                "yes if the waler runs over more than one span.",
                "yes",
                "no",
                default="yes",
                default_reason="Usual case.",
            ),
            positive(
                "youngs_modulus",
                "Elastic modulus of the waler.",
                "MPa",
                "E_s",
                default=206000.0,
                default_reason="Steel, as in the worked example of the code.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
            Output("tie_force", "Pull on a tie.", "kN", "N"),
            Output("moment", "Largest moment of the waler.", "kN*m", "M"),
            Output("shear", "Largest shear of the waler.", "kN", "V"),
            Output("stress", "Bending stress.", "MPa", "σ"),
            Output("shear_stress", "Shear stress.", "MPa", "τ"),
            Output("deflection", "Deflection.", "mm", "v"),
            Output("deflection_limit", "Its limit.", "mm", "v_lim"),
            Output("least_tie_size", "Least nominal diameter of the ties.", "mm", "d_min"),
        ),
        formulas=(
            "M = q_d·b·a²/8, V = q_d·b·a/2",
            "σ = M/W_s ≤ f_s",
            "τ = V·S_0/(I_s·t_w) ≤ f_vs",
            "v = 5·q_k·b·a⁴/(384·E_s·I_s) ≤ v_lim = min(a/500, 2 mm)",
            "N = a·b·q_d < N_t",
            "d_min = 22 mm for walls from 600 mm, otherwise 18 mm",
            "U = max(σ/f_s, τ/f_vs, v/v_lim, N/N_t)",
        ),
        assumptions=(
            ("The waler is a beam on two supports under an even load. This is safe if it runs over several spans."),
        ),
        limitations=(
            J386_NOTE,
            "The pressure of fresh concrete is in L-9202.",
            "Ties at edges and corners can carry more; check them with their own area.",
            "The load in the panel edges is not quite even.",
        ),
        sources=(jgj386("4.2.2, 4.3.2 and 4.3.3 with commentary", "Walers and ties."),),
        related=(
            "mechanical/L-9202",
            "mechanical/A-9501",
            "mechanical/A-9503",
        ),
        formula=_formula,
    )
)
