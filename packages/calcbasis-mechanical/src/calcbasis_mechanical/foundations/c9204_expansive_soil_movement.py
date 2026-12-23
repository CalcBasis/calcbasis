"""mechanical/C-9204 — Swelling and shrinkage of expansive soil below a foundation (GB 50112)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50112, positive

CALC_ID = "mechanical/C-9204"
SCOPE = "Follows GB 50112-2013. Test the soil on site and use local records first."

FACTORS = {"swell": 0.6, "shrink": 0.8, "both": 0.7}


def _formula(v, ctx):
    movement = v["movement"]
    dries = movement != "swell"
    start = 0.0
    end = v["shrinkage_depth"]
    if dries:
        lacking = [n for n in ("surface_water", "plastic_limit", "wetness_factor", "shrinkage_depth") if v[n] is None]
        if lacking:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: shrinkage needs {', '.join(lacking)}.",
                hint="wetness_factor and the depth come from C-9205.",
            )
        if end <= 1.0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: shrinkage_depth must be more than 1 m.", hint="It counts from the ground."
            )
        start = (v["surface_water"] - v["wetness_factor"] * v["plastic_limit"]) / 100.0
        if start <= 0.0:
            ctx.warn("no_drying", "The soil at 1 m is already as dry as it gets, so nothing shrinks.")
            start = 0.0
    swell = shrink = 0.0
    top = v["base_depth"]
    for r in v["layers"]:
        bottom = top + r["thickness"]
        swell += max(r["swell_rate"], 0.0) / 100.0 * r["thickness"]
        if dries and top < end:
            low = min(bottom, end)
            middle = 0.5 * (top + low)
            change = start
            if v["shallow_rock"] == "no" and start > 0.01 and middle > 1.0:
                change = start - (start - 0.01) * (middle - 1.0) / (end - 1.0)
            shrink += r["shrink_coefficient"] * change * (low - top)
        top = bottom
    factor = FACTORS[movement] if v["experience_factor"] is None else v["experience_factor"]
    part = {"swell": swell, "shrink": shrink, "both": swell + shrink}[movement]
    total = 1000.0 * factor * part
    if dries and top < end * (1.0 - 1e-9):
        ctx.warn("layers_too_short", "The layers end above shrinkage_depth. Add the soil down to this depth.")
    result = {
        "movement_of_ground": total,
        "swell_sum": 1000.0 * swell,
        "shrink_sum": 1000.0 * shrink if dries else 0.0,
        "water_change": 100.0 * start,
        "grade": 0.0 if total < 15.0 else 1.0 if total < 35.0 else 2.0 if total < 70.0 else 3.0,
        "factor_used": factor,
    }
    if v["allowed_movement"] is not None:
        use = result["utilization"] = 100.0 * total / v["allowed_movement"]
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "moves_too_much",
                f"The ground moves {total:.4g} mm, more than allowed. Go deeper (C-9205) or replace the soil.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Swelling and shrinkage of expansive soil below a foundation (GB 50112)",
        version="1.0.0",
        summary="Heave of expansive soil when it takes up water, settlement when it dries, and both together, with the grade of the ground, to GB 50112-2013, 4.3 and 5.2.7 to 5.2.14.",
        keywords=(
            "swelling clay moves a house",
            "expansive soil",
            "swelling soil",
            "heave",
            "shrinkage settlement",
            "swell",
            "shrink",
            "water content change",
            "GB 50112",
            "膨胀土",
            "膨胀变形量",
            "收缩变形量",
            "胀缩变形量",
            "膨胀率",
            "收缩系数",
            "胀缩等级",
            "膨胀土地基",
        ),
        inputs=(
            Param(
                "movement",
                "What can happen at this base. swell: dry soil at 1 m depth, covered or often wet ground. shrink: soil at 1 m wetter than 1.2 times the plastic limit, or heat from above. both: all other cases.",
                kind="choice",
                choices=("swell", "shrink", "both"),
            ),
            positive("base_depth", "Depth of the base below the ground.", "m", "d"),
            Param(
                "layers",
                "Soil from the base down to the depth of movement.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param(
                        "thickness",
                        "Thickness of the layer.",
                        unit="m",
                        symbol="h_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "swell_rate",
                        "Swelling of the test under the total pressure at this depth. Negative values count as zero.",
                        unit="percent",
                        symbol="δ_epi",
                    ),
                    Param(
                        "shrink_coefficient",
                        "Shrinkage in height over the loss of water, both in percent.",
                        unit="1",
                        symbol="λ_si",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "surface_water",
                "Water content 1 m below the ground.",
                unit="percent",
                symbol="w_1",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "plastic_limit",
                "Plastic limit 1 m below the ground.",
                unit="percent",
                symbol="w_p",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "wetness_factor",
                "Wetness coefficient of the soil in this climate (C-9205).",
                unit="1",
                symbol="ψ_w",
                hard_min=0.3,
                hard_max=1.0,
                required=False,
            ),
            positive(
                "shrinkage_depth",
                "Depth of shrinkage from the ground: the depth that the weather reaches (C-9205), or 3 m above the ground water if this is less.",
                "m",
                "z_sn",
                False,
            ),
            Param(
                "shallow_rock",
                "yes: dense rock without water lies within 4 m, so the loss of water is the same at all depths.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="deep soil is the usual case",
            ),
            positive("experience_factor", "Factor from local records in place of 0.6, 0.8 or 0.7.", "1", "ψ", False),
            positive("allowed_movement", "Allowed movement of the building.", "mm", "s_a", False),
        ),
        outputs=(
            Output("movement_of_ground", "Movement of the ground that counts for the design.", "mm", "s_c"),
            Output("swell_sum", "Sum of the swelling of all layers, without factor.", "mm", "S_e"),
            Output("shrink_sum", "Sum of the shrinkage of all layers, without factor.", "mm", "S_s"),
            Output("water_change", "Loss of water at 1 m depth.", "percent", "Δw_1"),
            Output("grade", "Grade of the ground, 1 to 3. 0 means less than 15 mm.", "1", "G_e"),
            Output("factor_used", "Factor on the sum.", "1", "ψ_u"),
            Output("utilization", "Movement over the allowed one.", "percent", "η"),
        ),
        formulas=(
            "S_e = Σ(δ_epi·h_i)",
            "Δw_1 = w_1 − ψ_w·w_p",
            "Δw_i = Δw_1 − (Δw_1 − 0.01)·(z_i − 1 m)/(z_sn − 1 m)",
            "S_s = Σ(λ_si·Δw_i·h_i)",
            "swell: s_c = ψ_u·S_e; shrink: s_c = ψ_u·S_s; both: s_c = ψ_u·(S_e + S_s)",
            "ψ_u = 0.6 swell, 0.8 shrink, 0.7 both, for buildings up to three storeys",
            "G_e = 1 from 15 mm, 2 from 35 mm, 3 from 70 mm",
        ),
        assumptions=(
            "The loss of water of a layer is taken in the middle of the layer.",
            "Above 1 m the loss of water is the same as at 1 m. When it is 1 % or less at 1 m it stays the same down to z_sn. Both are our reading, because the formula starts at 1 m.",
        ),
        limitations=(
            SCOPE,
            "The factors hold for buildings up to three storeys. Taller ones need local records or experience_factor.",
            "The grade by the standard uses swelling rates from a test at 50 kPa. With other pressures the grade is only a guide.",
            "Allowed movements depend on the building; the table of the standard was replaced by GB 55003-2021 in 2022, so enter your own value.",
        ),
        sources=(
            gb50112(
                "4.3.5, 5.2.7 to 5.2.14",
                "Swelling, shrinkage, loss of water with depth, and grade. The example of the commentary was used as a check.",
            ),
        ),
        related=(
            "mechanical/C-9205",
            "mechanical/C-9202",
            "mechanical/C-3001",
        ),
        formula=_formula,
    )
)
