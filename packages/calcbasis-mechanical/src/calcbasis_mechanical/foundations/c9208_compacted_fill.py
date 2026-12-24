"""mechanical/C-9208 — Compaction of fill below a foundation (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, positive

CALC_ID = "mechanical/C-9208"
SCOPE = "Follows GB 50007-2011, 6.3. It covers fill placed and rolled in layers."
# least compaction degree in the main bearing zone and below it (Table 6.3.7)
_LEAST = {"masonry_or_frame": (0.97, 0.95), "bent_frame": (0.96, 0.94)}


def _formula(v, ctx):
    zone = v["zone"]
    if zone == "floor_or_above_base":
        needed = 0.94
    elif v["structure"] is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: this zone needs structure.", hint="Kind of the building on the fill."
        )
    else:
        needed = _LEAST[v["structure"]][0 if zone == "main_zone" else 1]
    best = v["optimum_water"]
    largest = v["largest_dry_density"]
    if best is None and v["plastic_limit"] is not None:
        if v["soil"] == "silt":
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: for silt the plastic limit gives no optimum water content.",
                hint="Enter optimum_water, usually 14 to 18 %.",
            )
        best = v["plastic_limit"] + 2.0
    if largest is None:
        if v["soil"] is None or v["specific_gravity"] is None or best is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: without largest_dry_density give soil, specific_gravity and the water content.",
                hint="For gravel and crushed rock take 2.1 to 2.2 t/m³ as largest_dry_density.",
            )
        eta = 0.96 if v["soil"] == "silty_clay" else 0.97
        largest = eta * v["specific_gravity"] / (1.0 + 0.01 * best * v["specific_gravity"])
        ctx.warn("estimated_density", "The largest dry density is an estimate. Do a compaction test before the work.")
    result = {"needed_degree": needed, "needed_dry_density": needed * largest, "largest_density_used": largest}
    if best is not None:
        result |= {"optimum_water_used": best, "least_water": max(best - 2.0, 0.0), "most_water": best + 2.0}
    dry = v["field_dry_density"]
    if v["field_wet_density"] is not None:
        if dry is not None:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: give only one field density.", hint="field_wet_density needs field_water."
            )
        if v["field_water"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: field_wet_density needs field_water.", hint="Water content of the sample."
            )
        dry = v["field_wet_density"] / (1.0 + v["field_water"] / 100.0)
    if dry is not None:
        degree = dry / largest
        result |= {"field_degree": degree, "field_dry_density_used": dry}
        if degree < needed * (1.0 - 1e-9):
            ctx.warn("too_loose", f"The fill reaches {degree:.4g}, less than {needed:.4g}.")
    if best is not None and v["field_water"] is not None and abs(v["field_water"] - best) > 2.0 + 1e-9:
        ctx.warn("water_content", "The water content is more than 2 % away from the best one.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Compaction of fill below a foundation (GB 50007)",
        version="1.0.0",
        summary="Required compaction degree and dry density of a fill, water content for the compaction, the largest dry density when there is no test, and the check of a field density, to GB 50007-2011, 6.3.7 and 6.3.8.",
        keywords=(
            "dense enough fill below a floor",
            "fill below my floor",
            "房心回填土",
            "compacted fill",
            "engineered fill",
            "compaction degree",
            "dry density",
            "optimum water content",
            "maximum dry density",
            "field density",
            "GB 50007",
            "压实填土",
            "压实系数",
            "控制干密度",
            "最大干密度",
            "最优含水量",
            "回填土",
            "填土地基",
            "现场压实度",
        ),
        inputs=(
            Param(
                "zone",
                "Where the fill lies. main_zone: main bearing zone of the ground. below_main_zone: deeper. floor_or_above_base: below floor slabs or beside and above the base.",
                kind="choice",
                choices=("main_zone", "below_main_zone", "floor_or_above_base"),
            ),
            Param(
                "structure",
                "Building on the fill. bent_frame: single-storey hall with columns and hinged roof girders (排架).",
                kind="choice",
                choices=("masonry_or_frame", "bent_frame"),
                required=False,
            ),
            positive("largest_dry_density", "Largest dry density from a compaction test.", "t/m**3", "ρ_dmax", False),
            Param(
                "soil",
                "Soil of the fill, for the estimate without a test.",
                kind="choice",
                choices=("silty_clay", "silt"),
                required=False,
            ),
            positive("specific_gravity", "Specific gravity of the grains.", "1", "d_s", False),
            Param(
                "optimum_water",
                "Optimum water content.",
                unit="percent",
                symbol="w_op",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "plastic_limit",
                "Plastic limit, for silty clay without a test.",
                unit="percent",
                symbol="w_p",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            positive("field_dry_density", "Dry density measured in the fill.", "t/m**3", "ρ_d", False),
            positive(
                "field_wet_density", "Wet density measured in the fill, in place of the dry one.", "t/m**3", "ρ", False
            ),
            Param(
                "field_water",
                "Water content measured in the fill.",
                unit="percent",
                symbol="w",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
        ),
        outputs=(
            Output("needed_degree", "Least compaction degree.", "1", "λ_c"),
            Output("needed_dry_density", "Dry density that the fill needs.", "t/m**3", "ρ_dc"),
            Output("largest_density_used", "Largest dry density that was used.", "t/m**3", "ρ_u"),
            Output("optimum_water_used", "Optimum water content.", "percent", "w_u"),
            Output("least_water", "Least water content for the compaction.", "percent", "w_min"),
            Output("most_water", "Largest water content for the compaction.", "percent", "w_max"),
            Output("field_degree", "Compaction degree of the fill.", "1", "λ_f"),
            Output("field_dry_density_used", "Dry density of the fill.", "t/m**3", "ρ_df"),
        ),
        formulas=(
            "λ_c = 0.97 masonry or frame, 0.96 bent frame; below the main zone 0.95 and 0.94",
            "below floors and above the base: λ_c = 0.94",
            "ρ_u = η_c·ρ_w·d_s/(1 + 0.01·w_u·d_s), η_c = 0.96 silty clay, 0.97 silt",
            "w_u = w_p + 2 % for silty clay",
            "ρ_dc = λ_c·ρ_u",
            "ρ_df = ρ/(1 + 0.01·w), λ_f = ρ_df/ρ_u",
        ),
        assumptions=("Density of water 1.0 t/m³.",),
        limitations=(
            SCOPE,
            "Test the fill in every layer. One check says nothing about the layers below.",
            "The capacity of the fill comes from load tests on site.",
            "Expansive soil, frozen soil and soil with much organic matter must not be used as fill.",
        ),
        sources=(gb50007("6.3.7, 6.3.8", "Compaction degree, water content and estimated largest dry density."),),
        related=(
            "mechanical/C-9301",
            "mechanical/C-2101",
            "mechanical/C-1105",
        ),
        formula=_formula,
    )
)
