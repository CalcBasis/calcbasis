"""mechanical/C-9206 — Footing on permafrost: thaw depth and thaw settlement (JGJ 118)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj118, not_negative, positive, zero
from ._mass import between

CALC_ID = "mechanical/C-9206"
SCOPE = "Follows JGJ 118-2011, 5.2.2, 5.2.3, 6.3.2 and 6.3.3."
SOIL = {"clay": 1.0, "fine_sand_or_silt": 1.2, "medium_to_gravelly_sand": 1.3, "gravel_or_cobble": 1.4}
WET = {"none": 1.0, "weak": 0.95, "medium": 0.9, "strong": 0.85, "collapse": 0.8}
GROUND = {"flat": 1.0, "shady_slope": 0.9, "sunny_slope": 1.1}
COVER = {"bare": 1.0, "peat_or_grass": 0.7}
REGION = {
    "northeast": (0.134, 7532.8, 90.96, 93.57),
    "qinghai": (0.195, 10722.7, 141.25, 114.0),
    "tibet": (0.195, 9757.7, 71.81, 140.48),
}
# Table 6.3.3: stress factor at the thaw front below the centre against depth over half width (or radius)
Z = (0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 7.0, 10.0, 20.0, 50.0)
CIRCLE = (1.0, 1.009, 1.064, 1.072, 0.965, 0.684, 0.473, 0.335, 0.249, 0.148, 0.098, 0.051, 0.025, 0.006, 0.001)
RECTANGLE = {
    1.0: (1.0, 1.009, 1.053, 1.082, 1.027, 0.762, 0.541, 0.395, 0.298, 0.186, 0.125, 0.065, 0.032, 0.008, 0.001),
    2.0: (1.0, 1.009, 1.033, 1.059, 1.039, 0.912, 0.717, 0.593, 0.474, 0.314, 0.222, 0.113, 0.064, 0.016, 0.003),
    3.0: (1.0, 1.009, 1.033, 1.059, 1.026, 0.911, 0.769, 0.651, 0.549, 0.392, 0.287, 0.170, 0.093, 0.024, 0.005),
    10.0: (1.0, 1.009, 1.033, 1.059, 1.025, 0.902, 0.761, 0.636, 0.560, 0.439, 0.359, 0.262, 0.181, 0.068, 0.014),
}
STRIP = (1.0, 1.009, 1.033, 1.059, 1.025, 0.902, 0.761, 0.636, 0.560, 0.439, 0.359, 0.262, 0.185, 0.086, 0.037)


def _stress(shape: str, ratio: float, x: float) -> float:
    if shape == "circle":
        return between(x, Z, CIRCLE)
    if ratio > 10.0:
        return between(x, Z, STRIP)
    return between(ratio, tuple(RECTANGLE), [between(x, Z, row) for row in RECTANGLE.values()])


def _formula(v, ctx):
    result = {}
    depth, index = v["standard_thaw_depth"], v["thawing_index"]
    place = v["region"]
    if depth is None and place is not None:
        factor, a, b, c = REGION[place]
        if index is None:
            if v["latitude"] is None or v["elevation"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the thawing index is unknown.",
                    hint="Give thawing_index, or latitude and elevation of the site.",
                )
            index = (a - b * v["latitude"] - c * v["elevation"] / 100.0) / 30.0
            if index <= 0.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the formula gives no thaw for this place.",
                    hint="Check latitude, elevation and region.",
                )
        depth = factor * math.sqrt(index) + 0.882
        result["used_thawing_index"] = index
    if depth is not None:
        if None in (v["soil"], v["thaw_class"]):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the thaw depth needs soil and thaw_class.",
                hint="They describe the soil of the active layer.",
            )
        design = depth * SOIL[v["soil"]] * WET[v["thaw_class"]] * GROUND[v["terrain"]] * COVER[v["cover"]]
        result |= {
            "standard_depth": depth,
            "design_thaw_depth": design,
            "least_footing_depth": design + (0.0 if v["design_grade"] == "C" else 1.0),
        }
    rows = v["layers"]
    if rows:
        width = v["base_width"]
        if width is None or v["added_pressure"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the settlement needs base_width and added_pressure.",
                hint="added_pressure may be zero.",
            )
        shape = v["base_shape"]
        long = v["base_length"] if v["base_length"] is not None else width
        if shape == "rectangle" and long < width * (1.0 - 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: base_width is the short side.",
                hint="Exchange base_width and base_length.",
            )
        half, p0 = width / 2.0, v["added_pressure"]
        z, cover = 0.0, v["overburden"]
        thaw = own = load = ice = 0.0
        for row in rows:
            h, lens = row["thickness"], row["ice_thickness"]
            lens = lens if lens >= 10.0 * (1.0 - 1e-9) else 0.0
            net = 1000.0 * h - lens
            if net < 0.0:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: a layer has more ice than its thickness.",
                    hint="ice_thickness is in mm.",
                )
            if h > 0.4 * width * (1.0 + 1e-9):
                ctx.warn("thick_layer", "Split the soil into layers of at most 0.4 times the width of the base.")
            mean = 0.5 * (_stress(shape, long / width, z / half) + _stress(shape, long / width, (z + h) / half)) * p0
            weight = row["unit_weight"] * h
            thaw += row["thaw_strain"] / 100.0 * net
            own += row["compressibility"] / 1000.0 * net * (cover + weight / 2.0)
            load += row["compressibility"] / 1000.0 * net * mean
            ice += lens
            z += h
            cover += weight
        total = thaw + own + load + ice
        result |= {
            "settlement": total,
            "thaw_part": thaw,
            "weight_part": own,
            "load_part": load,
            "ice_part": ice,
            "thawed_depth": z,
        }
        limit = v["allowed_settlement"]
        if limit is not None:
            use = 100.0 * total / limit
            result["utilization"] = use
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn(
                    "settlement_too_large",
                    f"The settlement is {use:.4g} % of the allowed one. Keep the soil frozen, or thaw a part of it before building.",
                )
    if not result:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: nothing to calculate.",
            hint="Give region or standard_thaw_depth for the thaw depth, layers for the settlement, or both.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Footing on permafrost: thaw depth and thaw settlement (JGJ 118)",
        version="1.0.0",
        summary="Design thaw depth and least depth of a footing in permafrost, and the settlement when the frozen soil below a footing thaws, layer by layer with the ice in it, to JGJ 118-2011, 5.2 and 6.3.",
        keywords=(
            "冻土上的暖房子",
            "房子 冻土 沉降",
            "warm house sinks into frozen ground",
            "permafrost",
            "thaw depth",
            "thaw settlement",
            "active layer",
            "frozen ground",
            "footing depth",
            "ice lens",
            "thawing index",
            "多年冻土",
            "融深",
            "融沉",
            "融化下沉",
            "冻土地基",
            "基础埋深",
            "融化指数",
            "冰夹层",
            "JGJ 118",
        ),
        inputs=(
            Param(
                "region",
                "Region, for the standard thaw depth if there is no measurement.",
                kind="choice",
                choices=("northeast", "qinghai", "tibet"),
                required=False,
            ),
            positive(
                "thawing_index",
                "Thawing index of the air, mean of 10 years or more: sum of the mean monthly temperatures above zero, in °C·month.",
                "1",
                "ΣT_m",
                False,
            ),
            Param(
                "latitude",
                "Latitude of the site, if the index is not known.",
                unit="deg",
                symbol="L_a",
                required=False,
                hard_min=18.0,
                hard_max=54.0,
            ),
            not_negative("elevation", "Elevation of the site, if the index is not known.", "m", "H", False),
            positive("standard_thaw_depth", "Standard thaw depth, if it was measured.", "m", "z_0", False),
            Param(
                "soil",
                "Soil of the active layer.",
                kind="choice",
                choices=("clay", "fine_sand_or_silt", "medium_to_gravelly_sand", "gravel_or_cobble"),
                required=False,
            ),
            Param(
                "thaw_class",
                "Class of the thaw settlement of this soil.",
                kind="choice",
                choices=("none", "weak", "medium", "strong", "collapse"),
                required=False,
            ),
            Param(
                "terrain",
                "Form of the ground.",
                kind="choice",
                choices=("flat", "shady_slope", "sunny_slope"),
                default="sunny_slope",
                default_reason="deepest thaw, on the safe side",
            ),
            Param(
                "cover",
                "Cover of the ground.",
                kind="choice",
                choices=("bare", "peat_or_grass"),
                default="bare",
                default_reason="deepest thaw, on the safe side",
            ),
            Param(
                "design_grade",
                "Design grade of the foundation in GB 50007: A, B or C.",
                kind="choice",
                choices=("A", "B", "C"),
                default="B",
                default_reason="1 m more than grade C, on the safe side",
            ),
            Param(
                "layers",
                "Soil that thaws, layers from the underside of the footing down.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
                fields=(
                    Param(
                        "thickness",
                        "Thickness of the layer.",
                        unit="m",
                        symbol="h",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("thaw_strain", "Thaw settlement without load.", unit="percent", symbol="δ_0", hard_min=0.0),
                    Param(
                        "compressibility",
                        "Coefficient of volume compressibility of the thawed soil.",
                        unit="1/MPa",
                        symbol="m_v",
                        hard_min=0.0,
                    ),
                    Param(
                        "ice_thickness",
                        "Mean thickness of the ice layers in it. Counted from 10 mm.",
                        unit="mm",
                        symbol="Δ_i",
                        hard_min=0.0,
                    ),
                    Param("unit_weight", "Unit weight of the soil.", unit="kN/m**3", symbol="γ", hard_min=0.0),
                ),
            ),
            Param(
                "base_shape",
                "Shape of the base.",
                kind="choice",
                choices=("rectangle", "circle"),
                default="rectangle",
                default_reason="most footings",
            ),
            positive("base_width", "Short side or diameter of the base.", "m", "b", False),
            positive("base_length", "Long side of the base. Without it the base is square.", "m", "l", False),
            not_negative("added_pressure", "Added pressure below the base.", "kPa", "p_0", False),
            zero(
                "overburden",
                "Pressure of the soil above the level of the base.",
                "kPa",
                "p_c0",
                "nothing above the base",
            ),
            positive("allowed_settlement", "Allowed settlement (GB 50007).", "mm", "S_y", False),
        ),
        outputs=(
            Output("design_thaw_depth", "Design thaw depth.", "m", "z_d"),
            Output(
                "least_footing_depth",
                "Least depth of the footing below the ground for a soil that stays frozen.",
                "m",
                "d_min",
            ),
            Output("standard_depth", "Standard thaw depth.", "m", "z_0"),
            Output("used_thawing_index", "Thawing index that is used, in °C·month.", "1", "ΣT_m"),
            Output("settlement", "Settlement of the footing when the soil has thawed.", "mm", "S"),
            Output("thaw_part", "Part from the thaw itself.", "mm", "S_1"),
            Output("weight_part", "Part from the weight of the soil.", "mm", "S_2"),
            Output("load_part", "Part from the footing.", "mm", "S_3"),
            Output("ice_part", "Part from the ice layers.", "mm", "S_4"),
            Output("thawed_depth", "Depth of all layers.", "m", "H_u"),
            Output("utilization", "Settlement over allowed settlement.", "percent", "η"),
        ),
        formulas=(
            "z_0 = 0.134·√ΣT_m + 0.882 in the northeast, 0.195·√ΣT_m + 0.882 in Qinghai and Tibet",
            "northeast: ΣT_m = (7532.8 − 90.96·L_a − 93.57·H/100)/30",
            "Qinghai: ΣT_m = (10722.7 − 141.25·L_a − 114.00·H/100)/30",
            "Tibet: ΣT_m = (9757.7 − 71.81·L_a − 140.48·H/100)/30",
            "z_d = z_0·ψ_s·ψ_w·ψ_t·ψ_c, d_min = z_d + 1 m, grade C: z_d",
            "p_0i = (α_i + α_(i−1))/2·p_0",
            "S = Σ δ_0·(h − Δ_i) + Σ m_v·(h − Δ_i)·p_ci + Σ m_v·(h − Δ_i)·p_0i + Σ Δ_i",
        ),
        assumptions=(
            "p_ci is the pressure of the soil at the middle of the layer.",
            "The frozen soil below the thaw front does not give way, so the stress factors of Table 6.3.3 hold at the front.",
            "Between the columns of the table a straight line is used; above l/b = 10 the strip.",
        ),
        limitations=(
            SCOPE,
            "How deep the ground thaws below a heated building is not worked out here (Appendix B of the code).",
            "Take the thaw strain and the compressibility from tests, or from Appendix G of the code.",
            "A footing in soil that is kept frozen must also reach 0.5 m below the final top of the permafrost if that is known.",
            "If a part of the soil is thawed before building, give it a thaw strain and ice of zero.",
        ),
        sources=(jgj118("5.2.2, 5.2.3, 6.3.2, 6.3.3 and Table 6.3.3", "Thaw depth and settlement of thawing ground."),),
        related=(
            "mechanical/C-9207",
            "mechanical/C-3001",
            "mechanical/C-1101",
        ),
        formula=_formula,
    )
)
