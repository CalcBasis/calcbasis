"""mechanical/A-4302 — bending with shear and bearing (IS 8147:1976)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, load, positive
from ._is8147 import IS_NOTE, is8147

CALC_ID = "mechanical/A-4302"


def _formula(v, ctx):
    bending, shear, bearing = v["bending_stress"], v["shear_stress"], v["bearing_stress"]
    sign = 1.0 if v["side"] == "tension" else -1.0
    equal = sqrt(bending**2 + bearing**2 + sign * bending * bearing + 3.0 * shear**2)
    allowed = 0.9 * v["proof_strength"]
    out = {"equivalent_stress": equal, "allowable_stress": allowed}
    uses = {"equivalent": equal / allowed}
    for part in ("bending", "shear"):
        if v[f"{part}_permissible"] is not None:
            uses[part] = v[f"{part}_stress"] / v[f"{part}_permissible"]
    out["utilization_equivalent"] = uses["equivalent"]
    out["utilization"] = max(uses.values())
    if len(uses) < 3:
        ctx.warn("single_stresses", "Each single stress must also stay below its own permissible value.")
    if out["utilization"] > 1.0 + EPS:
        ctx.warn("limit_exceeded", "The equivalent stress or a single stress is too high.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium beams with bending, shear and bearing together (IS 8147)",
        version="1.0.0",
        summary=(
            "Equivalent stress of an aluminium web or section under bending, shear and local bearing "
            "stress, and its limit, by IS 8147."
        ),
        keywords=(
            "IS 8147 equivalent stress 0.9 proof stress",
            "aluminium combined bending and shear",
            "aluminium web bearing bending shear equivalent stress",
            "铝合金 印标 折算应力",
            "铝合金 IS 8147 弯剪 承压 组合应力",
        ),
        inputs=(
            choice("side", "Bending stress at the point: tension or compression.", "tension", "compression"),
            load("bending_stress", "Bending stress at the point, with any axial stress.", "MPa", "f_b"),
            load("shear_stress", "Shear stress at the same point.", "MPa", "f_q"),
            load(
                "bearing_stress",
                "Local bearing stress across the bending stress, as compression.",
                "MPa",
                "f_c",
                default=0.0,
                default_reason="No point load at the section.",
            ),
            positive("proof_strength", "0.2 % proof stress, minimum value.", "MPa", "f_02"),
            positive(
                "bending_permissible", "Permissible bending stress, for the single check.", "MPa", "p_b", required=False
            ),
            positive(
                "shear_permissible",
                "Permissible largest shear stress, for the single check.",
                "MPa",
                "p_q",
                required=False,
            ),
        ),
        outputs=(
            Output("equivalent_stress", "Equivalent stress.", "MPa", "f_eq"),
            Output("allowable_stress", "Its limit.", "MPa", "p_eq"),
            Output("utilization", "Largest of all checks; at most 1.", "1", "U"),
            Output("utilization_equivalent", "Equivalent stress over its limit.", "1", "U_eq"),
        ),
        formulas=(
            "tension side: f_eq = √(f_b² + f_c² + f_b·f_c + 3·f_q²)",
            "compression side: f_eq = √(f_b² + f_c² − f_b·f_c + 3·f_q²)",
            "p_eq = 0.9·f_02",
            "U = max(f_eq/p_eq, f_b/p_b, f_q/p_q)",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            IS_NOTE,
            "Thin webs and plates also need a buckling check (A-4303, A-5208).",
            "The stresses must belong to the same point of the section.",
        ),
        sources=(is8147("7.5.3 and 7.5.4", "Combined bending, shear and bearing."),),
        related=(
            "mechanical/A-3301",
            "mechanical/A-4301",
            "mechanical/A-3504",
            "mechanical/A-4101",
        ),
        formula=_formula,
    )
)
