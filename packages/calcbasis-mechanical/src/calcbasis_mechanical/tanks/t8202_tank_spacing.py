"""mechanical/T-8202 — distance between two tanks for flammable liquids (29 CFR 1910.106)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive
from ._yard import CFR_NOTE, FOOT, GALLON, cfr1910

CALC_ID = "mechanical/T-8202"


def _formula(v, ctx):
    one, two = v["first_diameter"], v["second_diameter"]
    small, large = min(one, two), max(one, two)
    least = 3.0 * FOOT
    if v["service"] == "crude_production":
        biggest = v["largest_volume"]
        if biggest is None or biggest > 126000.0 * GALLON * (1.0 + 1e-9):
            raise CalcError(
                "missing_input" if biggest is None else "out_of_scope",
                f"{CALC_ID}: the rule for crude oil production needs tanks of at most 126,000 US gallons (477 m³).",
                hint="Give largest_volume, or use service = stable for larger tanks.",
            )
        by_sum, by_small = 0.0, 0.0
    elif v["service"] == "unstable":
        by_sum, by_small = (one + two) / 2.0, 0.0
    else:
        by_sum, by_small = (one + two) / 6.0, small / 2.0 if small < large / 2.0 else 0.0
    values = (least, by_sum, by_small)
    needed = max(values)
    result = {
        "needed_distance": needed,
        "governing": 1.0 + values.index(needed),
        "least_distance": least,
        "sum_rule": by_sum,
        "small_tank_rule": by_small,
        "centre_distance": needed + (one + two) / 2.0,
    }
    if v["distance"] is not None:
        result["utilization"] = 100.0 * needed / v["distance"]
        if v["distance"] < needed * (1.0 - 1e-9):
            ctx.warn("tanks_too_close", f"The tanks need {needed:.3g} m of clear distance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Distance between storage tanks for flammable liquids",
        version="1.0.0",
        summary="Smallest clear distance between two aboveground tanks for flammable liquids by 29 CFR 1910.106, for stable and unstable liquids and for crude oil production.",
        keywords=(
            "tank spacing flammable liquids",
            "distance between storage tanks",
            "shell to shell distance tanks",
            "one sixth sum of diameters",
            "1910.106 tank spacing",
            "储罐间距",
            "罐间防火距离",
            "储罐防火间距",
        ),
        inputs=(
            positive("first_diameter", "Diameter of one tank.", "m", "D_1"),
            positive("second_diameter", "Diameter of the tank next to it.", "m", "D_2"),
            Param(
                "service",
                "Stable liquid, unstable liquid, or crude oil at a production site away from built-up areas.",
                kind="choice",
                choices=("stable", "unstable", "crude_production"),
                default="stable",
                default_reason="usual case",
            ),
            positive(
                "largest_volume", "Volume of the larger tank, for crude oil production.", "m**3", "V", required=False
            ),
            positive("distance", "Clear distance that exists, for a check.", "m", "s", required=False),
        ),
        outputs=(
            Output("needed_distance", "Smallest clear distance from shell to shell.", "m", "s_req"),
            Output("governing", "Rule that counts: 1 least distance, 2 sum of diameters.", "1", "i"),
            Output("least_distance", "Distance that always counts, 3 ft.", "m", "s_1"),
            Output("sum_rule", "Distance from the sum of the diameters.", "m", "s_2"),
            Output("small_tank_rule", "Distance named for a tank much smaller than its neighbour.", "m", "s_3"),
            Output("centre_distance", "Distance of the tank centres for this.", "m", "e"),
            Output("utilization", "Needed over existing distance.", "percent", "η"),
        ),
        formulas=(
            "s_1 = 3 ft = 0.914 m",
            "s_2 = (D_1 + D_2)/6, for unstable liquids (D_1 + D_2)/2, for crude oil production 0",
            "s_3 = D_min/2 if D_min < D_max/2, otherwise 0; only for stable liquids",
            "s_req = max(s_1, s_2, s_3), e = s_req + (D_1 + D_2)/2, η = s_req/s",
        ),
        assumptions=("Both tanks stand above ground, side by side.",),
        limitations=(
            CFR_NOTE,
            "The distance for a much smaller tank is always shorter than the one from the sum of the diameters. Some read it as a relief. The page uses the longer one. Ask your authority before you use the shorter one.",
            "In three or more rows, or in an irregular pattern, the inner tanks need more room for fire fighting. The rule gives no number.",
            "A tank for liquefied petroleum gas needs at least 20 ft (6.1 m) to a tank for flammable liquids.",
            "Distances to property lines, roads and buildings are separate rules.",
        ),
        sources=(cfr1910("(b)(2)(ii)", "Spacing between aboveground tanks, items (a) to (f)."),),
        related=("mechanical/T-8201", "mechanical/T-1001"),
        formula=_formula,
    )
)
