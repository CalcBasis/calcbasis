"""mechanical/L-8007 — ground motion of the Chinese zonation map for the site class and earthquake level, GB 18306-2015."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-8007"
CLASSES = ("I0", "I1", "II", "III", "IV")
# Table E.1: factor on the peak acceleration by acceleration on site class II, in g
LEVELS = (0.05, 0.10, 0.15, 0.20, 0.30, 0.40)
FA = {
    "I0": (0.72, 0.74, 0.75, 0.76, 0.85, 0.90),
    "I1": (0.80, 0.82, 0.83, 0.85, 0.95, 1.00),
    "II": (1.00, 1.00, 1.00, 1.00, 1.00, 1.00),
    "III": (1.30, 1.25, 1.15, 1.00, 1.00, 1.00),
    "IV": (1.25, 1.20, 1.10, 1.00, 0.95, 0.90),
}
# Table 1: characteristic period by zone, in s
PERIODS = {
    "0.35_s": (0.20, 0.25, 0.35, 0.45, 0.65),
    "0.40_s": (0.25, 0.30, 0.40, 0.55, 0.75),
    "0.45_s": (0.30, 0.35, 0.45, 0.65, 0.90),
}


def _fa(site, a):
    row = FA[site]
    if a <= LEVELS[0]:
        return row[0]
    for (x0, y0), (x1, y1) in zip(zip(LEVELS, row, strict=True), list(zip(LEVELS, row, strict=True))[1:], strict=False):
        if a <= x1:
            return y0 + (y1 - y0) * (a - x0) / (x1 - x0)
    return row[-1]


def _intensity(a):
    # Table G.1; 5 stands for below VI and 10 for X or more
    return 5 + sum(a >= limit for limit in (0.04, 0.09, 0.19, 0.38, 0.75))


def _formula(v, ctx):
    site, basic = v["site_class"], v["basic_acceleration"]
    if basic < 0.04:
        ctx.warn("below_map", "The map starts at 0.04 g: the lowest zone, 0.05 g, covers the whole country.")
    levels = {
        "frequent": v["frequent_ratio"] * basic,
        "basic": basic,
        "rare": v["rare_ratio"] * basic,
        "very_rare": v["very_rare_ratio"] * basic,
    }
    out = {f"site_{name}_acceleration": _fa(site, a) * a for name, a in levels.items()}
    period = PERIODS[v["period_zone"]][CLASSES.index(site)]
    intensity = _intensity(basic)
    if intensity >= 10:
        ctx.warn("intensity_x", "Table G.1 gives only X or more from 0.75 g on.")
    return out | {
        "characteristic_period": period,
        "rare_characteristic_period": period + v["rare_period_increase"],
        "basic_intensity": intensity,
        "site_factor_basic": _fa(site, basic),
        "site_factor_frequent": _fa(site, levels["frequent"]),
        "site_factor_rare": _fa(site, levels["rare"]),
        "site_factor_very_rare": _fa(site, levels["very_rare"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ground motion of the zonation map on a site (GB 18306)",
        version="1.0.0",
        summary="Peak ground acceleration and characteristic period on site classes I0 to IV from the values of the Chinese seismic zonation map for class II, for frequent, basic, rare and very rare earthquakes, with the matching intensity.",
        keywords=(
            "GB 18306 site adjustment",
            "seismic ground motion parameter zonation map",
            "peak ground acceleration site class China",
            "very rare earthquake acceleration",
            "characteristic period adjustment",
            "地震动参数区划图 场地调整",
            "场地地震动峰值加速度调整系数",
            "GB 18306 附录 E",
            "极罕遇地震动 峰值加速度",
            "特征周期 场地 调整",
            "加速度 对应 烈度",
        ),
        inputs=(
            Param(
                "basic_acceleration",
                "Basic peak acceleration on site class II from the map or the town list, in g: 0.05, 0.10, 0.15, 0.20, 0.30 or 0.40.",
                symbol="a_maxII",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "period_zone",
                "Zone of the characteristic period from the map or the town list.",
                kind="choice",
                symbol="T_gII",
                choices=tuple(PERIODS),
            ),
            Param("site_class", "Site class.", kind="choice", choices=CLASSES),
            Param(
                "frequent_ratio",
                "Frequent acceleration divided by the basic one. The standard asks for at least 1/3.",
                symbol="n_1",
                default=1.0 / 3.0,
                default_reason="Least value of 6.2.1.",
                hard_min=1.0 / 3.0,
                hard_max=1.0,
            ),
            Param(
                "rare_ratio",
                "Rare acceleration divided by the basic one: 1.6 to 2.3.",
                symbol="n_2",
                default=2.3,
                default_reason="Upper end of the range of 6.2.2, on the safe side.",
                hard_min=1.6,
                hard_max=2.3,
            ),
            Param(
                "very_rare_ratio",
                "Very rare acceleration divided by the basic one: 2.7 to 3.2.",
                symbol="n_3",
                default=3.2,
                default_reason="Upper end of the range of 6.2.3, on the safe side.",
                hard_min=2.7,
                hard_max=3.2,
            ),
            Param(
                "rare_period_increase",
                "Increase of the characteristic period in a rare earthquake: at least 0.05 s.",
                unit="s",
                symbol="ΔT_g",
                default=0.05,
                default_reason="Least value of 7.2.2.",
                hard_min=0.05,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("site_basic_acceleration", "Peak acceleration on the site in g, 10 % in 50 years.", "1", "a_max"),
            Output(
                "site_frequent_acceleration", "Peak acceleration on the site in g, 63 % in 50 years.", "1", "a_max1"
            ),
            Output("site_rare_acceleration", "Peak acceleration on the site in g, 2 % in 50 years.", "1", "a_max2"),
            Output(
                "site_very_rare_acceleration", "Peak acceleration on the site in g, 0.01 % in a year.", "1", "a_max3"
            ),
            Output("characteristic_period", "Characteristic period, basic and frequent.", "s", "T_g"),
            Output("rare_characteristic_period", "Characteristic period in a rare earthquake.", "s", "T_g2"),
            Output(
                "basic_intensity",
                "Seismic intensity that matches the basic acceleration on class II; 5 means below VI, 10 means X or more.",
                "1",
                "I",
            ),
            Output("site_factor_basic", "Site factor at the basic level.", "1", "F_a", True),
            Output("site_factor_frequent", "Site factor at the frequent level.", "1", "F_a1", True),
            Output("site_factor_rare", "Site factor at the rare level.", "1", "F_a2", True),
            Output("site_factor_very_rare", "Site factor at the very rare level.", "1", "F_a3", True),
        ),
        formulas=(
            "a_max = F_a a_maxII, F_a from Table E.1, linear in between",
            "a_maxII of the other levels = n a_maxII: n_1 ≥ 1/3, n_2 = 1.6 to 2.3, n_3 = 2.7 to 3.2",
            "T_g from Table 1 by zone and site class; rare: T_g + ΔT_g, ΔT_g ≥ 0.05 s",
        ),
        assumptions=("The site factor of each level is read at the class II acceleration of that level.",),
        limitations=(
            "The map and the list of towns are not included: read the two values there. Near a zone line take the higher one.",
            "Buildings follow the design values of GB/T 50011 and GB 55002, not these.",
            "Amendment 1, in force since 27 February 2026, was not read.",
        ),
        sources=(
            Source(
                title="GB 18306-2015, Seismic ground motion parameters zonation map of China",
                publisher="Standardization Administration of China",
                license_status="method_cited",
                year=2015,
                section="6.2, 7.2, 8.1, 8.2, Table 1, Table E.1, Table G.1",
                note="Site factors, ratios of the levels, periods and intensity. Read from the scan on the site of the earthquake bureau of Suzhou, Anhui.",
            ),
        ),
        related=("mechanical/L-8002", "mechanical/L-8003", "mechanical/L-8004", "mechanical/L-8308"),
        formula=_formula,
    )
)
