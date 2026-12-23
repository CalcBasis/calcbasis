"""mechanical/C-1001 — Does a building need a settlement check (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, not_negative, positive

CALC_ID = "mechanical/C-1001"

# per range of f_ak from 80, 100, 130, 160 and 200 kPa: largest values of Table 3.0.3
_FROM = (80.0, 100.0, 130.0, 160.0, 200.0)
_LIMITS = {
    "masonry_or_frame": {"storeys": (5.0, 5.0, 6.0, 6.0, 7.0)},
    "single_bay_shed": {"crane_capacity": (15.0, 20.0, 30.0, 50.0, 100.0), "span": (18.0, 24.0, 30.0, 30.0, 30.0)},
    "multi_bay_shed": {"crane_capacity": (10.0, 15.0, 20.0, 30.0, 75.0), "span": (18.0, 24.0, 30.0, 30.0, 30.0)},
    "chimney": {"height": (40.0, 50.0, 75.0, 75.0, 100.0)},
    "water_tower": {"height": (20.0, 30.0, 30.0, 30.0, 30.0), "volume": (100.0, 200.0, 300.0, 500.0, 1000.0)},
}
_SLOPE = (5.0, 10.0, 10.0, 10.0, 10.0)


def _formula(v, ctx):
    f_ak, limits = v["bearing_capacity"], _LIMITS[v["building"]]
    names = ("storeys", "crane_capacity", "span", "height", "volume")
    wrong = [n for n in names if (v[n] is None) == (n in limits)]
    if wrong:
        raise CalcError(
            "missing_input" if v[wrong[0]] is None else "invalid_value",
            f"{CALC_ID}: a building of the kind {v['building']} needs {' and '.join(limits)} and no other size.",
            hint="Leave the sizes of the other kinds of building out.",
        )
    column = sum(f_ak >= x * (1.0 - 1e-12) for x in _FROM) - 1
    result = {}
    if column >= 0:
        size = max(100.0 * v[n] / limits[n][column] for n in limits)
        slope = 100.0 * v["layer_slope"] / _SLOPE[column]
        result = {"size_utilization": size}
        for i, n in enumerate(limits, 1):
            result[f"size_limit_{i}"] = limits[n][column]
        result.update(slope_limit=_SLOPE[column], slope_utilization=slope)
        small = max(size, slope) <= 100.0 * (1.0 + 1e-9)
    else:
        small = False
        ctx.warn(
            "weak_ground",
            "Table 3.0.3 starts at a bearing capacity of 80 kPa. Below it the settlement must be checked.",
        )
    grade_c, special = v["design_grade"] == "C", v["special_case"] == "yes"
    if not grade_c:
        ctx.warn("grade_a_or_b", "Buildings of design grade A or B are always designed for settlement (3.0.2).")
    if special:
        ctx.warn("special_case", "One of the five cases of 3.0.2 applies. They need a settlement check at any size.")
    result["check_needed"] = 0.0 if grade_c and small and not special else 1.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Does a building need a settlement check (GB 50007)",
        version="1.0.0",
        summary="Tells from the design grade, the bearing capacity and the size of the building whether GB 50007-2011, 3.0.2 and 3.0.3, asks for a settlement calculation.",
        keywords=(
            "foundation design grade",
            "settlement check",
            "building size",
            "design grade C",
            "地基基础设计等级",
            "是否需要变形验算",
            "要不要做沉降计算",
            "丙级",
            "丙级建筑物",
            "表3.0.3",
            "GB 50007",
        ),
        inputs=(
            Param(
                "design_grade",
                "Design grade of the foundation from Table 3.0.1. C: even ground, even loads, up to 7 storeys, or light buildings of low importance.",
                kind="choice",
                choices=("A", "B", "C"),
            ),
            Param(
                "building",
                "Kind of building.",
                kind="choice",
                choices=("masonry_or_frame", "single_bay_shed", "multi_bay_shed", "chimney", "water_tower"),
            ),
            positive("bearing_capacity", "Characteristic bearing capacity of the main bearing layer.", "kPa", "f_ak"),
            not_negative("layer_slope", "Slope of the soil layers.", "percent", "i_s"),
            positive("storeys", "Number of storeys, for masonry and frame buildings.", "1", "n_s", False),
            positive("crane_capacity", "Rated capacity of the crane in a shed, as a mass.", "t", "Q_c", False),
            positive("span", "Span of the shed.", "m", "l_s", False),
            positive("height", "Height of the chimney or water tower.", "m", "H", False),
            positive("volume", "Volume of the water tower.", "m**3", "V_w", False),
            Param(
                "special_case",
                "Is one of these true? f_ak below 130 kPa and an irregular building; loads on the ground nearby or very different footings; soft ground and an eccentric load; a close neighbour that may tilt; thick or uneven young fill.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="none of the five cases of 3.0.2 applies",
            ),
        ),
        outputs=(
            Output("check_needed", "1: the settlement must be calculated. 0: it need not be.", "1", "m"),
            Output("size_utilization", "Largest size over its limit.", "percent", "η"),
            Output("slope_utilization", "Slope of the layers over its limit.", "percent", "η_i"),
            Output("slope_limit", "Largest slope of the layers.", "percent", "i_a"),
            Output(
                "size_limit_1",
                "Limit for the first size of this kind of building, in the unit of that input.",
                "1",
                "X_1",
            ),
            Output("size_limit_2", "Limit for the second size, in the unit of that input.", "1", "X_2"),
        ),
        formulas=(
            "m = 0 if grade C, η ≤ 100 %, η_i ≤ 100 % and no special case, otherwise m = 1",
            "η = largest X/X_a, X_a from Table 3.0.3 by f_ak",
            "storeys: 5, 5, 6, 6, 7 for f_ak from 80, 100, 130, 160, 200 kPa",
            "η_i = i_s/i_a, i_a = 5 % for f_ak below 100 kPa, 10 % above",
        ),
        assumptions=(
            "The main bearing layer reaches 3·b below a strip and 1.5·b below a pad, and at least 5 m.",
            "Above 300 kPa, where the table ends, its last column still counts.",
            "The sheds have columns 6 m apart.",
        ),
        limitations=(
            SCOPE,
            "The bearing capacity must be checked for every building, see mechanical/C-2104.",
            "For masonry on a layer below 130 kPa see also chapter 7 of the code.",
            "Turn a factory building into the number of storeys that weighs the same.",
        ),
        sources=(
            gb50007(
                "3.0.1 to 3.0.3, Tables 3.0.1 and 3.0.3", "Design grades and buildings without a settlement check."
            ),
        ),
        related=(
            "mechanical/C-2104",
            "mechanical/C-3001",
            "mechanical/C-3301",
            "mechanical/C-2101",
        ),
        formula=_formula,
    )
)
