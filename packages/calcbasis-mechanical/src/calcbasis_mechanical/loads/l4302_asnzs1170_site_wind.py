"""mechanical/L-4302 — site wind speed and design pressure, AS/NZS 1170.2:2011."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-4302"
SHIELD = ((1.5, 0.7), (3.0, 0.8), (6.0, 0.9), (12.0, 1.0))


def _shielding(v, ctx):
    keys = ("shielding_count", "shielding_height", "shielding_breadth")
    given = [v[k] is not None for k in keys]
    if not any(given):
        return 1.0, None
    if not all(given):
        raise CalcError("missing_input", f"{CALC_ID}: shielding needs the number, height and breadth of the buildings upwind.", hint="Leave all three out for no shielding.")  # fmt: skip
    if v["shielding_height"] < v["height"]:
        raise CalcError("invalid_value", f"{CALC_ID}: buildings lower than the reference height give no shielding.", hint="Count only buildings at least as high as height.")  # fmt: skip
    spacing = v["height"] * (10.0 / v["shielding_count"] + 5.0)
    s = spacing / sqrt(v["shielding_height"] * v["shielding_breadth"])
    if s <= SHIELD[0][0]:
        return SHIELD[0][1], s
    for (s0, m0), (s1, m1) in zip(SHIELD[:-1], SHIELD[1:], strict=True):
        if s <= s1:
            return m0 + (m1 - m0) * (s - s0) / (s1 - s0), s
    return 1.0, s


def _tall(v, ctx, ms):
    if ms < 1.0 and v["height"] > 25.0:
        ctx.warn("shielding_of_a_tall_building", "The 2021 edition gives no shielding (M_s = 1) to a structure above 25 m. Leave the buildings upwind out to follow it.")  # fmt: skip


def _hill(v, ctx):
    if v["hill_type"] == "none":
        return 1.0
    height, upwind, x = v["hill_height"], v["half_height_distance"], v["crest_distance"]
    if height is None or upwind is None:
        raise CalcError("missing_input", f"{CALC_ID}: a hill needs hill_height and half_height_distance.", hint="L_u runs from the crest upwind to half the height.")  # fmt: skip
    slope = height / (2.0 * upwind)
    if slope < 0.05:
        ctx.warn("gentle_hill", "The slope H/(2 L_u) is below 0.05: the hill has no effect.")
        return 1.0
    l1 = max(0.36 * upwind, 0.4 * height)
    downwind = v["crest_side"] == "downwind"
    l2 = (10.0 if v["hill_type"] == "escarpment" and downwind else 4.0) * l1
    share = max(1.0 - x / l2, 0.0)
    if v["separation_zone"] == "yes":
        if slope <= 0.45:
            raise CalcError("conflicting_inputs", f"{CALC_ID}: a separation zone needs H/(2 L_u) above 0.45, here {slope:.3g}.", hint="Set separation_zone to no.")  # fmt: skip
        return 1.0 + 0.71 * share
    if slope > 0.45:
        ctx.warn("steep_hill", "The slope is above 0.45: inside the separation zone near the crest set separation_zone to yes.")  # fmt: skip
    return 1.0 + height / (3.5 * (v["height"] + l1)) * share


def _formula(v, ctx):
    ms, parameter = _shielding(v, ctx)
    _tall(v, ctx, ms)
    mh = _hill(v, ctx)
    lee = v["lee_multiplier"]
    if v["high_site"] == "yes" and v["site_elevation"] > 500.0:
        mt = mh * lee * (1.0 + 0.00015 * v["site_elevation"])
    else:
        mt = max(mh, lee)
    site = v["regional_speed"] * v["direction_multiplier"] * v["terrain_height_multiplier"] * ms * mt
    least = 0.0
    if v["limit_state"] == "ultimate":
        least = 30.0 if v["design_life"] == "above_5_years" else 25.0
    design = max(site, least)
    if site < least:
        ctx.warn("least_speed", f"The design wind speed is raised to {least:g} m/s (2.3).")
    pressure = 0.5 * 1.2 * design**2 / 1000.0
    out = {
        "site_wind_speed": site,
        "design_wind_speed": design,
        "velocity_pressure": pressure,
        "shielding_multiplier": ms,
        "topographic_multiplier": mt,
        "hill_multiplier": mh,
    }
    if parameter is not None:
        out["shielding_parameter"] = parameter
    if v["shape_factor"] is not None:
        out["wind_pressure"] = pressure * v["shape_factor"] * v["dynamic_factor"]
    return out


def _opt(name, text, symbol, unit="m"):
    return Param(name, text, unit=unit, symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Site wind speed and wind pressure (AS/NZS 1170.2:2011)",
        version="1.0.1",
        summary="Site wind speed from the regional speed with the direction, terrain, shielding and topographic multipliers, and the design wind pressure, to the Australian and New Zealand standard AS/NZS 1170.2:2011.",
        keywords=(
            "AS/NZS 1170.2",
            "Australian wind load",
            "New Zealand wind load",
            "site wind speed Vsit",
            "terrain height multiplier Mz,cat",
            "shielding multiplier Ms",
            "hill shape multiplier Mh",
            "topographic multiplier Mt",
            "澳大利亚风荷载",
            "澳新规范 风荷载",
            "新西兰 风荷载",
        ),
        inputs=(
            Param(
                "regional_speed",
                "Regional 3 s gust wind speed V_R for the annual probability needed.",
                unit="m/s",
                symbol="V_R",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=120.0,
            ),
            Param(
                "direction_multiplier",
                "Wind direction multiplier M_d.",
                symbol="M_d",
                default=1.0,
                default_reason="The largest value: any direction.",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "terrain_height_multiplier",
                "Terrain and height multiplier M_z,cat from Table 4.1 for the height and the terrain category.",
                symbol="M_z",
                hard_min=0.5,
                hard_max=1.5,
            ),
            Param(
                "height",
                "Reference height: usually the average roof height.",
                unit="m",
                symbol="z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "shielding_count",
                "Buildings upwind in a 45° sector within 20 times the height, at least as high as the reference height.",
                symbol="n_s",
                required=False,
                hard_min=1.0,
                whole=True,
            ),
            _opt("shielding_height", "Average roof height of those buildings.", "h_s"),
            _opt("shielding_breadth", "Average breadth of those buildings across the wind.", "b_s"),
            Param(
                "hill_type",
                "Ground form: none, hill or ridge, or escarpment.",
                kind="choice",
                choices=("none", "hill_or_ridge", "escarpment"),
                default="none",
                default_reason="Flat ground.",
            ),
            _opt("hill_height", "Height of the hill, ridge or escarpment.", "H"),
            _opt("half_height_distance", "Distance upwind from the crest to half the height.", "L_u"),
            Param(
                "crest_distance",
                "Horizontal distance of the structure from the crest.",
                unit="m",
                symbol="x",
                default=0.0,
                default_reason="On the crest, the worst place.",
                hard_min=0.0,
            ),
            Param(
                "crest_side",
                "Side of the crest where the structure stands.",
                kind="choice",
                choices=("upwind", "downwind"),
                default="downwind",
                default_reason="The effect reaches farther behind an escarpment.",
            ),
            Param(
                "separation_zone",
                "The point lies in the separation zone of a steep hill (H/(2 L_u) above 0.45).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Most hills are not that steep.",
            ),
            Param(
                "lee_multiplier",
                "Lee multiplier of the New Zealand lee zones.",
                symbol="M_lee",
                default=1.0,
                default_reason="Outside the lee zones.",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "high_site",
                "The site is in New Zealand or Tasmania, where ground above 500 m raises the wind speed.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Mainland Australia.",
            ),
            Param(
                "site_elevation",
                "Elevation of the site above sea level.",
                unit="m",
                symbol="E",
                default=0.0,
                default_reason="No effect below 500 m.",
                hard_min=0.0,
                hard_max=4000.0,
            ),
            Param(
                "limit_state",
                "Ultimate or serviceability; the ultimate state has a least design speed.",
                kind="choice",
                choices=("ultimate", "serviceability"),
                default="ultimate",
                default_reason="Loads for strength.",
            ),
            Param(
                "design_life",
                "Design life of the structure.",
                kind="choice",
                choices=("above_5_years", "up_to_5_years"),
                default="above_5_years",
                default_reason="A permanent structure.",
            ),
            Param(
                "shape_factor",
                "Aerodynamic shape factor C_fig from section 5 or the appendices, with its sign.",
                symbol="C_fig",
                required=False,
            ),
            Param(
                "dynamic_factor",
                "Dynamic response factor C_dyn from section 6.",
                symbol="C_dyn",
                default=1.0,
                default_reason="The structure is not sensitive to wind.",
                hard_min=0.5,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("site_wind_speed", "Site wind speed.", "m/s", "V_sit"),
            Output("design_wind_speed", "Design wind speed.", "m/s", "V_des"),
            Output("velocity_pressure", "Pressure of the design wind speed.", "kPa", "q"),
            Output("wind_pressure", "Design wind pressure.", "kPa", "p"),
            Output("shielding_multiplier", "Shielding multiplier.", "1", "M_s"),
            Output("shielding_parameter", "Shielding parameter.", "1", "s", True),
            Output("topographic_multiplier", "Topographic multiplier.", "1", "M_t"),
            Output("hill_multiplier", "Hill shape multiplier.", "1", "M_h", True),
        ),
        formulas=(
            "V_sit = V_R M_d M_z M_s M_t",
            "V_des = max(V_sit, 30 m/s), 25 m/s for a design life up to 5 years",
            "p = 0.5 · 1.2 V_des² C_fig C_dyn",
            "s = h (10/n_s + 5)/√(h_s b_s); M_s = 0.7 (s ≤ 1.5), 0.8 (3), 0.9 (6), 1.0 (≥ 12)",
            "M_h = 1 + H/(3.5 (z + L_1)) (1 − x/L_2), L_1 = max(0.36 L_u, 0.4 H), L_2 = 4 L_1, 10 L_1 behind an escarpment",
            "separation zone: M_h = 1 + 0.71 (1 − x/L_2)",
            "M_t = max(M_h, M_lee); New Zealand and Tasmania above 500 m: M_t = M_h M_lee (1 + 0.00015 E)",
        ),
        assumptions=(
            "The multipliers belong to the same wind direction.",
            "The height of the structure for the shielding is the reference height.",
        ),
        limitations=(
            "The tables of regional speeds, direction multipliers, terrain multipliers and shape factors are not included.",
            "Find the largest speed within 45° of each face of the building.",
            "No shielding applies where the ground upwind rises or falls by more than 0.2.",
            "The 2021 edition takes the shielding multiplier as 1 for structures above 25 m; the page warns there.",
        ),
        sources=(
            Source(
                title="AS/NZS 1170.2:2011 Structural design actions, Part 2: Wind actions",
                publisher="Standards Australia and Standards New Zealand",
                license_status="method_cited",
                section="2.2 to 2.4, 4.3, 4.4",
                note="Site and design wind speeds, pressure, shielding and topographic multipliers.",
            ),
        ),
        related=("mechanical/L-4301", "mechanical/L-4310", "mechanical/L-2007"),
        formula=_formula,
    )
)
