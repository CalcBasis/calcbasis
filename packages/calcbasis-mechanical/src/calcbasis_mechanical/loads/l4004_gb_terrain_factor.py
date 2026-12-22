"""mechanical/L-4004 — terrain correction factor η of the height factor, GB 50009-2012 clauses 8.2.2 and 8.2.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-4004"

KAPPA = {"hill": 2.2, "escarpment": 1.4}
# terrain type -> (lower, upper) of the range the code gives
RANGES = {"valley_basin": (0.75, 0.85), "gorge_entrance": (1.20, 1.50)}
# distance from the coast km (upper bound) -> (lower, upper) of Table 8.2.3
OFFSHORE = ((40.0, (1.0, 1.0)), (60.0, (1.0, 1.1)), (100.0, (1.1, 1.2)))

GB_50009 = Source(
    title="GB 50009-2012, Load code for the design of building structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.2.2, expression (8.2.2), Figure 8.2.2; 8.2.3, Table 8.2.3",
    note="η_B = [1 + κ tanα (1 − z/2.5H)]² at the crest, κ = 2.2 for a hill and 1.4 for an escarpment, "
    "tanα not above 0.3, z not above 2.5H; η = 1 at the upwind foot A and at C (downwind foot of a hill, "
    "4d behind the crest of an escarpment), linear between; η = 0.75 to 0.85 in basins and valleys, 1.20 to "
    "1.50 at gorge entrances in line with the wind; 1.0, 1.0 to 1.1 and 1.1 to 1.2 for sea surface and "
    "islands under 40, 40 to 60 and 60 to 100 km from the coast. Read from the formula images of a public "
    "full-text copy of the 2012 edition (yuanlin8.com building code library).",
)
GB_55001 = Source(
    title="GB 55001-2021, General code for engineering structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="4.6.6",
    note="Terrain factor not less than 1.0 on hills and slopes, not less than 0.75 in closed basins and "
    "valleys, not less than 1.20 at gorge entrances in line with the wind, 1.0 otherwise. Read from a public "
    "full-text copy (yuanlin8.com building code library).",
)


def _crest(kind: str, slope: float, height: float, z: float, ctx) -> float:
    t = slope
    if slope > 0.3:
        t = 0.3
        ctx.warn("slope_capped", f"tanα = {slope:g} is above 0.3; 0.3 was used, as 8.2.2 asks.")
    zz = min(z, 2.5 * height)
    if z > 2.5 * height:
        ctx.warn("height_capped", f"z = {z:g} m is above 2.5H = {2.5 * height:g} m; 2.5H was used and η_B = 1.")
    return (1.0 + KAPPA[kind] * t * (1.0 - zz / (2.5 * height))) ** 2


def _formula(v, ctx):
    kind = v["terrain_type"]
    if kind in KAPPA:
        slope, H, z = v["upwind_slope"], v["hill_height"], v["height"]
        if slope is None or H is None or z is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a {kind} needs upwind_slope, hill_height and height.",
                hint="tanα is the slope of the windward side, H the height of the hill, z the height above the local ground.",
            )
        eta_b = _crest(kind, slope, H, z, ctx)
        x = v["distance_from_crest"]
        if x is None or x == 0.0:
            eta = eta_b
        else:
            d = H / slope
            if x < 0.0:
                span = d
            elif kind == "escarpment":
                span = 4.0 * d
            else:
                span = v["downwind_length"]
                if span is None:
                    raise CalcError(
                        "missing_input",
                        f"{CALC_ID}: behind the crest of a hill give downwind_length, the horizontal length d_2 "
                        "of the leeward slope.",
                        hint="For an escarpment the factor returns to 1 at 4d behind the crest.",
                    )
            if abs(x) >= span:
                eta = 1.0
            else:
                eta = eta_b + (1.0 - eta_b) * abs(x) / span
        return {"terrain_factor": eta, "terrain_factor_upper": eta, "crest_factor": eta_b}
    if kind in RANGES:
        low, high = RANGES[kind]
    elif kind == "offshore":
        dist = v["distance_from_coast"]
        if dist is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give distance_from_coast for sea surface and islands.",
                hint="Table 8.2.3 is by distance from the coast in km.",
            )
        for limit, rng in OFFSHORE:
            if dist < limit or (limit == 100.0 and dist <= limit):
                low, high = rng
                break
        else:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: Table 8.2.3 ends at 100 km from the coast. "
                "No result is returned.",
                hint="Farther offshore needs specific study.",
            )
    else:
        low = high = 1.0
    if high > low:
        ctx.warn(
            "range_given",
            f"The code gives η = {low:g} to {high:g} here; the result is the upper end and the lower end is also "
            "returned. Choose within the range by the site.",
        )
    return {"terrain_factor": high, "terrain_factor_upper": high, "terrain_factor_lower": low}


register(
    Calculation(
        id=CALC_ID,
        name="Terrain correction factor η (GB 50009)",
        version="1.0.0",
        summary=(
            "Terrain correction factor η that multiplies the height factor μ_z in GB 50009-2012 8.2.2 and "
            "8.2.3: on the crest of a hill or escarpment η_B = [1 + κ tanα (1 − z/2.5H)]², falling linearly "
            "to 1 at the foot; the ranges for basins and valleys and for gorge entrances; and the factors for "
            "sea surface and islands by distance from the coast. Ranges return both ends, with the upper "
            "end as the result."
        ),
        keywords=(
            "GB 50009",
            "GB 55001",
            "terrain correction factor",
            "topographic factor",
            "hill",
            "escarpment",
            "valley",
            "island",
            "Chinese wind load",
            "地形修正系数",
            "山峰",
            "山坡",
            "山间盆地",
            "谷口",
            "海岛",
            "国标风荷载",
        ),
        inputs=(
            Param(
                "terrain_type",
                "hill (isolated peak), escarpment (slope with a plateau behind), valley_basin (closed basin or "
                "valley), gorge_entrance (gorge or pass in line with the wind), offshore (sea surface and "
                "islands), flat.",
                kind="choice",
                choices=("hill", "escarpment", "valley_basin", "gorge_entrance", "offshore", "flat"),
            ),
            Param(
                "upwind_slope",
                "Slope tanα of the windward side of the hill or escarpment.",
                symbol="tanα",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "hill_height",
                "Height H of the hill or escarpment.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height z of the point considered above the local ground of the building.",
                unit="m",
                symbol="z",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "distance_from_crest",
                "Horizontal distance from the crest B: negative upwind, positive downwind. Optional: left out, the crest.",
                unit="m",
                symbol="x",
                required=False,
            ),
            Param(
                "downwind_length",
                "Horizontal length d_2 of the leeward slope of a hill (B to C).",
                unit="m",
                symbol="d_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "distance_from_coast",
                "Distance from the coast, for offshore sites.",
                unit="km",
                symbol="L",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("terrain_factor", "Terrain correction factor (upper end of a range).", "1", "η"),
            Output("terrain_factor_upper", "Upper end of the factor.", "1", "η_max", intermediate=True),
            Output(
                "terrain_factor_lower",
                "Lower end of the range, where the code gives one.",
                "1",
                "η_min",
                intermediate=True,
            ),
            Output("crest_factor", "Factor at the crest, for hills and escarpments.", "1", "η_B", intermediate=True),
        ),
        formulas=(
            "η_B = [1 + κ·tanα·(1 − z/(2.5·H))]², κ = 2.2 hill, 1.4 escarpment",
            "tanα not above 0.3, z not above 2.5H",
            "η = 1 at A and C, linear in between",
        ),
        assumptions=("A simple two-dimensional hill or escarpment across the wind, as Figure 8.2.2 shows.",),
        limitations=(
            "Complex terrain needs other data or a wind tunnel study, as the commentary says.",
            "Upwind of the crest the factor is interpolated over d = H/tanα with the actual slope.",
        ),
        sources=(GB_50009, GB_55001),
        related=("mechanical/L-4003", "mechanical/L-4005"),
        formula=_formula,
    )
)
