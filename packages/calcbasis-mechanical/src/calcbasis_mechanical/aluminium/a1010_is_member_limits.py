"""mechanical/A-1010 — slenderness, deflection and thickness limits (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, load, need, positive
from ._is8147 import IS_NOTE, is8147

CALC_ID = "mechanical/A-1010"
SLENDER = {"tie_reversal": 180.0, "tie_other": None, "strut_shock": 120.0, "strut": 180.0}
DEFLECTION = {
    "plaster": 360.0,
    "purlin_dead": 200.0,
    "purlin_total": 100.0,
    "mullion": 175.0,
    "glass": None,
    "column_top": 325.0,
}


def _formula(v, ctx):
    case, length = v["check"], v["length"]
    out = {}
    if case in SLENDER:
        if case == "tie_other":
            limit = 250.0 + 2.9 * need(v, "tie_stress", "The limit for this tie")
        else:
            limit = SLENDER[case]
        out["slenderness_limit"] = limit
        out["least_radius"] = length / limit
        if v["radius_of_gyration"] is not None:
            out["slenderness"] = length / v["radius_of_gyration"]
            out["utilization"] = out["slenderness"] / limit
    else:
        out["deflection_limit"] = length**2 / 280000.0 if case == "glass" else length / DEFLECTION[case]
        if v["deflection"] is not None:
            out["utilization"] = v["deflection"] / out["deflection_limit"]
    if out.get("utilization", 0.0) > 1.0 + EPS:
        ctx.warn("limit_exceeded", "The member is above the limit of the code.")
    if v["thickness"] is not None:
        least = 1.0 if v["element"] == "stressed_skin" else 1.2
        out["least_thickness"] = least
        if v["thickness"] < least * (1.0 - EPS):
            ctx.warn("too_thin", f"The metal is thinner than {least} mm.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slenderness and deflection limits for aluminium members (IS 8147)",
        version="1.0.0",
        summary=(
            "Largest slenderness of aluminium ties and struts, largest deflection of beams, mullions and "
            "columns, and least metal thickness, by IS 8147."
        ),
        keywords=(
            "IS 8147 slenderness limit aluminium tie strut",
            "aluminium deflection limit purlin mullion span/175",
            "minimum thickness aluminium section 1.2 mm",
            "铝合金 印标 长细比限值 挠度限值",
            "铝合金 IS 8147 最小壁厚",
        ),
        inputs=(
            choice(
                "check",
                (
                    "Member and check. Slenderness: tie_reversal (also outdoors, shock, vibration), tie_other, "
                    "strut_shock (also side loads), strut. Deflection: plaster (beam with plaster), purlin_dead, "
                    "purlin_total, mullion, glass (member that carries glass), column_top (sway)."
                ),
                "tie_reversal",
                "tie_other",
                "strut_shock",
                "strut",
                "plaster",
                "purlin_dead",
                "purlin_total",
                "mullion",
                "glass",
                "column_top",
            ),
            positive(
                "length",
                ("Effective length of a strut, free length of a tie, span of a beam or height of a column."),
                "mm",
                "L",
            ),
            positive("radius_of_gyration", "Radius of gyration, for a slenderness check.", "mm", "r", required=False),
            load("tie_stress", "Smallest axial tensile stress in the tie, for tie_other.", "MPa", "f", required=False),
            load("deflection", "Calculated deflection, for a deflection check.", "mm", "Δ", required=False),
            positive("thickness", "Thinnest metal of the member.", "mm", "t", required=False),
            choice(
                "element",
                "section for structural sections, stressed_skin for diaphragms, webs and sheet panels.",
                "section",
                "stressed_skin",
                default="section",
                default_reason="Most members are structural sections.",
            ),
        ),
        outputs=(
            Output("slenderness_limit", "Largest slenderness.", "1", "λ_max"),
            Output("slenderness", "Slenderness of the member.", "1", "λ"),
            Output("least_radius", "Smallest radius of gyration that meets the limit.", "mm", "r_min"),
            Output("deflection_limit", "Largest deflection.", "mm", "Δ_max"),
            Output("utilization", "Value over limit; at most 1.", "1", "U"),
            Output("least_thickness", "Least thickness of the metal.", "mm", "t_min"),
        ),
        formulas=(
            "ties: λ_max = 180, or 250 + 2.9·f without reversal, shock or outdoor use (f in N/mm²)",
            "struts: λ_max = 120 with shock or side loads, otherwise 180",
            ("Δ_max = L/360 plaster, L/200 purlin dead, L/100 purlin total, L/175 mullion, L/325 column"),
            "glass: Δ_max = L²/280000, in mm",
            "t_min = 1.2 mm for sections, 1.0 mm for stressed skin",
        ),
        assumptions=("Deflections come from the gross section and working loads.",),
        limitations=(
            IS_NOTE,
            (
                "Trusses and built-up girders of 15 m span or more also need a camber for dead load plus half "
                "the live load."
            ),
            "Other members: the engineer sets the deflection limit.",
        ),
        sources=(is8147("7.7 to 7.9, 8.1.1, 8.2.2, 8.2.9 and 8.3.1", "Limits for members."),),
        related=(
            "mechanical/A-1004",
            "mechanical/A-1002",
            "mechanical/A-2402",
        ),
        formula=_formula,
    )
)
