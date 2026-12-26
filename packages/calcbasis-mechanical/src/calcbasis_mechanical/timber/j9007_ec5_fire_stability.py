"""mechanical/J-9007 — timber beam or column in fire after its bracing fails (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_FIRE_SCOPE, column_factor, en1995, en1995_fire, lateral_factor, missing, wrong

CALC_ID = "mechanical/J-9007"


_ENDS = {"pinned": 1.0, "top": 0.7, "intermediate": 0.5}
_SHARE = {"solid": 1.25, "glulam": 1.15, "lvl": 1.1}  # Table 2.1 of EN 1995-1-2


def _formula(v, ctx):
    width, depth, column = v["width"], v["depth"], v["member"] == "column"
    action, other = ("axial_force", "moment") if column else ("moment", "axial_force")
    if v[action] is None:
        raise missing(CALC_ID, f"a {v['member']} needs {action}.", "Give the design value in the fire.")
    if v[other] is not None:
        raise wrong(CALC_ID, f"a {v['member']} takes {action} only.", "Leave the other action out.")
    if not column and v["column_ends"] != "pinned":
        raise wrong(CALC_ID, "column_ends belongs to a column.", "Leave it out for a beam.")
    strength = v["fire_factor"] * _SHARE[v["timber"]] * v["strength_k"] / v["safety_factor"]
    length = v["length"] * _ENDS[v["column_ends"]]
    slender = math.sqrt(v["strength_k"] / v["modulus_5"])
    if column:
        relative = slender * 1000.0 * length * math.sqrt(12.0) / (math.pi * min(width, depth))
        factor = column_factor(relative, v["timber"])
        stress = 1000.0 * v["axial_force"] / (width * depth)
    else:
        relative = slender * math.sqrt(depth * 1000.0 * length / 0.78) / width
        factor = lateral_factor(relative)
        stress = 6e6 * v["moment"] / (width * depth**2)
    use = stress / (factor * strength)
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The member is not stable in the fire. Protect the bracing or take a wider section.")
    return {
        "buckling_length": length,
        "relative_slenderness": relative,
        "stability_factor": factor,
        "design_strength": strength,
        "stress": stress,
        "capacity_force": factor * strength * width * depth / 1000.0 if column else 0.0,
        "capacity_moment": 0.0 if column else factor * strength * width * depth**2 / 6e6,
        "utilization": use,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber beam or column in fire after its bracing fails (Eurocode 5)",
        version="1.0.0",
        summary="Checks buckling of a column or tipping of a beam with the section that the fire leaves, with the ends of a continuous column held by the cold storeys.",
        keywords=(
            "fire resistance",
            "column buckling",
            "lateral torsional buckling",
            "bracing failure",
            "residual section",
            "抗火",
            "稳定",
            "压杆屈曲",
            "侧扭屈曲",
            "支撑失效",
            "Eurocode 5",
            "EN 1995-1-2",
            "timber",
            "fire",
            "木结构",
            "抗火",
        ),
        inputs=(
            Param(
                "member", "column under compression or beam under a moment.", kind="choice", choices=("column", "beam")
            ),
            Param("timber", "solid, glulam or lvl.", kind="choice", choices=("solid", "glulam", "lvl")),
            Param(
                "width",
                "Width of the effective section after the fire, from mechanical/J-9006.",
                unit="mm",
                symbol="b_fi",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the effective section.",
                unit="mm",
                symbol="h_fi",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length without the failed bracing: storey height of a column, effective length for tipping of a beam.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "column_ends",
                "pinned: both ends hinged. intermediate: continuous column in a middle storey, fixed at both ends. top: in the top storey, fixed at the lower end.",
                kind="choice",
                choices=("pinned", "intermediate", "top"),
                required=False,
                default="pinned",
                default_reason="safe choice",
            ),
            Param(
                "axial_force",
                "Design compression in the fire.",
                unit="kN",
                symbol="N_fi",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment",
                "Design moment in the fire.",
                unit="kN*m",
                symbol="M_fi",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength_k",
                "Characteristic strength in the cold: in compression for a column, in bending for a beam.",
                unit="MPa",
                symbol="f_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus_5",
                "Modulus of elasticity, 5 % value.",
                unit="MPa",
                symbol="E_0,05",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fire_factor",
                "Factor k_mod,fi for the strength. 1 with the reduced section method.",
                symbol="k_mod,fi",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="effective section",
            ),
            Param(
                "safety_factor",
                "Partial factor in fire.",
                symbol="γ_M,fi",
                hard_min=1.0,
                required=False,
                default=1.0,
                default_reason="recommended",
            ),
        ),
        outputs=(
            Output("buckling_length", "Buckling or tipping length.", "m", "l_ef"),
            Output("relative_slenderness", "Relative slenderness.", "1", "λ_rel"),
            Output("stability_factor", "Factor k_c or k_crit.", "1", "k_c"),
            Output("design_strength", "Design strength in the fire.", "MPa", "f_d,fi"),
            Output("stress", "Stress in the fire.", "MPa", "σ_fi"),
            Output("capacity_force", "Design capacity of a column, 0 for a beam.", "kN", "N_R"),
            Output("capacity_moment", "Design capacity of a beam, 0 for a column.", "kN*m", "M_R"),
            Output("utilization", "Utilization.", "1", "U"),
        ),
        formulas=(
            "f_d,fi = k_mod,fi·k_fi·f_k/γ_M,fi, k_fi = 1.25 (solid), 1.15 (glulam), 1.1 (LVL)",
            "column: l_ef = L (pinned), 0.7·L (top), 0.5·L (intermediate)",
            "column: λ_rel = √12·l_ef/(π·min(b_fi, h_fi))·√(f_k/E_0,05), N_R = k_c·f_d,fi·b_fi·h_fi",
            "beam: λ_rel = √(f_k·h_fi·l_ef/(0.78·b_fi²·E_0,05)), M_R = k_crit·f_d,fi·b_fi·h_fi²/6",
        ),
        assumptions=(
            "The column stands in a frame that does not sway, and the storeys next to the fire stay cold.",
            "The beam is softwood, or its critical stress is taken with the formula for softwood.",
        ),
        limitations=(
            EC5_FIRE_SCOPE,
            "The fixed ends count only for a column that runs through the floors in one piece, and the fire must stay in one compartment.",
            "For a column the smaller side of the effective section governs. If the fire leaves the bracing of one direction, check the other with its own length.",
            "Strength and stiffness fall by the same factor, so the relative slenderness stays as in the cold for the reduced section.",
        ),
        sources=(
            en1995_fire("2.3, 4.2.2, 4.3.2, 4.3.3", "Table 2.1, equations 2.1 and 2.4 and Figure 4.4."),
            en1995("6.3.2, 6.3.3", "Equations 6.22, 6.25 to 6.29 and 6.32 to 6.34."),
        ),
        related=(
            "mechanical/J-9006",
            "mechanical/J-9005",
            "mechanical/J-6406",
            "mechanical/J-6407",
        ),
        formula=_formula,
    )
)
