"""mechanical/C-2502 — First check for liquefaction (GB 50011)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import gb50011, not_negative

CALC_ID = "mechanical/C-2502"
SCOPE = "Follows GB 50011-2010 (2016). GB 55002-2021 overrides it where the two differ."
DEPTH = {"silt": {"7": 6.0, "8": 7.0, "9": 8.0}, "sand": {"7": 7.0, "8": 8.0, "9": 9.0}}
CLAY = {"7": 10.0, "8": 13.0, "9": 16.0}


def _formula(v, ctx):
    soil, degree = v["soil"], v["intensity"]
    cover, water, base = v["cover_thickness"], v["water_depth"], max(v["foundation_depth"], 2.0)
    d0 = DEPTH[soil][degree]
    old = v["age"] == "late_pleistocene_or_older" and degree != "9"
    clay = v["clay_content"]
    clayey = soil == "silt" and clay is not None and clay >= CLAY[degree]
    if soil == "sand" and clay is not None:
        ctx.warn("clay_not_used", "The rule with the clay content holds for silt only. It is not used for sand.")
    first = cover - (d0 + base - 2.0)
    second = water - (d0 + base - 3.0)
    third = cover + water - (1.5 * d0 + 2.0 * base - 4.5)
    safe = old or clayey or max(first, second, third) > 0.0
    if not safe:
        ctx.warn("test_needed", "Liquefaction cannot be ruled out. Go on with blow counts and mechanical/L-8008.")
    return {
        "ruled_out": 1.0 if safe else 0.0,
        "by_age": 1.0 if old else 0.0,
        "by_clay": 1.0 if clayey else 0.0,
        "cover_margin": first,
        "water_margin": second,
        "sum_margin": third,
        "characteristic_depth": d0,
        "used_foundation_depth": base,
    }


register(
    Calculation(
        id=CALC_ID,
        name="First check for liquefaction (GB 50011)",
        version="1.0.0",
        summary="Tells from the age of the soil, its clay content, the ground water and the layer on top whether liquefaction can be ruled out without blow counts, after GB 50011.",
        keywords=(
            "liquefaction",
            "screening",
            "earthquake",
            "saturated sand",
            "clay content",
            "液化初判",
            "液化判别",
            "上覆非液化土层",
            "地下水位",
            "黏粒含量",
            "GB 50011",
        ),
        inputs=(
            Param("soil", "Saturated soil in question.", kind="choice", choices=("sand", "silt")),
            Param("intensity", "Seismic fortification intensity.", kind="choice", choices=("7", "8", "9")),
            Param(
                "age",
                "Geological age of the layer.",
                kind="choice",
                choices=("late_pleistocene_or_older", "holocene"),
                default="holocene",
                default_reason="young soil, on the safe side",
            ),
            Param(
                "clay_content",
                "Part of the grains below 0.005 mm. Only for silt.",
                unit="percent",
                symbol="ρ_c",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
            not_negative(
                "cover_thickness",
                "Thickness of the layers above that cannot liquefy, without mud and muddy soil.",
                "m",
                "d_u",
            ),
            not_negative(
                "water_depth",
                "Depth of the water table: mean yearly high in the design life, or the recent yearly high.",
                "m",
                "d_w",
            ),
            not_negative("foundation_depth", "Depth of the foundation. Below 2 m the code takes 2 m.", "m", "d_b"),
        ),
        outputs=(
            Output("ruled_out", "Liquefaction ruled out: 1 yes, 0 no, tests are needed.", "1", "K_l"),
            Output("by_age", "Ruled out by the age: 1 yes, 0 no.", "1", "K_1"),
            Output("by_clay", "Ruled out by the clay content: 1 yes, 0 no.", "1", "K_2"),
            Output("cover_margin", "Cover above the limit. Above zero is enough.", "m", "m_1"),
            Output("water_margin", "Water depth above the limit. Above zero is enough.", "m", "m_2"),
            Output("sum_margin", "Cover and water depth together above the limit. Above zero is enough.", "m", "m_3"),
            Output("characteristic_depth", "Characteristic depth of the soil.", "m", "d_0"),
            Output("used_foundation_depth", "Depth of the foundation that counts.", "m", "d_bu"),
        ),
        formulas=(
            "d_0: silt 6, 7, 8 m and sand 7, 8, 9 m for intensity 7, 8, 9",
            "d_bu = max(d_b, 2 m)",
            "m_1 = d_u − (d_0 + d_bu − 2)",
            "m_2 = d_w − (d_0 + d_bu − 3)",
            "m_3 = d_u + d_w − (1.5·d_0 + 2·d_bu − 4.5)",
            "K_2: ρ_c ≥ 10, 13, 16 % for intensity 7, 8, 9",
            "K_l = 1 when K_1 or K_2 is 1 or one margin is above zero",
        ),
        assumptions=(
            "One condition that is met is enough.",
            "The clay content was measured with sodium hexametaphosphate.",
        ),
        limitations=(
            SCOPE,
            "The three margins hold for shallow foundations on natural ground.",
            "Not for loess, and not for gravel, which can liquefy too.",
            "At intensity 9 the age does not rule liquefaction out.",
            "Where the water table moves, take the worse case.",
        ),
        sources=(
            gb50011("4.3.3, equations 4.3.3-1 to 4.3.3-3, Table 4.3.3", "Conditions that rule liquefaction out."),
        ),
        related=(
            "mechanical/L-8008",
            "mechanical/C-2501",
            "mechanical/C-1103",
        ),
        formula=_formula,
    )
)
