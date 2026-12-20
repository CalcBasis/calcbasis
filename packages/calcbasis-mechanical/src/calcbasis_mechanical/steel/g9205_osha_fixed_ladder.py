"""mechanical/G-9205 — fixed ladders to OSHA 29 CFR 1910.23 and 1910.28(b)(9): geometry and fall protection."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9205"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
INCH = 25.4  # mm
FOOT = 304.8  # mm

RUNG_MIN, RUNG_MAX = 10.0 * INCH, 14.0 * INCH  # 1910.23(b)(2)
FIXED_WIDTH = 16.0 * INCH  # (b)(4)
BEHIND = 7.0 * INCH  # (d)(2)
RAIL_EXTENSION = 42.0 * INCH  # (d)(4)
SIDE_CLEARANCE = 15.0 * INCH  # (d)(13)(i), each side of the centreline
CLIMB_CLEARANCE = 30.0 * INCH  # (d)(13)(ii); 24 in with a deflector plate
CLIMB_CLEARANCE_DEFLECTOR = 24.0 * INCH
FALL_PROTECTION_HEIGHT = 24.0 * FOOT  # 1910.28(b)(9)(i)
REST_INTERVAL = 150.0 * FOOT  # 1910.28(b)(9)(ii)(B)

OSHA = Source(
    title="29 CFR 1910.23, Ladders, and 1910.28(b)(9), Fixed ladders (OSHA walking-working surfaces, 2016 rule)",
    license_status="public_domain",
    note="1910.23(b)(2) rungs, steps and cleats spaced not less than 10 in and not more than 14 in apart; (b)(4) "
    "minimum clear width 16 in on fixed ladders; (d)(2) 7 in clearance behind the rungs; (d)(4) side rails of "
    "through or side-step ladders extend at least 42 in above the landing; (d)(11) pitch not over 90 degrees; "
    "(d)(13)(i) 15 in clear on each side of the centreline without cage or well; (d)(13)(ii) 30 in clear on the "
    "climbing side, 24 in with deflector plates. 1910.28(b)(9)(i): fixed ladders extending more than 24 ft above a "
    "lower level: installed on and after 19 November 2018 need a personal fall arrest or ladder safety system; "
    "older ones may keep a cage or well until 18 November 2036, after which all need one; (b)(9)(ii)(B) rest "
    "platforms at intervals of at most 150 ft. US federal regulation, public domain.",
)


def _formula(v, ctx):
    fails = 0

    def check(ok, code, msg):
        nonlocal fails
        if not ok:
            fails += 1
            ctx.warn(code, msg)

    tol = 1e-9
    s = v["rung_spacing"]
    check(RUNG_MIN - tol <= s <= RUNG_MAX + tol, "rung_spacing_out_of_range",
          f"The rung spacing {s:.0f} mm is outside 10 in to 14 in (254 to 355.6 mm).")  # fmt: skip
    check(v["clear_width"] >= FIXED_WIDTH - tol, "too_narrow", "The clear width between side rails is below 16 in.")
    if v["clearance_behind"] is not None:
        check(
            v["clearance_behind"] >= BEHIND - tol, "too_close_behind", "The clearance behind the rungs is below 7 in."
        )
    if v["rail_extension"] is not None:
        check(v["rail_extension"] >= RAIL_EXTENSION - tol, "rails_too_short",
              "The side rails (or grab bars) extend less than 42 in above the landing.")  # fmt: skip
    if v["side_clearance"] is not None:
        check(v["side_clearance"] >= SIDE_CLEARANCE - tol, "side_clearance_too_small",
              "Without a cage or well, 15 in is needed on each side of the centreline.")  # fmt: skip
    if v["climbing_clearance"] is not None:
        need = CLIMB_CLEARANCE_DEFLECTOR if v["deflector_plate"] == "yes" else CLIMB_CLEARANCE
        check(v["climbing_clearance"] >= need - tol, "climbing_clearance_too_small",
              f"The climbing-side clearance is below {need / INCH:.0f} in.")  # fmt: skip

    height = v["ladder_height"]
    needs = height > FALL_PROTECTION_HEIGHT + tol
    rest = 0
    if needs:
        rest = max(0, math.ceil(height / REST_INTERVAL - tol) - 1)
        if v["installed"] == "after_2018_11_19":
            ctx.warn("fall_protection_required",
                     "Over 24 ft and installed on or after 19 November 2018: a personal fall arrest or ladder "
                     "safety system is required; a cage alone does not meet the rule.")  # fmt: skip
        else:
            ctx.warn("fall_protection_by_2036",
                     "Over 24 ft and installed before 19 November 2018: a cage or well may stay until 18 November "
                     "2036, when a personal fall arrest or ladder safety system becomes required.")  # fmt: skip
    return {
        "checks_failed": fails,
        "fall_protection_required": 1 if needs else 0,
        "rest_platforms": rest,
        "rungs": math.floor(height / s + tol) if height > 0 else 0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fixed ladder to OSHA 1910.23: rungs, clearances and fall protection",
        version="1.0.0",
        summary=(
            "Checks rung spacing, clear width, clearance behind the rungs, side rail extension and climbing-side "
            "clearances of a fixed ladder against the OSHA general-industry rule, and says whether a personal fall "
            "arrest or ladder safety system is required (over 24 ft) and how many rest platforms are needed."
        ),
        keywords=(
            "fixed ladder",
            "OSHA 1910.23",
            "ladder cage",
            "ladder safety system",
            "rung spacing",
            "直爬梯",
            "护笼",
        ),
        inputs=(
            Param("ladder_height", "Climb height above the lower level.", unit="mm", symbol="H", **_POS),
            Param("rung_spacing", "Rung spacing, centre to centre.", unit="mm", symbol="s", **_POS),
            Param("clear_width", "Clear width between the side rails.", unit="mm", symbol="b", **_POS),
            Param(
                "installed",
                "Installation date relative to 19 November 2018.",
                kind="choice",
                choices=("before_2018_11_19", "after_2018_11_19"),
                symbol="date",
                required=False,
                default="after_2018_11_19",
                default_reason="New ladder.",
            ),
            Param(
                "clearance_behind",
                "Clearance from the rung centreline to the wall or obstruction behind.",
                unit="mm",
                symbol="c_b",
                required=False,
                **_POS,
            ),
            Param(
                "rail_extension",
                "Extension of the side rails or grab bars above the landing.",
                unit="mm",
                symbol="e",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "side_clearance",
                "Clear width each side of the ladder centreline (no cage or well).",
                unit="mm",
                symbol="c_s",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "climbing_clearance",
                "Clearance on the climbing side, from the rung centreline.",
                unit="mm",
                symbol="c_c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "deflector_plate",
                "Whether deflector plates are fitted at an unavoidable obstruction.",
                kind="choice",
                choices=("no", "yes"),
                symbol="plate",
                required=False,
                default="no",
                default_reason="No obstruction.",
            ),
        ),  # fmt: skip
        outputs=(
            Output("checks_failed", "Number of geometric limits not met.", "1", "n_fail"),
            Output("fall_protection_required", "1 when the climb exceeds 24 ft.", "1", "PFAS"),
            Output("rest_platforms", "Rest platforms at no more than 150 ft intervals.", "1", "n_rest"),
            Output("rungs", "Approximate number of rungs, H/s.", "1", "n", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "10 in ≤ s ≤ 14 in,   b ≥ 16 in,   c_b ≥ 7 in,   e ≥ 42 in",
            "c_s ≥ 15 in each side,   c_c ≥ 30 in (24 in with deflector)",
            "H > 24 ft: fall arrest or ladder safety system,   n_rest = ⌈H/150 ft⌉ − 1",
        ),
        assumptions=("A through or side-step fixed ladder of rungs in a general-industry workplace.",),
        limitations=(
            "OSHA general industry (Part 1910) only; GB 4053.1 and EN ISO 14122-4 cage dimensions, the strength "
            "of rungs and rails, and step-across distances are not covered.",
        ),
        sources=(OSHA,),
        related=("mechanical/G-9203", "mechanical/G-9204"),
        formula=_formula,
    )
)
