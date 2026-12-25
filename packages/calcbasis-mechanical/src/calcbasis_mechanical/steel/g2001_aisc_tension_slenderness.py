"""mechanical/G-2001 — suggested slenderness limit of tension members, AISC 360 D1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2001"
LIMIT = 300.0
KINDS = ("member", "rod_or_hanger")

AISC_D1 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, section D1, with Commentary section D1",
    publisher="AISC",
    license_status="method_cited",
    section="D1 and its User Note",
    note="There is no maximum slenderness limit for tension members; the User Note suggests that L/r of the "
    "member as fabricated preferably does not exceed 300, not applying to rods or hangers in tension. "
    "The Commentary says the limit is advisory, for handling and to avoid slapping or vibration, and "
    "that for single angles r about the z axis gives the largest L/r. Method cited; text not "
    "reproduced. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January "
    "2025) on 2026-12-25.",
)


def _formula(v, ctx):
    length, r = v["length"], v["radius_of_gyration"]
    slender = length / r
    out = {"slenderness": slender}
    if v["member_kind"] == "rod_or_hanger":
        ctx.warn(
            "no_limit_for_rods",
            "The suggested limit of 300 does not apply to rods or hangers in tension; L/r is reported only.",
        )
        return out
    out["suggested_limit"] = LIMIT
    out["ratio"] = slender / LIMIT
    out["minimum_radius"] = length / LIMIT
    out["maximum_length"] = LIMIT * r
    if slender > LIMIT:
        ctx.warn(
            "over_suggested_limit",
            f"L/r = {slender:.0f} is above the suggested 300. This is advisory, not a strength requirement.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Suggested slenderness limit of tension members (AISC 360 D1)",
        version="1.1.0",
        summary=(
            "Slenderness L/r of a tension member compared with the limit of 300 that the User Note to AISC 360 "
            "section D1 suggests, with the smallest radius of gyration and the longest length that meet it. The "
            "limit is advisory (handling, slapping and vibration) and does not apply to rods or hangers; for a "
            "single angle use r about the z axis. For GB 50017 limits see G-2307."
        ),
        keywords=(
            "AISC 360",
            "D1",
            "tension member",
            "slenderness limit",
            "L/r 300",
            "tie",
            "radius of gyration",
            "美标",
            "受拉构件",
            "长细比限值",
            "容许长细比",
            "拉杆",
        ),
        inputs=(
            Param(
                "length",
                "Length of the tension member between points of lateral support.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "radius_of_gyration",
                "Smallest radius of gyration of the section; for a single angle, r about the z (principal minor) axis.",
                unit="mm",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "member_kind",
                "member: a tension member of rolled or built-up shape, to which the suggestion applies. "
                "rod_or_hanger: a rod or hanger in tension, to which it does not apply.",
                kind="choice",
                choices=KINDS,
                default="member",
                default_reason="the suggestion is written for ordinary tension members",
            ),
        ),  # fmt: skip
        outputs=(
            Output("slenderness", "Slenderness ratio L/r.", "1", "L/r"),
            Output("suggested_limit", "Suggested upper limit of L/r.", "1", "(L/r)_max"),
            Output("ratio", "(L/r) divided by the suggested limit.", "1"),
            Output("minimum_radius", "Smallest radius of gyration that meets the limit, L/300.", "mm", "r_min"),
            Output("maximum_length", "Longest length that meets the limit, 300·r.", "mm", "L_max"),
        ),  # fmt: skip
        formulas=(
            "L/r ≤ 300   (suggested, D1 User Note; not for rods or hangers)",
            "r_min = L/300;   L_max = 300·r",
        ),
        assumptions=("The member is designed on the basis of tension.",),
        limitations=(
            "Advisory only: AISC 360 sets no maximum slenderness for tension members, and the tensile strength "
            "checks of section D2 are separate.",
            "Members that can go into compression under any load combination need the compression rules.",
        ),
        sources=(AISC_D1,),
        related=("mechanical/G-2307", "mechanical/G-2002"),
        formula=_formula,
    )
)
