"""mechanical/A-1005 — safety and resistance factors (Aluminum Design Manual 2020)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._adm2020 import (
    ADM_NOTE,
    FACTORS,
    METHOD,
    errata_2015,
    errata_january,
    errata_may,
    lecture,
    lecture_basis,
)
from ._en1999 import choice, passes

CALC_ID = "mechanical/A-1005"


def _formula(v, ctx):
    safety, resistance = FACTORS[v["limit_state"]]
    out = {"safety_factor": safety, "resistance_factor": resistance}
    out["strength_share"] = 1.0 / safety if v["method"] == "asd" else resistance
    out["equal_load_factor"] = resistance * safety
    if v["nominal_strength"] is not None:
        out["available_strength"] = v["nominal_strength"] * out["strength_share"]
        if v["required_strength"] is not None:
            out["utilization"] = v["required_strength"] / out["available_strength"]
            passes(ctx, out["utilization"], "The part")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Safety and resistance factors for aluminium (US manual 2020)",
        version="1.0.0",
        summary=(
            "Factor Ω for allowable strength design and φ for load and resistance factor design by limit state, and the "
            "available strength that follows, by the Aluminum Design Manual 2020."
        ),
        keywords=(
            "aluminum safety factor 1.65 1.95 ADM 2020",
            "ASD LRFD aluminum resistance factor",
            "available strength aluminum building structure",
            "铝合金 美标 安全系数 抗力系数",
            "铝合金 ASD LRFD 系数 2020",
        ),
        inputs=(
            choice(
                "limit_state",
                "Limit state: yield, buckling (member or local), rupture (net section, shear rupture), weld, fastener "
                "(rupture of bolts and rivets), screw (tapping screws) or beam_brace.",
                *FACTORS,
            ),
            METHOD,
            Param(
                "nominal_strength",
                "Nominal strength of this limit state: a force, or a moment entered as its number in kN.",
                unit="kN",
                symbol="R_n",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "required_strength",
                "Force from service loads (asd) or factored loads (lrfd), in the same way.",
                unit="kN",
                symbol="R_r",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("strength_share", "Part of the nominal strength that may be used.", "1", "k"),
            Output("safety_factor", "Safety factor for asd.", "1", "Ω"),
            Output("resistance_factor", "Resistance factor for lrfd.", "1", "φ"),
            Output("available_strength", "Strength that may be used.", "kN", "R_a"),
            Output("utilization", "Required over available strength.", "1", "U"),
            Output(
                "equal_load_factor", "Mean load factor at which both methods ask the same.", "1", "γ", intermediate=True
            ),
        ),
        formulas=(
            "k = 1/Ω (asd), φ (lrfd)",
            "R_a = k·R_n",
            "U = R_r/R_a",
            "γ = φ·Ω",
        ),
        assumptions=(ADM_NOTE, "Building structures. The 2020 manual has no factors for bridges."),
        limitations=(
            "Several limit states apply to each part. The smallest available strength counts.",
            "With asd use load combinations at service level, with lrfd factored combinations. Do not mix them.",
            "Fatigue, pins and slip of bolts have other factors.",
        ),
        sources=(
            lecture_basis("Slides 67 and 68", "Yield, rupture, buckling and fasteners."),
            lecture("Slides 57 and 94", "Beams and shear."),
            errata_may("J.2, J.5.5", "Welds and screws."),
            errata_january("Appendix 6.3", "Braces of beams."),
            errata_2015("E.1", "Compression members, resistance factor 0.90."),
        ),
        related=("mechanical/A-1006", "mechanical/A-2302", "mechanical/A-3205"),
        formula=_formula,
    )
)
