"""mechanical/C-9205 — Foundation depth in expansive soil (GB 50112)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50112, positive

CALC_ID = "mechanical/C-9205"
SCOPE = "Follows GB 50112-2013. Test the soil on site and use local records first."

# wetness coefficient and depth of weather influence in m (Table 5.2.12)
_DEPTH = ((0.6, 5.0), (0.7, 4.0), (0.8, 3.5), (0.9, 3.0))


def _formula(v, ctx):
    months = v["months"]
    result: dict[str, float] = {}
    if (months is None) == (v["wetness_factor"] is None):
        raise CalcError(
            "missing_input" if months is None else "invalid_value",
            f"{CALC_ID}: give either months or wetness_factor.",
            hint="months needs twelve rows from January to December.",
        )
    if months is None:
        wetness = v["wetness_factor"]
    else:
        warm = [(i, r) for i, r in enumerate(months) if r["temperature"] > 0.0]
        year = sum(r["evaporation"] for _, r in warm)
        if year <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: there is no evaporation in the months above 0 °C.",
                hint="Check the table.",
            )
        share = sum(r["evaporation"] for i, r in warm if i in (8, 9, 10, 11, 0, 1)) / year
        dry = sum(r["evaporation"] - r["rain"] for _, r in warm if r["evaporation"] > r["rain"])
        wetness = 1.152 - 0.726 * share - 0.00107 * dry
        result |= {"cold_half_share": share, "dry_surplus": dry}
        if wetness <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the climate gives no positive wetness coefficient.",
                hint="The formula is for the regions of the standard.",
            )
    if wetness < 0.6 * (1.0 - 1e-9):
        ctx.warn("very_dry", "The table starts at 0.6 with 5 m. In a drier climate the weather may reach deeper.")
    reach = _DEPTH[0][1]
    for (a, da), (b, db) in zip(_DEPTH, _DEPTH[1:], strict=False):
        if wetness > a:
            reach = da + (db - da) * (min(wetness, b) - a) / (b - a)
    strong = 0.45 * reach
    least = max(strong, 1.0)
    if v["site"] == "slope":
        angle, edge = v["slope_angle"], v["edge_distance"]
        if angle is None or edge is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a slope needs slope_angle and edge_distance.",
                hint="edge_distance runs from the outer edge of the base to the crest.",
            )
        degrees = angle
        if degrees > 14.0 * (1.0 + 1e-9) or edge < 5.0 * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the rule holds up to 14° and from 5 m to the crest.",
                hint="Steeper or nearer sites need a study of the slope.",
            )
        if degrees >= 5.0 * (1.0 - 1e-9) and edge <= 10.0:
            least = max(least, strong + (10.0 - edge) * math.tan(math.radians(angle)) + 0.30)
    result |= {"wetness_factor_used": wetness, "weather_depth": reach, "strong_depth": strong, "least_depth": least}
    if v["depth"] is not None:
        if v["depth"] < least * (1.0 - 1e-9):
            ctx.warn("too_shallow", f"The base needs to be {least:.4g} m deep.")
        if v["base_capacity"] is not None:
            if v["soil_unit_weight"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the capacity needs soil_unit_weight.",
                    hint="Mean unit weight above the base.",
                )
            result["corrected_capacity"] = v["base_capacity"] + v["soil_unit_weight"] * max(v["depth"] - 1.0, 0.0)
    elif v["base_capacity"] is not None:
        raise CalcError("missing_input", f"{CALC_ID}: base_capacity needs depth.", hint="Enter the depth of the base.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Foundation depth in expansive soil (GB 50112)",
        version="1.0.0",
        summary="Wetness coefficient from the climate, depth that the weather reaches, and least foundation depth in expansive soil on flat ground or on a slope, to GB 50112-2013, 5.2.3 to 5.2.6, 5.2.11 to 5.2.13.",
        keywords=(
            "footing in swelling clay",
            "how deep in swelling clay",
            "膨胀土上的基础",
            "expansive soil",
            "foundation depth",
            "active zone",
            "depth of weather influence",
            "wetness coefficient",
            "evaporation",
            "GB 50112",
            "膨胀土",
            "大气影响深度",
            "大气影响急剧层深度",
            "土的湿度系数",
            "基础埋深",
            "蒸发力",
            "干燥度",
            "坡地",
        ),
        inputs=(
            Param(
                "months",
                "Twelve rows from January to December, long-term means.",
                kind="table",
                min_rows=12,
                max_rows=12,
                required=False,
                fields=(
                    Param("evaporation", "Potential evaporation of the month.", unit="mm", symbol="E_i", hard_min=0.0),
                    Param("rain", "Rain of the month.", unit="mm", symbol="P_i", hard_min=0.0),
                    Param("temperature", "Mean temperature of the month.", unit="degC", symbol="T_i"),
                ),
            ),
            Param(
                "wetness_factor",
                "Wetness coefficient from local records, in place of months.",
                unit="1",
                symbol="ψ_w",
                hard_min=0.3,
                hard_max=1.0,
                required=False,
            ),
            Param("site", "flat: slope below 5°. slope: from 5° to 14°.", kind="choice", choices=("flat", "slope")),
            positive("slope_angle", "Angle of the slope.", "deg", "β", False),
            positive(
                "edge_distance",
                "Distance from the outer edge of the base to the crest of the slope.",
                "m",
                "l_p",
                False,
            ),
            positive("depth", "Depth of the base that you chose.", "m", "d", False),
            positive(
                "base_capacity",
                "Characteristic capacity of the soil from tests, for a corrected value.",
                "kPa",
                "f_ak",
                False,
            ),
            positive(
                "soil_unit_weight",
                "Mean unit weight above the base, below water the effective one.",
                "kN/m**3",
                "γ_m",
                False,
            ),
        ),
        outputs=(
            Output("wetness_factor_used", "Wetness coefficient of the soil.", "1", "ψ_u"),
            Output("weather_depth", "Depth that the weather reaches.", "m", "d_a"),
            Output("strong_depth", "Depth with strong and quick influence.", "m", "d_s"),
            Output("least_depth", "Least depth of the base.", "m", "d_min"),
            Output("cold_half_share", "Evaporation from September to February over that of the year.", "1", "α"),
            Output("dry_surplus", "Sum of evaporation less rain in the dry months.", "mm", "c"),
            Output("corrected_capacity", "Capacity with the depth of the base.", "kPa", "f_a"),
        ),
        formulas=(
            "ψ_u = 1.152 − 0.726·α − 0.00107·c",
            "d_a = 5.0, 4.0, 3.5, 3.0 m for ψ_u = 0.6, 0.7, 0.8, 0.9",
            "d_s = 0.45·d_a",
            "flat: d_min = max(d_s, 1 m)",
            "slope: d_min = d_s + (10 m − l_p)·tan(β) + 0.30 m",
            "f_a = f_ak + γ_m·(d − 1 m)",
        ),
        assumptions=(
            "Between the values of the table d_a is interpolated. Below 0.6 it stays 5 m and above 0.9 it stays 3 m.",
            "Months at or below 0 °C are left out. Dry months have more evaporation than rain.",
        ),
        limitations=(
            SCOPE,
            "The least depth of 1 m comes from a clause that GB 55003-2021 replaced in 2022; check the rules in force.",
            "The rule for slopes holds up to 14° and for 5 to 10 m to the crest. Beyond 10 m the flat rule is used.",
            "The largest pressure below the edge may reach 1.2·f_a.",
        ),
        sources=(
            gb50112(
                "5.2.3 to 5.2.6, 5.2.11 to 5.2.13",
                "Depth of the base, climate, weather depth and capacity. The example of the commentary was used as a check.",
            ),
        ),
        related=(
            "mechanical/C-9204",
            "mechanical/C-2101",
        ),
        formula=_formula,
    )
)
