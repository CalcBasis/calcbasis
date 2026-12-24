"""mechanical/R-6301 — Strength of struts, ties and nodes (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    ALPHA_CC,
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
)

CALC_ID = "mechanical/R-6301"
# share of ν'·f_cd that each part may take
SHARE = {"cracked_strut": 0.6, "node_struts_only": 1.0, "node_one_tie": 0.85, "node_more_ties": 0.75}


def _formula(v, ctx):
    f, part = v["concrete_strength"], v["part"]
    check_range("en1992", f, None, CALC_ID)
    design = v["long_term_factor"] * f / v["concrete_factor"]
    soft = 1.0 - f / 250.0
    node = part.startswith("node")
    if v["favourable"] == "yes" and not node:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the extra 10 % is for nodes only.", hint="Set favourable to no for a strut."
        )
    if part == "free_strut":
        strength = design
    elif part == "squeezed_node":
        strength = 3.0 * soft * design
    else:
        strength = SHARE[part] * soft * design * (1.1 if v["favourable"] == "yes" else 1.0)
    result = {"strength": strength, "design_strength": design, "softening": soft}
    if v["force"] is not None:
        result["needed_area"] = v["force"] * 1e3 / strength
        if v["breadth"] is not None and v["thickness"] is not None:
            stress = v["force"] * 1e3 / (v["breadth"] * v["thickness"])
            result.update({"stress": stress, "utilization": 100.0 * stress / strength})
            if stress > strength * (1.0 + 1e-9):
                ctx.warn(
                    "too_weak",
                    "The stress is above the strength. Make the strut or node larger, or use stronger concrete.",
                )
    elif v["breadth"] is not None or v["thickness"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: breadth and thickness need the force.",
            hint="Give the force of the strut, or leave the sizes out.",
        )
    if v["tie_force"] is not None:
        if v["yield_strength"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a tie needs yield_strength.", hint="500 MPa for B500 bars.")
        check_range("en1992", f, v["yield_strength"], CALC_ID)
        result["tie_steel"] = v["tie_force"] * 1e3 / (v["yield_strength"] / 1.15)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Strength of struts, ties and nodes (EN 1992-1-1)",
        version="1.0.0",
        summary="Largest stress of a concrete strut or node in a strut-and-tie model and the steel of a tie, to EN 1992-1-1, 6.5.2 to 6.5.4.",
        keywords=(
            "strut and tie",
            "strut strength",
            "node strength",
            "CCC node",
            "CCT node",
            "CTT node",
            "D-region",
            "EN 1992",
            "Eurocode 2",
            "拉压杆模型",
            "节点强度",
            "压杆强度",
        ),
        inputs=(
            Param(
                "part",
                "free_strut: strut without tension across it. cracked_strut: strut in a cracked zone with tension across it. node_struts_only: node where only struts meet. node_one_tie: node with ties in one direction. node_more_ties: node with ties in more than one direction. squeezed_node: node pressed from three sides with a known load in each direction.",
                kind="choice",
                choices=(
                    "free_strut",
                    "cracked_strut",
                    "node_struts_only",
                    "node_one_tie",
                    "node_more_ties",
                    "squeezed_node",
                ),
            ),
            CYLINDER,
            ALPHA_CC,
            SAFETY,
            Param(
                "favourable",
                "yes: the node meets one of the conditions of 6.5.4 (5), such as all angles between struts and ties at least 55 degrees, or bars in several layers. It adds 10 %.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the safe choice",
            ),
            positive("force", "Compression in the strut or on the face of the node.", "kN", "F_c", False),
            positive("breadth", "Breadth of the strut or of the face of the node.", "mm", "w", False),
            positive("thickness", "Thickness of the member, or the width of the plate.", "mm", "t", False),
            positive("tie_force", "Tension in a tie, to get its steel.", "kN", "F_t", False),
            Param(
                "yield_strength",
                "Characteristic yield strength of the tie.",
                unit="MPa",
                symbol="f_yk",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("strength", "Largest stress of this strut or node.", "MPa", "σ_Rd"),
            Output("utilization", "Stress over strength.", "percent", "η"),
            Output("stress", "Stress from the force.", "MPa", "σ_Ed"),
            Output("needed_area", "Least area for the force.", "mm**2", "A_c"),
            Output("tie_steel", "Area of steel for the tie.", "mm**2", "A_s"),
            Output("design_strength", "Design strength of the concrete.", "MPa", "f_cd"),
            Output("softening", "Factor for strong concrete.", "1", "ν'"),
        ),
        formulas=(
            "f_cd = α_cc·f_ck/γ_c, ν' = 1 − f_ck/250",
            "free_strut: σ_Rd = f_cd",
            "cracked_strut: σ_Rd = 0.6·ν'·f_cd",
            "node_struts_only, node_one_tie, node_more_ties: σ_Rd = 1.0, 0.85, 0.75·ν'·f_cd, times 1.1 if favourable",
            "squeezed_node: σ_Rd = 3.0·ν'·f_cd",
            "σ_Ed = F_c/(w·t), η = σ_Ed/σ_Rd, A_c = F_c/σ_Rd",
            "A_s = F_t/f_yd, f_yd = f_yk/1.15",
        ),
        assumptions=("The forces come from a strut-and-tie model that is in balance.",),
        limitations=(
            SCOPE_EN,
            "A strut that widens between its ends needs steel across it, see mechanical/R-6302.",
            "The bars of a tie must be anchored in the node.",
            "squeezed_node is an upper limit. Confined concrete by 3.1.9 may give less, and the lower value counts.",
        ),
        sources=(en1992("6.5.2, 6.5.3, 6.5.4", "Struts, ties and nodes."),),
        related=(
            "mechanical/R-6202",
            "mechanical/R-6302",
            "mechanical/R-6401",
        ),
        formula=_formula,
    )
)
