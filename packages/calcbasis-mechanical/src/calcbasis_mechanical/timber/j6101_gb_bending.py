"""mechanical/J-6101 — timber beam in bending with lateral stability (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_E_K, GB_SCOPE, GB_WOOD, gb50005, gb_ratio, missing

CALC_ID = "mechanical/J-6101"


_SHAPE = {"none": 4.0, "purlins": 5.0, "decked": 6.5, "decked_blocked": 7.5, "both_edges": 9.0}  # 5.2.3
_LENGTH = {  # Table 5.2.2-2: load at the top, in the middle, at the bottom
    "simple_moment": (1.0, 1.0, 1.0),
    "simple_uniform": (0.95, 0.90, 0.85),
    "simple_point": (0.80, 0.75, 0.70),
    "cantilever_uniform": (1.2, 1.2, 1.2),
    "cantilever_point": (1.7, 1.7, 1.7),
    "cantilever_moment": (2.0, 2.0, 2.0),
}
_SAWN = {"strong": (1.0, 220.0), "other_sawn": (1.0, 220.0), "dimension": (1.03, None), "glulam": (1.05, None)}


def _formula(v, ctx):
    width, depth = v["width"], v["depth"]
    modulus = width * depth**2 / 6.0 if v["net_modulus"] is None else v["net_modulus"]
    factor, slenderness, length = 1.0, 0.0, 0.0
    if depth / width > _SHAPE[v["restraint"]] * (1.0 + 1e-9):
        if v["unbraced_length"] is None:
            raise missing(CALC_ID, "this slender beam needs unbraced_length.", "Give the distance of the held points.")
        length = _LENGTH[v["loading"]][("top", "middle", "bottom").index(v["load_level"])] * v["unbraced_length"]
        slenderness = math.sqrt(1000.0 * length * depth) / width
        beta, sawn = _SAWN[v["wood"]]
        stiffness = beta * gb_ratio(CALC_ID, v, "bending_strength_k", sawn)
        if slenderness > 0.9 * math.sqrt(stiffness):
            factor = 0.7 * stiffness / slenderness**2
        else:
            factor = 1.0 / (1.0 + slenderness**2 / (4.9 * stiffness))
        if slenderness > 50.0:
            ctx.warn("too_slender", "The slenderness of the beam is above 50, which the standard does not allow.")
    stress = 1e6 * v["moment"] / modulus
    use = stress / (factor * v["bending_strength"])
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The beam is not strong enough in bending.")
    return {
        "utilization": use,
        "stability_factor": factor,
        "bending_stress": stress,
        "slenderness": slenderness,
        "effective_length": length,
        "moment_capacity": factor * v["bending_strength"] * modulus / 1e6,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber beam in bending with lateral stability (GB 50005)",
        version="1.0.0",
        summary="Bending strength of a rectangular timber beam and its lateral buckling with the stability factor φ_l.",
        keywords=(
            "timber beam",
            "bending",
            "lateral stability",
            "lateral buckling",
            "木梁受弯",
            "侧向稳定",
            "侧向稳定系数",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            GB_WOOD,
            Param("moment", "Design moment.", unit="kN*m", symbol="M", hard_min=0.0, hard_min_exclusive=True),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the section.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bending_strength",
                "Design bending strength, with its adjustments.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "net_modulus",
                "Net section modulus at holes. Without it the section is full.",
                unit="mm**3",
                symbol="W_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "restraint",
                "Sideways hold of the beam between its ends, which are always held. none; purlins: purlins or the like along the beam; decked: the compression edge is nailed to a deck or to joists up to 610 mm apart; decked_blocked: also cross panels no farther apart than 8 depths; both_edges: both edges are held along the beam.",
                kind="choice",
                choices=("none", "purlins", "decked", "decked_blocked", "both_edges"),
                required=False,
                default="none",
                default_reason="only the ends are held",
            ),
            Param(
                "unbraced_length",
                "Distance between points that are held sideways. Needed if the shape rules do not settle the matter.",
                unit="m",
                symbol="l_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loading",
                "simple_moment, simple_uniform, simple_point: on two supports, with a point load at mid-span. cantilever_uniform, cantilever_point, cantilever_moment: load at the tip or along the beam.",
                kind="choice",
                choices=(
                    "simple_moment",
                    "simple_uniform",
                    "simple_point",
                    "cantilever_uniform",
                    "cantilever_point",
                    "cantilever_moment",
                ),
                required=False,
                default="simple_uniform",
                default_reason="uniform load",
            ),
            Param(
                "load_level",
                "Height of the load on a simple beam.",
                kind="choice",
                choices=("top", "middle", "bottom"),
                required=False,
                default="top",
                default_reason="the load rests on the beam",
            ),
            Param(
                "bending_strength_k",
                "Characteristic bending strength from Annex E. Needed for dimension lumber and glulam.",
                unit="MPa",
                symbol="f_mk",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GB_E_K,
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("stability_factor", "Factor φ_l for lateral stability.", "1", "φ_l"),
            Output("bending_stress", "Bending stress.", "MPa", "σ_m"),
            Output("slenderness", "Slenderness of the beam; 0 if the shape rules settle the matter.", "1", "λ_B"),
            Output("effective_length", "Effective length; 0 if not needed.", "m", "l_e"),
            Output("moment_capacity", "Largest design moment.", "kN*m", "M_u"),
        ),
        formulas=(
            "M/W_n ≤ f_m, M/(φ_l·W_n) ≤ f_m",
            "λ_B = √(l_e·h/b²) ≤ 50, λ_m = 0.9·√(β·E_k/f_mk)",
            "λ_B > λ_m: φ_l = 0.7·β·E_k/(λ_B²·f_mk)",
            "λ_B ≤ λ_m: φ_l = 1/(1 + λ_B²·f_mk/(4.9·β·E_k))",
            "φ_l = 1 for h/b up to 4 (none), 5 (purlins), 6.5 (decked), 7.5 (decked and blocked), 9 (both edges)",
        ),
        assumptions=(
            "The supports hold the beam against moving and tipping sideways.",
            "The section is a rectangle.",
        ),
        limitations=(
            GB_SCOPE,
            "Take the strength from mechanical/J-5001, J-5004 or J-5005 and adjust it with mechanical/J-5002.",
            "Shear, bearing and deflection need their own checks.",
            "Use the depth across the axis of bending; a beam laid flat does not buckle sideways.",
        ),
        sources=(
            gb50005(
                "5.2.1, 5.2.2, 5.2.3, Tables 5.2.2-1 and 5.2.2-2", "Equations 5.2.1-1 to 5.2.2-4 and the shape rules."
            ),
        ),
        related=(
            "mechanical/J-5001",
            "mechanical/J-5002",
            "mechanical/J-6102",
            "mechanical/J-6104",
            "mechanical/J-6105",
        ),
        formula=_formula,
    )
)
