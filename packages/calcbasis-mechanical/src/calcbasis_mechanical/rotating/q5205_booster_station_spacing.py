"""mechanical/Q-5205 — place and number of booster stations on a pipeline."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import LINE, scope_error

CALC_ID = "mechanical/Q-5205"


MAX_BOOSTERS = 100


def _formula(v, ctx):
    points = [(p["distance"], p["elevation"]) for p in v["profile"]]
    if points[0][0] != 0.0 or any(b[0] <= a[0] for a, b in zip(points, points[1:], strict=False)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the profile must start at distance 0 and its distances must rise.",
            hint="Give the points in the direction of the flow.",
        )
    slope, least = v["friction_slope"], v["least_head"]
    if v["station_head"] <= least:
        raise scope_error(
            CALC_ID, "the first station gives less than the least head.", "Raise the head of the station."
        )
    head = v["station_head"]
    largest, largest_at = head, 0.0
    places = []
    for (x0, z0), (x1, z1) in zip(points, points[1:], strict=False):
        x = x0
        fall = slope + (z1 - z0) / (x1 - x0)  # loss of head above the ground per km
        while True:
            end = head - fall * (x1 - x)
            if end >= least - 1e-9:
                break
            x += max(0.0, head - least) / fall
            if len(places) == MAX_BOOSTERS:
                raise scope_error(
                    CALC_ID, f"more than {MAX_BOOSTERS} boosters would be needed.", "Use a larger pipe or more head."
                )
            places.append(x)
            head = least + v["booster_head"]
            if head > largest:
                largest, largest_at = head, x
        head = end
        if head > largest:
            largest, largest_at = head, x1
    out = {"boosters": len(places), "end_head": head, "largest_head": largest, "largest_head_at": largest_at}
    if places:
        out.update(first_booster=places[0], last_booster=places[-1])
    if v["allowed_head"] is not None and largest > v["allowed_head"] * (1.0 + 1e-9):
        ctx.warn(
            "head_too_high",
            f"At {largest_at:.4g} km the pipe carries {largest:.4g} m, above the {v['allowed_head']:.4g} m allowed.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Place and number of booster stations on a pipeline",
        version="1.0.0",
        summary="Follows the hydraulic grade line of a long pipeline over the ground profile, finds where the pressure falls to the least allowed value, and sets booster stations there until the end is reached.",
        keywords=(
            "booster station",
            "hydraulic grade line",
            "long pipeline pumping",
            "pipeline profile",
            "intermediate pump station",
            "加压站",
            "水力坡降",
            "长距离输水",
            "中间泵站",
            "管线纵断面",
        ),
        inputs=(
            Param(
                "profile",
                "Ground points along the line with rising distance, first the pump station and last the end.",
                kind="table",
                fields=(
                    Param("distance", "Distance along the line.", unit="km", hard_min=0.0),
                    Param("elevation", "Height of the pipe there.", unit="m"),
                ),
                min_rows=2,
                max_rows=50,
            ),
            Param(
                "friction_slope",
                "Head lost per kilometre.",
                unit="m/km",
                symbol="i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "station_head",
                "Head above the ground after the first station.",
                unit="m",
                symbol="H_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "booster_head",
                "Head that each booster adds.",
                unit="m",
                symbol="H_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "least_head",
                "Least head above the ground anywhere on the line.",
                unit="m",
                symbol="h_min",
                hard_min=0.0,
            ),
            Param(
                "allowed_head",
                "Largest head above the ground that the pipe allows.",
                unit="m",
                symbol="h_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("boosters", "Booster stations needed.", "1", "n_b"),
            Output("first_booster", "Distance of the first booster.", "km", "x_1"),
            Output("last_booster", "Distance of the last booster.", "km", "x_n"),
            Output("end_head", "Head above the ground at the end.", "m", "h_e"),
            Output("largest_head", "Largest head above the ground on the line.", "m", "h_x"),
            Output("largest_head_at", "Distance of the largest head.", "km", "x_x"),
        ),
        formulas=(
            "h(x) = z(0) + H_1 + n·H_b − i·x − z(x)",
            "booster at h(x) = h_min",
            "h_x = max h(x) ≤ h_max",
        ),
        assumptions=(
            "The ground runs straight between the points.",
            "Flow, pipe size and friction per length are the same along the line.",
            "All boosters add the same head and take the water at the least head.",
        ),
        limitations=(
            "The head without flow is higher in valleys behind a closed valve: check it separately.",
            "Water hammer after a power failure often decides the wall and the place of the stations.",
            "A booster with a tank breaks the grade line and starts from the level of the tank.",
        ),
        sources=(LINE,),
        related=(
            "mechanical/P-320",
            "mechanical/P-304",
            "mechanical/P-501",
            "mechanical/P-341",
        ),
        formula=_formula,
    )
)
