"""mechanical/R-2108 — Extra stirrups at the inner corner of a bent beam (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    BARS,
    SCOPE,
    STEEL,
    STIRRUP_STEEL,
    gb50010,
    stirrup_strength,
)

CALC_ID = "mechanical/R-2108"


def _formula(v, ctx):
    steel, loose, angle = v["tension_steel"], v["loose_steel"], v["corner_angle"]
    if loose is None:
        loose = steel
    if loose > steel * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: loose_steel must not be above tension_steel.",
            hint="It is the part of the bars that runs around the corner.",
        )
    fy, half = STEEL[v["steel"]][1], math.radians(angle / 2.0)
    first = 2.0 * fy * loose * math.cos(half)
    second = 0.7 * fy * steel * math.cos(half)
    force = max(first, second)
    fyv = stirrup_strength(v["stirrup_steel"])
    one = v["legs"] * math.pi * v["stirrup_diameter"] ** 2 / 4.0
    count = max(math.ceil(force / fyv / one * (1.0 - 1e-9)), 1)
    zone = v["height"] * math.tan(3.0 * math.radians(angle) / 8.0)
    if second > first * (1.0 + 1e-9):
        ctx.warn("least_force_governs", "The smallest force of the code decides: 35 % of the pull of all bars.")
    if angle < 160.0 and loose > 0.0:
        ctx.warn(
            "better_split_the_bars",
            "At such a sharp corner it is better to let the bars cross and anchor each in the pressed zone.",
        )
    result = {
        "needed_steel": force / fyv,
        "stirrup_count": float(count),
        "zone_length": zone,
        "outward_force": force / 1000.0,
        "loose_force": first / 1000.0,
        "least_force": second / 1000.0,
    }
    if count > 1:
        result["stirrup_distance"] = zone / (count - 1)
        if zone / (count - 1) < 50.0:
            ctx.warn(
                "stirrups_too_close",
                "The stirrups stand closer than 50 mm. Use thicker stirrups, more legs, or anchor more bars in the pressed zone.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Extra stirrups at the inner corner of a bent beam (GB/T 50010)",
        version="1.0.0",
        summary="Stirrups at the kink of a beam or stair whose tension bars run around the inner corner and want to break out, to GB/T 50010, 9.2.12.",
        keywords=(
            "kinked beam",
            "folded beam",
            "inner corner",
            "re-entrant corner",
            "extra stirrups",
            "stair",
            "GB 50010",
            "折梁",
            "内折角",
            "附加箍筋",
            "折线形梁",
            "楼梯梁",
        ),
        inputs=(
            positive("tension_steel", "Area of all tension bars at the corner.", "mm**2", "A_s"),
            not_negative(
                "loose_steel",
                "Area of the bars that run around the corner and are not anchored in the pressed zone. Left out, all bars do so.",
                "mm**2",
                "A_s1",
                False,
            ),
            Param(
                "corner_angle",
                "Angle between the two parts of the beam on the inner side. A straight beam has 180°.",
                unit="deg",
                symbol="α",
                hard_min=60.0,
                hard_max=179.0,
            ),
            positive("height", "Height of the beam at the corner.", "mm", "h"),
            BARS,
            STIRRUP_STEEL,
            positive("stirrup_diameter", "Diameter of the stirrups.", "mm", "d_v"),
            Param(
                "legs",
                "Legs of one set of stirrups.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
                default=2,
                default_reason="one closed stirrup",
            ),
        ),
        outputs=(
            Output("needed_steel", "Area of all extra stirrup legs.", "mm**2", "A_sv"),
            Output("stirrup_count", "Number of extra stirrups.", "1", "n_v"),
            Output("zone_length", "Length over which they stand, half on each side of the corner.", "mm", "s"),
            Output("stirrup_distance", "Distance between them.", "mm", "s_1"),
            Output("outward_force", "Force that wants to tear the bars out.", "kN", "N_s"),
            Output("loose_force", "Force of the bars that are not anchored.", "kN", "N_s1"),
            Output("least_force", "Smallest force that the code asks for.", "kN", "N_s2"),
        ),
        formulas=(
            "N_s1 = 2·f_y·A_s1·cos(α/2)",
            "N_s2 = 0.7·f_y·A_s·cos(α/2)",
            "N_s = max(N_s1, N_s2)",
            "A_sv = N_s/f_yv, f_yv ≤ 360 MPa",
            "s = h·tan(3·α/8)",
            "n_v = A_sv/(n·π·d_v²/4), rounded up, s_1 = s/(n_v − 1)",
        ),
        assumptions=(
            "The bars yield at the corner.",
            "The stirrups stand along the line that halves the corner angle, and their small slope is not counted.",
        ),
        limitations=(
            SCOPE,
            "The stirrups for shear come on top of these.",
            "Bars that are anchored in the pressed zone need their full anchorage length from the corner on.",
        ),
        sources=(gb50010("9.2.12", "Inner corner of a bent beam."),),
        related=(
            "mechanical/R-2102",
            "mechanical/R-2107",
            "mechanical/R-3501",
        ),
        formula=_formula,
    )
)
