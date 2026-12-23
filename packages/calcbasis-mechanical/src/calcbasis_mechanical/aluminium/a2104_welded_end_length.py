"""mechanical/A-2104 — buckling length of an aluminium strut with welded ends (GB 50429-2007)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, Source, register

from ._gb50429 import GB_NOTE, choice, gb50429, outside, positive

CALC_ID = "mechanical/A-2104"
# Euler column with both ends held sideways; the middle value is π/x with tan(x) = x.
FACTOR = {("fixed", "fixed"): 0.5, ("fixed", "pinned"): pi / 4.493409457909064, ("pinned", "pinned"): 1.0}


def _factor(one, two):
    if two == "free":
        return 2.0 if one == "fixed" else None
    return FACTOR[tuple(sorted((one, two)))]


def _formula(v, ctx):
    ends = [v["lower_end"], v["upper_end"]]
    plain = ["fixed" if end.startswith("fixed") else end for end in ends]
    softened = v["temper"] == "other"
    counted = ["pinned" if softened and end == "fixed_welded" else kind for end, kind in zip(ends, plain, strict=True)]
    before = _factor(*plain)
    after = _factor(*counted)
    if before is None:
        raise outside(CALC_ID, "a member that is pinned at one end and free at the other falls over.", "Hold one end.")
    if after is None:
        raise outside(
            CALC_ID,
            "the only end that holds the member is welded and counts as pinned.",
            "Bolt the foot, add a second support, or use temper O, F or T4.",
        )
    if after > before:
        ctx.warn("weld_counts_as_pin", "A welded end counts as pinned: the buckling length grows.")
    length = v["length"]
    out = {
        "effective_length": after * length,
        "length_factor": after,
        "factor_without_rule": before,
        "growth": after / before,
    }
    if v["radius_of_gyration"] is not None:
        out["slenderness"] = after * length * 1.0e3 / v["radius_of_gyration"]
    return out


END = "fixed_bolted for a stiff end without a weld, fixed_welded for a stiff end with one"
register(
    Calculation(
        id=CALC_ID,
        name="Buckling length of an aluminium strut with welded ends (GB 50429)",
        version="1.0.0",
        summary=(
            "Buckling length of an aluminium compression member by the rule of GB 50429-2007 that an end welded in a "
            "hardened temper counts as pinned, however stiff the joint is."
        ),
        keywords=(
            "aluminium column welded ends pinned",
            "effective length welded aluminum strut",
            "buckling length HAZ end connection",
            "铝合金 端部焊接 计算长度",
            "端部焊接构件 按铰接",
        ),
        inputs=(
            positive("length", "Length of the member between its supports.", "m", "l"),
            choice("lower_end", f"Lower end: pinned, {END}.", "pinned", "fixed_bolted", "fixed_welded"),
            choice("upper_end", f"Upper end: free, pinned, {END}.", "free", "pinned", "fixed_bolted", "fixed_welded"),
            choice(
                "temper", "Temper of the alloy: O, F or T4 lose nothing by welding, all others do.", "o_f_t4", "other"
            ),
            positive("radius_of_gyration", "Radius of gyration, for the slenderness.", "mm", "i", required=False),
        ),
        outputs=(
            Output("effective_length", "Buckling length.", "m", "l_0"),
            Output("length_factor", "Length factor with the rule for welded ends.", "1", "μ"),
            Output("slenderness", "Slenderness.", "1", "λ"),
            Output("factor_without_rule", "Length factor if the welds changed nothing.", "1", "μ_0", intermediate=True),
            Output("growth", "Growth of the buckling length by the rule.", "1", "r_μ", intermediate=True),
        ),
        formulas=(
            "l_0 = μ·l, λ = l_0/i",
            "μ = 0.5 (fixed, fixed), 0.699 (fixed, pinned), 1 (pinned, pinned), 2 (fixed, free)",
            "a fixed end with a weld counts as pinned unless the temper is O, F or T4",
            "r_μ = μ/μ_0",
        ),
        assumptions=(
            "The ends do not move sideways, except a free one.",
            "Theoretical length factors: a fixed end does not turn at all. Real joints give a little, so take a "
            "larger length if yours does.",
        ),
        limitations=(
            GB_NOTE,
            "For columns of frames use A-4402, for truss members A-2106.",
        ),
        sources=(
            gb50429("7.2.4 with commentary", "Welded ends count as pinned except in tempers O, F and T4."),
            Source(
                title="Elastic buckling of a straight bar (Euler cases)",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="Length factors from the differential equation of the bar; fixed-pinned from tan(x) = x.",
            ),
        ),
        related=("mechanical/A-2102", "mechanical/A-2106", "mechanical/A-4402"),
        formula=_formula,
    )
)
