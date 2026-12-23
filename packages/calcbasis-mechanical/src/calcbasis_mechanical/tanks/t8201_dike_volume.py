"""mechanical/T-8201 — volume and height of the dike around storage tanks (29 CFR 1910.106)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import optional_zero, plan_area, positive
from ._yard import CFR_NOTE, FOOT, cfr1910

CALC_ID = "mechanical/T-8201"


def _formula(v, ctx):
    length, width, run = v["inner_length"], v["inner_width"], v["wall_slope"]
    tanks = [(row["tank_diameter"], row["tank_volume"]) for row in v["tanks"]]
    biggest = max(range(len(tanks)), key=lambda i: tanks[i][1])
    boil = v["boilover_crude"] == "yes"
    others = sum(plan_area(d) for i, (d, _) in enumerate(tanks) if boil or i != biggest)
    footprint = sum(plan_area(d) for d, _ in tanks)
    if footprint >= length * width:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tanks cover more ground than the dike encloses.",
            hint="inner_length and inner_width are the inside size at the foot of the walls.",
        )
    needed = v["volume_factor"] * tanks[biggest][1]

    def gross(h):
        return length * width * h + run * (length + width) * h**2 + 4.0 / 3.0 * run**2 * h**3

    def net(h):
        return gross(h) - others * h

    low, high = 0.0, 1.0
    while net(high) < needed:
        high *= 2.0
        if high > 1e4:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: no sensible wall holds this volume.", hint="Check volumes and units."
            )
    for _ in range(200):
        middle = (low + high) / 2.0
        low, high = (middle, high) if net(middle) < needed else (low, middle)
    least = high + v["freeboard"]
    height = v["wall_height"] if v["wall_height"] is not None else least
    level = height - v["freeboard"]
    if level <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the freeboard is as high as the wall.", hint="Use a higher wall.")
    if level < high * (1.0 - 1e-9):
        ctx.warn("dike_too_small", "The dike cannot hold the liquid of the largest tank.")
    if height > 6.0 * FOOT * (1.0 + 1e-9):
        ctx.warn("dike_too_high", "29 CFR 1910.106 limits the average wall height to 6 ft (1.83 m) above the inside.")
    return {
        "utilization": 100.0 * needed / net(level),
        "needed_volume": needed,
        "net_volume": net(level),
        "gross_volume": gross(level),
        "deducted_volume": others * level,
        "least_height": least,
        "used_height": height,
        "water_force": 0.5 * v["specific_gravity"] * 9.80665 * height**2,
        "largest_tank": float(biggest + 1),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Dike volume and wall height around storage tanks",
        version="1.0.0",
        summary="Volume that a dike holds around one or more tanks, without the space that the other tanks take, against the largest tank, and the smallest wall height, by 29 CFR 1910.106.",
        keywords=(
            "tank dike volume",
            "secondary containment volume tank farm",
            "bund wall height",
            "containment capacity largest tank",
            "1910.106 dike",
            "防火堤有效容积",
            "防火堤高度",
            "围堰容积",
        ),
        inputs=(
            positive("inner_length", "Inside length at the foot of the walls.", "m", "L"),
            positive("inner_width", "Inside width at the foot of the walls.", "m", "B"),
            optional_zero(
                "wall_slope",
                "Inner face of the wall: run over rise, 0 for a vertical wall.",
                None,
                "s",
                "vertical wall",
                hard_max=5.0,
            ),
            Param(
                "tanks",
                "Tanks inside the dike.",
                kind="table",
                min_rows=1,
                max_rows=100,
                fields=(
                    positive("tank_diameter", "Diameter of the tank.", "m", "d_i"),
                    positive("tank_volume", "Largest amount of liquid that can flow out.", "m**3", "V_i"),
                ),
            ),
            positive("wall_height", "Height of the wall, if it is chosen already.", "m", "H_d", required=False),
            optional_zero(
                "freeboard", "Height kept free, for example for rain or foam.", "m", "h_f", "no freeboard given"
            ),
            Param(
                "volume_factor",
                "Factor on the volume of the largest tank.",
                symbol="f",
                default=1.0,
                default_reason="29 CFR 1910.106; local rules often ask for 1.1",
                hard_min=0.1,
                hard_max=3.0,
            ),
            Param(
                "boilover_crude",
                "Crude oil in fixed roof tanks that can boil over? Then all tanks are deducted.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="no boilover",
            ),
            positive(
                "specific_gravity",
                "Specific gravity of the liquid, for the push on the wall.",
                None,
                "G",
                required=False,
                default=1.0,
                default_reason="water",
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("utilization", "Needed over existing volume.", "percent", "η"),
            Output("needed_volume", "Volume that must fit in.", "m**3", "V_req"),
            Output("net_volume", "Volume that fits in.", "m**3", "V_n"),
            Output("gross_volume", "Volume of the empty dike up to this level.", "m**3", "V_g"),
            Output("deducted_volume", "Space that tanks take away.", "m**3", "V_d"),
            Output("least_height", "Smallest wall height, with freeboard.", "m", "H_min"),
            Output("used_height", "Wall height that the results use.", "m", "H"),
            Output("water_force", "Push on one metre of a vertical wall, filled to the top.", "kN/m", "F_w"),
            Output("largest_tank", "Row of the largest tank.", "1", "i"),
        ),
        formulas=(
            "V_req = f·max(V_i), h = H − h_f",
            "V_g = L·B·h + s·(L + B)·h² + 4/3·s²·h³",
            "V_d = h·Σ π/4·d_i² over all tanks but the largest; for boilover crude over all tanks",
            "V_n = V_g − V_d, η = V_req/V_n, H_min = h_f + the level h at which V_n = V_req",
            "F_w = G·1000·g·H²/2",
        ),
        assumptions=(
            "The ground inside is level, the dike is a rectangle and the tanks stand upright on the ground.",
            "The largest tank is the one that leaks. It may stay full of liquid up to the level in the dike.",
        ),
        limitations=(
            CFR_NOTE,
            "Pipe racks, foundations, inner walls and steps take more space away.",
            "Earth walls of 3 ft or more need a flat top at least 2 ft wide, and the wall must be liquid tight.",
            "Distances to buildings and property lines are separate rules.",
        ),
        sources=(
            cfr1910(
                "(b)(2)(vii)(c)",
                "Volume of the largest tank, deduction of the other tanks below the height of the dike, and the 6 ft limit.",
            ),
        ),
        related=("mechanical/T-8202", "mechanical/T-1001", "mechanical/T-1002"),
        formula=_formula,
    )
)
