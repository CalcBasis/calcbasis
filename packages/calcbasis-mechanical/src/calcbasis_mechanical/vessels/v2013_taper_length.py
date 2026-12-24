"""mechanical/V-2013 — taper transition between butt-welded sections of unequal thickness."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2013"
CODES = ("ASME_VIII_1", "GB_150")
ALIGNMENTS = ("one_side_flush", "centred")

RULES = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UW-9(c); GB/T 150.4-2024, 6.5.3 and Figure 7",
    license_status="method_cited",
    note="GB/T 150.4-2024 6.5.3 and Figure 7 were read on 2026-12-24 in the official online reading copy at "
    "openstd.samr.gov.cn: for a thinner plate up to 10 mm a taper is needed when the thickness difference exceeds 3 mm; "
    "above 10 mm, when it exceeds 30 % of the thinner plate or 5 mm; the taper length on each side is at least three "
    "times the offset on that side, and the tapered part must still meet the design strength. UW-9(c) is restated from "
    "memory, except that the threshold was found on 2026-12-22 quoted in an Eng-Tips thread: a taper of at least 3 to 1 "
    "where the sections differ by more than one quarter of the thinner one or 3.2 mm (1/8 in), whichever is less. The "
    "current edition of the ASME code was not read.",
)


def threshold(code: str, thin: float) -> float:
    """Largest thickness difference allowed without a taper, mm."""
    if code == "ASME_VIII_1":
        return min(thin / 4.0, 3.2)
    return 3.0 if thin <= 10.0 else min(0.3 * thin, 5.0)


def _formula(v, ctx):
    thick, thin = v["thicker_thickness"], v["thinner_thickness"]
    if thick < thin:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the thicker section ({thick:g} mm) is thinner than the thinner one ({thin:g} mm).",
            hint="Swap the two thicknesses.",
        )
    difference = thick - thin
    limit = threshold(v["code"], thin)
    offset = difference if v["alignment"] == "one_side_flush" else difference / 2.0
    length = v["taper_ratio"] * offset
    needed = difference > limit + 1.0e-9
    out = {
        "thickness_difference": difference,
        "difference_limit": limit,
        "offset_per_side": offset,
        "taper_length": length if needed else 0.0,
        "taper_length_if_made": length,
    }
    if needed:
        ctx.warn(
            "taper_required",
            f"The difference ({difference:g} mm) exceeds {limit:g} mm: taper the thicker section over at least "
            f"{length:g} mm on each tapered side.",
        )
    else:
        ctx.warn(
            "taper_not_required",
            f"The difference ({difference:g} mm) does not exceed {limit:g} mm: no taper is required by this rule.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Taper length at a butt joint between unequal thicknesses",
        version="1.1.0",
        summary=(
            "Whether a butt joint between two sections of different thickness needs a tapered transition "
            "under ASME VIII-1 or GB/T 150.4, and the minimum length of the taper for the offset on each side."
        ),
        keywords=(
            "taper transition",
            "unequal thickness",
            "3 to 1 taper",
            "UW-9",
            "butt joint offset",
            "削薄长度",
            "不等厚对接",
            "厚度差",
            "削边",
            "过渡段",
        ),
        inputs=(
            Param("code", "Rule to apply.", kind="choice", choices=CODES),
            Param(
                "thicker_thickness",
                "Thickness of the thicker section at the joint.",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thinner_thickness",
                "Thickness of the thinner section at the joint.",
                unit="mm",
                symbol="t_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "alignment",
                "How the two sections line up: one surface flush (all the offset on one side) or centre lines "
                "aligned (half on each side).",
                kind="choice",
                choices=ALIGNMENTS,
            ),
            Param(
                "taper_ratio",
                "Length of taper per unit of offset.",
                unit="1",
                symbol="n",
                default=3.0,
                default_reason="the minimum of 3 to 1 in both rules",
                hard_min=3.0,
                hard_max=10.0,
            ),
        ),
        outputs=(
            Output("taper_length", "Minimum taper length on each tapered side (0 if none is required).", "mm", "L"),
            Output("thickness_difference", "Thicker minus thinner.", "mm", "Δt"),
            Output("difference_limit", "Largest difference allowed without a taper.", "mm", "Δt_lim"),
            Output("offset_per_side", "Offset to be tapered on each side.", "mm", "y", intermediate=True),
            Output("taper_length_if_made", "Taper length if one is made anyway.", "mm", "L_0", intermediate=True),
        ),
        formulas=(
            "Δt = t_1 − t_2;  y = Δt (one side flush) or Δt/2 (centred)",
            "ASME VIII-1:  Δt_lim = min(t_2/4, 3.2 mm);  GB/T 150.4:  Δt_lim = 3 mm (t_2 ≤ 10 mm), min(0.3·t_2, 5 mm) (t_2 > 10 mm)",
            "L = n·y, n ≥ 3, when Δt > Δt_lim",
        ),
        assumptions=("The weld may lie in the taper or next to it, as the code allows.",),
        limitations=(
            "The required thickness must still be met everywhere in the taper; head-to-shell joints have "
            "further rules (skirt length, centre line offset) that are not covered.",
            "Fatigue or other service may call for a longer taper (4 to 1 is common).",
        ),
        sources=(RULES,),
        related=("mechanical/V-2002", "mechanical/V-1003", "mechanical/V-2014"),
        formula=_formula,
    )
)
