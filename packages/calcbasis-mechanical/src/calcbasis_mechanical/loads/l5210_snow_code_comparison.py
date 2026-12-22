"""mechanical/L-5210 — roof snow load on one roof to ASCE 7-02, EN 1991-1-3 and GB 50009."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import OCCUPANCY, PSF, THERMAL, asce7_02, slope_break, slope_factor, warn_edition
from ._en_snow import en1991_1_3, mu1
from ._gb_live_sources import gb55001
from .l5203_gb_snow_distribution import GB_50009, slope_coefficient

CALC_ID = "mechanical/L-5210"


def _compare(out, names, what):
    given = [out[n] for n in names if n in out]
    if len(given) < 2:
        raise CalcError("missing_input", f"{CALC_ID}: give the {what} for at least two of the three codes.", hint="A comparison needs two results.")  # fmt: skip
    if min(given) > 0.0:
        out["spread"] = max(given) / min(given)


def _formula(v, ctx):
    angle = v["slope"]
    out = {}
    if v["asce_ground_snow"] is not None:
        pg, importance, thermal = v["asce_ground_snow"], OCCUPANCY[v["asce_occupancy"]], v["asce_thermal"]
        flat = 0.7 * v["asce_exposure_factor"] * THERMAL[thermal] * importance * pg
        load = slope_factor(angle, slope_break(thermal, "other", False, None)) * flat
        least = importance * min(pg, 20.0 * PSF)
        if angle < 15.0 and least > load:
            load = least
            ctx.warn("asce_minimum", "The least load of ASCE 7-02 for low slopes (7.3.4) governs.")
        out["asce_snow"], out["asce_ratio"], out["asce_factored"] = load, load / pg, 1.6 * load
        warn_edition(ctx)
    if v["en_ground_snow"] is not None:
        out["en_ratio"] = mu1(angle) * v["en_exposure_factor"] * v["en_thermal_factor"]
        out["en_snow"] = out["en_ratio"] * v["en_ground_snow"]
        out["en_factored"] = 1.5 * out["en_snow"]
    if v["gb_snow_pressure"] is not None:
        out["gb_ratio"] = slope_coefficient(angle)
        out["gb_snow"] = out["gb_ratio"] * v["gb_snow_pressure"]
        out["gb_factored"] = 1.5 * out["gb_snow"]
    _compare(out, ("asce_factored", "en_factored", "gb_factored"), "snow load")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roof snow load compared: ASCE 7-02, EN 1991-1-3 and GB 50009",
        version="1.0.0",
        summary="Uniform snow load on the same single-pitch or flat roof to ASCE 7-02, EN 1991-1-3 and GB 50009, as characteristic and as factored values side by side, with the ratio of roof to ground snow.",
        keywords=(
            "compare snow codes",
            "ASCE vs Eurocode snow",
            "GB 50009 vs ASCE 7 snow",
            "snow code comparison",
            "三部规范雪荷载对比",
            "中美欧雪荷载比较",
        ),
        inputs=(
            Param("slope", "Slope of the roof.", unit="deg", symbol="α_r", hard_min=0.0, hard_max=90.0),
            Param(
                "asce_ground_snow",
                "Ground snow load of ASCE 7-02, 50 years.",
                unit="kN/m^2",
                symbol="p_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "asce_occupancy",
                "Occupancy category of ASCE 7-02, for the importance factor.",
                kind="choice",
                choices=tuple(OCCUPANCY),
                default="II",
                default_reason="Ordinary building.",
            ),
            Param(
                "asce_thermal",
                "Thermal condition of ASCE 7-02.",
                kind="choice",
                choices=tuple(THERMAL),
                default="heated",
                default_reason="Heated building with a warm roof.",
            ),
            Param(
                "asce_exposure_factor",
                "Exposure factor of ASCE 7-02, Table 7-2.",
                symbol="C_e",
                default=1.0,
                default_reason="Partially exposed roof in terrain B or C.",
                hard_min=0.7,
                hard_max=1.3,
            ),
            Param(
                "en_ground_snow",
                "Characteristic ground snow load of EN 1991-1-3, 50 years.",
                unit="kN/m^2",
                symbol="s_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "en_exposure_factor",
                "Exposure coefficient of EN 1991-1-3: 0.8 windswept, 1.0 normal, 1.2 sheltered.",
                symbol="C_e,EN",
                default=1.0,
                default_reason="Normal topography.",
                hard_min=0.8,
                hard_max=1.2,
            ),
            Param(
                "en_thermal_factor",
                "Thermal coefficient of EN 1991-1-3.",
                symbol="C_t,EN",
                default=1.0,
                default_reason="No reduction for heat loss.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "gb_snow_pressure",
                "Basic snow pressure of GB 50009, 50 years.",
                unit="kN/m^2",
                symbol="s_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
        ),
        outputs=(
            Output("asce_snow", "Roof snow load to ASCE 7-02.", "kN/m^2", "s_US"),
            Output("en_snow", "Characteristic roof snow load to EN 1991-1-3.", "kN/m^2", "s_EN"),
            Output("gb_snow", "Characteristic roof snow load to GB 50009.", "kN/m^2", "s_GB"),
            Output("asce_factored", "Factored load to ASCE 7-02, 1.6 S.", "kN/m^2", "s_US,d"),
            Output("en_factored", "Design load to EN 1990, 1.5 S.", "kN/m^2", "s_EN,d"),
            Output("gb_factored", "Design load to GB 55001, 1.5 S.", "kN/m^2", "s_GB,d"),
            Output("asce_ratio", "Roof load over ground load, ASCE 7-02.", "1", "r_US"),
            Output("en_ratio", "Roof load over ground load, EN 1991-1-3.", "1", "r_EN"),
            Output("gb_ratio", "Roof load over basic snow pressure, GB 50009.", "1", "r_GB"),
            Output("spread", "Largest factored load over the smallest.", "1", "r"),
        ),
        formulas=(
            "s_US = C_s × 0.7 C_e C_t I p_g, for slopes below 15° at least I min(p_g, 0.96 kN/m²)",
            "s_EN = μ_1 C_e,EN C_t,EN s_k, μ_1 = 0.8 up to 30°, 0 from 60°",
            "s_GB = μ_r s_0, μ_r = 1.0 up to 25°, 0 from 60°",
            "s_US,d = 1.6 s_US, s_EN,d = 1.5 s_EN, s_GB,d = 1.5 s_GB",
        ),
        assumptions=(
            "A single-pitch or flat roof with a rough surface and no higher roof beside it.",
            "The recommended values of EN 1991-1-3 and EN 1990 are used.",
        ),
        limitations=(
            "Take each ground snow load from the map or table of its own code; the statistics behind them differ.",
            "Drifts, unbalanced and partial loads and rain on snow are not compared.",
            "ASCE 7-02 is an old edition; later ones use other ground loads and factors.",
        ),
        sources=(
            asce7_02(
                "7.3, 7.3.4, 7.4, Figure 7-2; 2.3.2",
                "Flat roof load, least load for low slopes, slope factor and the load factor 1.6.",
            ),
            en1991_1_3("5.2, 5.3.2, Table 5.2", "Roof load and shape coefficient; factor 1.5 from EN 1990 Table A1.2."),
            GB_50009,
            gb55001("3.1.13", "Partial factor 1.5 of variable actions."),
        ),
        related=(
            "mechanical/L-5002",
            "mechanical/L-5005",
            "mechanical/L-5102",
            "mechanical/L-5202",
        ),
        formula=_formula,
    )
)
