"""mechanical/J-9105 — behaviour factor of timber buildings (Eurocode 8)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..loads._en_seismic import en1998_1
from ._common import missing, wrong

CALC_ID = "mechanical/J-9105"


# Table 8.1: value, class, and the rule of 8.3(4) that its dissipative zones follow
_TABLE = {
    "brittle": (1.5, 1, ""),
    "glued_walls_glued_diaphragms": (2.0, 2, "joint"),
    "doweled_trusses": (2.0, 2, "joint"),
    "mixed": (2.0, 2, "joint"),
    "portal_frames": (4.0, 3, "joint"),
    "nailed_walls_glued_diaphragms": (3.0, 3, "sheet"),
    "nailed_trusses": (3.0, 3, "joint"),
    "nailed_walls_nailed_diaphragms": (5.0, 3, "sheet"),
}
_RULES = {"": (0.0, 0.0, 0.0, 9.9), "joint": (10.0, 8.0, 12.0, 2.5), "sheet": (4.0, 3.0, 3.1, 4.0)}


def _formula(v, ctx):
    base, grade, rule = _TABLE[v["structure"]]
    if v["high_ductility"] == "no":
        if v["structure"] != "portal_frames":
            raise wrong(CALC_ID, "high_ductility is a choice for portal frames only.", "Leave it out.")
        base, grade = 2.5, 2
    full, least, widest, cap = _RULES[rule]
    factor, ratio = base, 0.0
    size, thick = v["fastener_diameter"], v["member_thickness"]
    if (size is None) != (thick is None):
        raise missing(CALC_ID, "the details need both sizes.", "Give fastener_diameter and member_thickness.")
    if rule and size is None:
        ctx.warn(
            "details_open",
            "The value holds only if tests or the details of 8.3(4) prove the ductility. Give the sizes to check them.",
        )
    elif rule:
        ratio = thick / size
        if ratio < full * (1.0 - 1e-9) or size > widest * (1.0 + 1e-9):
            if ratio >= least * (1.0 - 1e-9):
                factor = min(base, cap)
                ctx.warn("reduced_value", "The details do not meet 8.3(4), so the lower limits of Table 8.2 count.")
            else:
                factor = 1.5
                ctx.warn(
                    "thin_members",
                    "The members are too thin for their fasteners. Without tests the building counts as low ductility.",
                )
    if v["regular_height"] == "no":
        factor = max(0.8 * factor, 1.5)
    return {
        "behaviour_factor": factor,
        "table_factor": base,
        "ductility_class": grade,
        "thickness_ratio": ratio,
        "full_ratio": full,
        "reduced_ratio": least,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Behaviour factor of timber buildings (Eurocode 8)",
        version="1.0.0",
        summary="Largest behaviour factor q and the ductility class of a timber building from its structure, the details of its joints and its regularity over the height.",
        keywords=(
            "behaviour factor",
            "ductility class",
            "earthquake",
            "seismic",
            "Eurocode 8",
            "EN 1998-1",
            "性能系数",
            "延性等级",
            "抗震",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "structure",
                "brittle: cantilevers, beams, arches with two or three pins, trusses joined with connectors. glued_walls_glued_diaphragms: with nails and bolts between them. doweled_trusses: trusses with doweled or bolted joints. mixed: timber frame for the horizontal forces with infill. portal_frames: statically indeterminate frames with doweled and bolted joints. nailed_trusses: trusses with nailed joints. nailed_walls_glued_diaphragms or nailed_walls_nailed_diaphragms: nailed wall panels, joined with nails and bolts.",
                kind="choice",
                choices=(
                    "brittle",
                    "glued_walls_glued_diaphragms",
                    "doweled_trusses",
                    "mixed",
                    "portal_frames",
                    "nailed_walls_glued_diaphragms",
                    "nailed_trusses",
                    "nailed_walls_nailed_diaphragms",
                ),
            ),
            Param(
                "high_ductility",
                "For portal frames: yes if the joints reach a ductility ratio of 6 in tests, or meet the details below.",
                kind="choice",
                choices=("yes", "no"),
                required=False,
                default="yes",
                default_reason="the details decide",
            ),
            Param(
                "regular_height",
                "Regular over the height by EN 1998-1, 4.2.3.3.",
                kind="choice",
                choices=("yes", "no"),
                required=False,
                default="yes",
                default_reason="regular",
            ),
            Param(
                "fastener_diameter",
                "Largest diameter of the dowels, bolts or nails in the dissipative zones.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "member_thickness",
                "Least thickness of the joined timber, or of the sheathing for nailed panels.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("behaviour_factor", "Largest behaviour factor.", "1", "q"),
            Output("table_factor", "Value of Table 8.1 for the structure.", "1", "q_0"),
            Output("ductility_class", "Ductility class of that value: 1 low (L), 2 medium (M), 3 high (H).", "1", "DC"),
            Output("thickness_ratio", "Thickness over diameter, 0 if not given.", "1", "r_t"),
            Output("full_ratio", "Ratio that keeps the full value, 0 if no rule applies.", "1", "r_1"),
            Output("reduced_ratio", "Least ratio for the reduced value.", "1", "r_2"),
        ),
        formulas=(
            "q_0 = 1.5 (L), 2 to 2.5 (M), 3 to 5 (H) from Table 8.1",
            "dowels, bolts, nails: t ≥ 10·d and d ≤ 12 mm keep q_0; t ≥ 8·d: q ≤ 2.5 for portal frames",
            "nailed sheathing: t ≥ 4·d and d ≤ 3.1 mm keep q_0; t ≥ 3·d: q ≤ 4",
            "not regular over the height: q = max(0.8·q_0, 1.5)",
        ),
        assumptions=("The dissipative zones are the joints, and the timber between them stays elastic.",),
        limitations=(
            "Follows EN 1998-1:2004, the first generation. A second generation exists with other values for timber, and a National Annex can restrict classes M and H.",
            "These are upper limits: a lower q is always allowed.",
            "Table 8.2 names portal frames and nailed walls with nailed diaphragms only. Other structures keep their value here if the reduced ratio is met.",
            "Members and joints outside the dissipative zones need overstrength, and carpentry joints count only with measures against separation (8.1.3, 8.6).",
        ),
        sources=(
            en1998_1(
                "8.3, Tables 8.1 and 8.2", "Ductility classes, details for joints and sheathing, upper limits of q."
            ),
        ),
        related=(
            "mechanical/J-8202",
            "mechanical/J-9101",
            "mechanical/J-7206",
        ),
        formula=_formula,
    )
)
