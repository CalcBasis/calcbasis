"""mechanical/A-7101 — fatigue category and allowable stress range of aluminium details (US 1994)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._adm1994 import ADM94_NOTE, CATEGORIES, CYCLES, FEWEST, KNEE, adm1994, life, strength
from ._en1999 import EPS, choice, need, passes, positive

CALC_ID = "mechanical/A-7101"
LETTERS = "ABCDEF"
FIXED = {
    "plain_metal": "A",
    "built_up_member": "B",
    "stiffener_toe": "C",
    "cover_plate_end": "E",
    "bolted_joint_bending": "E",
    "intermittent_fillet_weld": "E",
    "fillet_welded_end": "E",
    "fillet_weld_metal": "F",
    "groove_weld_ground": "B",
    "groove_weld": "C",
}
LARGE, MIDDLE, SMALL = 610.0, 150.0, 50.0  # radius steps of attachments, mm


def _category(v):
    detail = v["detail"]
    if detail in FIXED:
        return FIXED[detail]
    if detail == "bolted_joint":
        ratio = need(v, "stress_ratio", "A bolted joint")
        return "C" if ratio < 0.0 else "D" if ratio < 0.5 * (1.0 - EPS) else "E"
    radius = v["transition_radius"]
    if radius >= SMALL * (1.0 - EPS) and v["weld_end"] == "ground_smooth":
        return "B" if radius >= LARGE * (1.0 - EPS) else "C" if radius >= MIDDLE * (1.0 - EPS) else "D"
    along = need(v, "attachment_length", "An attachment without a large ground radius")
    if along < SMALL * (1.0 - EPS):
        return "C"
    limit = min(12.0 * need(v, "attachment_width", "An attachment of 50 mm or longer"), 100.0)
    return "D" if along <= limit * (1.0 + EPS) else "E"


def _formula(v, ctx):
    category = _category(v)
    first, slope, limit = CATEGORIES[category]
    cycles = v["cycles"]
    allowed = max(strength(category, min(max(cycles, FEWEST), KNEE)), limit)
    if cycles < FEWEST * (1.0 - EPS):
        ctx.warn(
            "few_cycles", "Below 100 000 cycles the allowable range does not rise further. The static check governs."
        )
    out = {
        "category": 1 + LETTERS.index(category),
        "constant_a": first,
        "exponent": slope,
        "fatigue_limit": limit,
        "allowable_range": allowed,
    }
    stress = v["stress_range"]
    if stress is not None:
        out["utilization"] = stress / allowed
        if stress >= limit:
            out["life"] = life(category, stress)
        passes(ctx, out["utilization"], "The stress range")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue category and allowable stress range of aluminium details (US specification 1994)",
        version="1.0.0",
        summary=(
            "Detail category A to F of plain, bolted and welded aluminium, its S-N constants, and the allowable range for a "
            "stress that repeats with the same size, by the US Specification for Aluminum Structures of 1994."
        ),
        keywords=(
            "Aluminum Design Manual fatigue detail category A B C D E F",
            "aluminum S-N constants allowable stress range US",
            "aluminum bolted joint fatigue stress ratio category",
            "美标 铝合金 疲劳 细节类别",
            "铝设计手册 疲劳 许用应力幅 A 类 E 类",
        ),
        inputs=(
            choice(
                "detail",
                "Detail: plain_metal; built_up_member, long continuous welds along the stress; stiffener_toe, at crosswise "
                "stiffeners; cover_plate_end; bolted_joint, or bolted_joint_bending if the plates also bend; "
                "intermittent_fillet_weld; fillet_welded_end, member with fillet welds at its end; fillet_weld_metal, shear "
                "in the weld; groove_weld_ground, full penetration, ground and tested; groove_weld, other full penetration "
                "weld; attachment.",
                *FIXED,
                "bolted_joint",
                "attachment",
            ),
            CYCLES,
            positive(
                "stress_range",
                "Largest minus smallest stress of a cycle, tension positive; for fillet_weld_metal the shear stress.",
                "MPa",
                "S_ra",
                required=False,
            ),
            Param(
                "stress_ratio",
                "Bolted joint: smallest over largest stress of a cycle, tension positive.",
                unit="1",
                symbol="R",
                hard_max=1.0,
                required=False,
            ),
            Param(
                "transition_radius",
                "Attachment: radius of the transition at its end; 0 for a square end.",
                unit="mm",
                symbol="r",
                hard_min=0.0,
                default=0.0,
                default_reason="A square end, the usual and worst case.",
            ),
            choice(
                "weld_end",
                "Attachment: ground_smooth if the end of the weld is ground smooth, otherwise as_welded.",
                "ground_smooth",
                "as_welded",
                default="as_welded",
                default_reason="Most welds are not ground.",
            ),
            positive("attachment_length", "Attachment: length along the stress.", "mm", "a", required=False),
            positive(
                "attachment_width",
                "Attachment: size across the stress and across the surface of the member.",
                "mm",
                "b",
                required=False,
            ),
        ),
        outputs=(
            Output("category", "Category as a number: 1 for A, 2 for B, up to 6 for F.", "1", "k"),
            Output("allowable_range", "Allowable stress range.", "MPa", "S_rd"),
            Output("fatigue_limit", "Range below which no fatigue check is needed.", "MPa", "S_L"),
            Output("utilization", "Stress range over the allowable one.", "1", "U"),
            Output("life", "Cycles that the entered range allows; not given below the fatigue limit.", "1", "N_f"),
            Output("constant_a", "Constant of the S-N line.", "MPa", "A", intermediate=True),
            Output("exponent", "Exponent of the S-N line.", "1", "m", intermediate=True),
        ),
        formulas=(
            "k, A, m, S_L: category of the detail",
            "S_rd = A·N^(−1/m) with 10⁵ ≤ N ≤ 5·10⁶, and at least S_L",
            "U = S_ra/S_rd",
            "N_f = (A/S_ra)^m for S_ra ≥ S_L",
        ),
        assumptions=(
            "Stresses are nominal ones by elastic theory, across the expected crack.",
            "All cycles have the same range. For mixed ranges use A-7102.",
            "For attachments the limit is the smaller of 12·b and 100 mm.",
        ),
        limitations=(
            ADM94_NOTE,
            "The higher allowable stresses for wind and earthquake do not apply to fatigue.",
            "Castings need tests.",
            "The curves are for air. Salt water shortens the life.",
        ),
        sources=(adm1994("4.8, 4.8.1, tables 4.8-1 and 4.8.1-1", "Detail categories and allowable stress ranges."),),
        related=("mechanical/A-7102", "mechanical/A-7103", "mechanical/A-7007"),
        formula=_formula,
    )
)
