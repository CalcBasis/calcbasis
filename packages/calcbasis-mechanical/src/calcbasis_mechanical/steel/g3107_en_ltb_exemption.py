"""mechanical/G-3107 — when lateral-torsional buckling may be ignored, EN 1993-1-1 clause 6.3.2.2(4)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3107"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, Part 1-1: General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.3.2.2(4), 6.3.2.3(1)",
    note="Lateral-torsional buckling effects may be ignored and only cross-section checks apply when "
    "λ̄_LT ≤ λ̄_LT,0 or M_Ed/M_cr ≤ λ̄_LT,0². λ̄_LT = √(W_y·f_y/M_cr). The recommended λ̄_LT,0 is 0.4 for rolled "
    "sections and equivalent welded sections; the national annex may set another value. Method cited; text not "
    "reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def _formula(v, ctx):
    slenderness = math.sqrt(v["section_modulus_y"] * v["yield_strength"] / (v["critical_moment"] * 1.0e6))
    plateau = v["plateau_slenderness"]
    out = {"slenderness": slenderness, "slenderness_ratio": slenderness / plateau}
    exempt = slenderness <= plateau * (1.0 + 1e-9)
    if v["design_moment"] is not None:
        out["moment_ratio"] = v["design_moment"] / v["critical_moment"] / plateau**2
        exempt = exempt or out["moment_ratio"] <= 1.0 + 1e-9
    out["segment_length_factor"] = plateau / slenderness
    if not exempt:
        ctx.warn(
            "ltb_check_needed",
            f"λ̄_LT = {slenderness:.2f} is above λ̄_LT,0 = {plateau:.2f}"
            + ("" if v["design_moment"] is None else " and M_Ed/M_cr is above λ̄_LT,0²")
            + ": lateral-torsional buckling must be checked.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="When lateral-torsional buckling may be ignored (EN 1993-1-1 6.3.2.2(4))",
        version="1.0.0",
        summary=(
            "Tests whether a beam segment is stocky enough, or lightly enough loaded, for lateral-torsional "
            "buckling to be ignored under Eurocode 3. It applies if the slenderness λ̄_LT does not exceed the "
            "plateau value λ̄_LT,0, or if the design moment is no more than λ̄_LT,0² times the elastic critical "
            "moment. Either condition is enough."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "6.3.2.2",
            "lateral-torsional buckling",
            "LTB may be ignored",
            "plateau slenderness",
            "lambda LT0",
            "restrained beam",
            "欧标",
            "侧扭屈曲",
            "免验算整体稳定",
            "长细比限值",
        ),
        inputs=(
            Param(
                "section_modulus_y",
                "Section modulus about the major axis for the class of the section (W_pl,y for class 1 and 2, "
                "W_el,y for class 3).",
                unit="mm**3",
                symbol="W_y",
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield strength. No default: it depends on the grade and thickness.",
                unit="MPa",
                symbol="f_y",
                **_POS,
            ),
            Param(
                "critical_moment",
                "Elastic critical moment for lateral-torsional buckling of the segment (G-3301).",
                unit="kN*m",
                symbol="M_cr",
                **_POS,
            ),
            Param(
                "design_moment",
                "Largest design moment in the segment. Optional; enables the second condition.",
                unit="kN*m",
                symbol="M_Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "plateau_slenderness",
                "λ̄_LT,0.",
                symbol="λ̄_LT,0",
                default=0.4,
                default_reason="recommended maximum in EN 1993-1-1 6.3.2.3 for rolled and equivalent welded "
                "sections; some national annexes use 0.2 for other sections",
                hard_min=0.2,
                hard_max=0.4,
            ),
        ),
        outputs=(
            Output(
                "slenderness_ratio",
                "λ̄_LT/λ̄_LT,0. At 1.0 or less lateral-torsional buckling may be ignored.",
                "1",
            ),
            Output(
                "moment_ratio",
                "M_Ed/(λ̄_LT,0²·M_cr) (when the moment is given). At 1.0 or less it may also be ignored.",
                "1",
            ),
            Output("slenderness", "Non-dimensional slenderness for lateral-torsional buckling.", "1", "λ̄_LT"),
            Output(
                "segment_length_factor",
                "λ̄_LT,0/λ̄_LT: a rough guide to how much shorter the unrestrained length would need to be, "
                "since λ̄_LT grows roughly in proportion to it for long segments.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "λ̄_LT = √(W_y·f_y/M_cr)",
            "λ̄_LT ≤ λ̄_LT,0",
            "or   M_Ed/M_cr ≤ λ̄_LT,0²",
        ),
        assumptions=("M_cr is for the actual segment, loading and restraint conditions.",),
        limitations=(
            "If neither condition holds, use the buckling check of clause 6.3.2 (G-3104, G-3105).",
            "Beams with a continuously restrained compression flange, and hollow sections, are not susceptible "
            "in the first place.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-3301", "mechanical/G-3104", "mechanical/G-3105"),
        formula=_formula,
    )
)
