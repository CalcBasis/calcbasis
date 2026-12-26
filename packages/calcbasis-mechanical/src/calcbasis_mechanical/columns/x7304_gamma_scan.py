"""mechanical/X-7304 — gamma scan of a column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, value_error

CALC_ID = "mechanical/X-7304"


BEER = own(
    "Absorption of rays along a line through the column",
    "Law of Lambert and Beer for the ratio of two count rates, the error of counting after Poisson, and the inverse square of the distance.",
)


def _formula(v, ctx):
    empty, seen = v["vapor_counts"] - v["background"], v["measured_counts"] - v["background"]
    if empty <= 0.0 or seen <= 0.0:
        raise value_error(CALC_ID, "the counts are not above the background.", "Check the background.")
    if v["liquid_density"] <= v["vapor_density"]:
        raise value_error(CALC_ID, "the liquid is not denser than the vapour.", "Check the densities.")
    # cm²/g = 0.1 m²/kg
    way = 0.1 * v["absorption"] * v["path_length"]
    ratio, spread = seen / empty, v["liquid_density"] - v["vapor_density"]
    if ratio > 1.0:
        raise value_error(CALC_ID, "more rays arrive than through vapour alone.", "Exchange the counts.")
    extra = -math.log(ratio) / way
    share = extra / spread
    if share > 1.05:
        raise scope_error(
            CALC_ID, "the ray meets more than a column full of liquid.", "Internals or deposits stand in its way."
        )
    out = {
        "mean_density": v["vapor_density"] + extra,
        "liquid_share": 100.0 * share,
        "count_ratio": ratio,
        "full_ratio": math.exp(-way * spread),
    }
    if v["froth_height"] is not None:
        out["clear_liquid"] = v["froth_height"] * share
    if v["counting_time"] is not None:
        noise = v["measured_counts"] / seen**2 + v["vapor_counts"] / empty**2
        out["density_error"] = math.sqrt(noise / v["counting_time"]) / way
        if out["density_error"] > 0.1 * spread:
            ctx.warn(
                "few_counts", "The error of counting is more than a tenth of the density of the liquid: count longer."
            )
    names = ("wall_thickness", "wall_absorption", "dose_constant", "source_distance", "wanted_dose_rate")
    given = [v[name] is not None for name in names]
    if any(given):
        if not all(given):
            raise value_error(CALC_ID, "for the source some data are missing.", "It needs " + ", ".join(names) + ".")
        if v["source_distance"] <= v["path_length"]:
            raise value_error(CALC_ID, "the detector would stand inside the column.", "Check the distance.")
        depth = 2.0 * 0.1 * v["wall_absorption"] * v["wall_density"] * v["wall_thickness"] / 1000.0
        if depth > 50.0:
            raise scope_error(CALC_ID, "no rays pass these walls.", "Check the thickness and its unit.")
        out["wall_factor"] = math.exp(-depth)
        bare = v["wanted_dose_rate"] * v["source_distance"] ** 2 / (1000.0 * v["dose_constant"])
        out["activity_vapor"] = bare * math.exp(depth + way * v["vapor_density"])
        out["activity"] = out["activity_vapor"] / ratio
    if share > 0.9:
        ctx.warn("full", "Nearly all of the path is liquid: the column is flooded at this height.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gamma scan of a column: density of the froth, clear liquid and the source it needs",
        version="1.0.0",
        summary=(
            "What the count rates of a gamma scan say about a tray or a packed bed: mean density along the ray, "
            "liquid share and clear liquid height, how sure this is, and the activity of the source."
        ),
        keywords=(
            "gamma scan column",
            "gamma ray scanning distillation tower",
            "froth density gamma absorption",
            "clear liquid height gamma scan",
            "radioactive source activity column scan",
            "tray flooding gamma scan",
            "伽马扫描",
            "塔 伽马射线扫描",
            "γ扫描 液层高度",
            "伽马扫描 放射源 活度",
            "塔板 液泛 扫描",
        ),
        inputs=(
            positive("path_length", "Way of the ray through the inside of the column.", "m", "L_i"),
            positive(
                "absorption",
                "Mass absorption coefficient of the liquid for the energy of the source.",
                "cm**2/g",
                "μ_m",
            ),
            positive("vapor_counts", "Count rate through the space with vapour only.", "1/s", "N_v"),
            positive("measured_counts", "Count rate at the height of the froth or in the packing.", "1/s", "N_m"),
            Param(
                "background",
                "Count rate without the source.",
                unit="1/s",
                symbol="N_b",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l"),
            Param(
                "vapor_density",
                "Density of the vapour.",
                unit="kg/m**3",
                symbol="ρ_v",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            positive("froth_height", "Height of the froth on the tray, from the scan.", "mm", "h_F", required=False),
            positive("counting_time", "Time for which each point is counted.", "s", "t_z", required=False),
            positive("wall_thickness", "Thickness of one wall.", "mm", "s_w", required=False),
            positive("wall_density", "Density of the wall.", "kg/m**3", "ρ_w", default=7850.0, default_reason="steel"),
            positive(
                "wall_absorption",
                "Mass absorption coefficient of the wall for the energy of the source.",
                "cm**2/g",
                "μ_w",
                required=False,
            ),
            positive(
                "dose_constant",
                "Dose rate of the source at 1 m for an activity of 1 GBq.",
                "mSv/h",
                "Γ",
                required=False,
            ),
            positive("source_distance", "Distance from the source to the detector.", "m", "d", required=False),
            positive("wanted_dose_rate", "Dose rate that the detector needs.", "uSv/h", "H_d", required=False),
        ),
        outputs=(
            Output("mean_density", "Mean density along the ray.", "kg/m**3", "ρ_m"),
            Output("liquid_share", "Share of liquid along the ray.", "%", "φ_l"),
            Output("clear_liquid", "Clear liquid on the tray.", "mm", "h_L"),
            Output("count_ratio", "Net count rate over that through vapour.", "1", "r_N"),
            Output("full_ratio", "The same for a column full of liquid.", "1", "r_f"),
            Output("density_error", "Standard error of the density from the counting.", "kg/m**3", "σ_ρ"),
            Output("wall_factor", "Share of the rays that passes both walls.", "1", "f_w"),
            Output("activity_vapor", "Activity for the wanted dose rate through vapour.", "GBq", "A_v"),
            Output("activity", "Activity for it at the height of the measurement.", "GBq", "A_m"),
        ),
        formulas=(
            "r_N = (N_m − N_b)/(N_v − N_b)",
            "ρ_m = ρ_v + ln(1/r_N)/(μ_m·L_i)",
            "φ_l = 100·(ρ_m − ρ_v)/(ρ_l − ρ_v), h_L = h_F·φ_l/100",
            "r_f = exp[−μ_m·(ρ_l − ρ_v)·L_i]",
            "σ_ρ = √{N_m/[t_z·(N_m − N_b)²] + N_v/[t_z·(N_v − N_b)²]}/(μ_m·L_i)",
            "f_w = exp(−2·μ_w·ρ_w·s_w)",
            "A_v = H_d·d²/(1000·Γ·f_w)·exp(μ_m·ρ_v·L_i), Γ at 1 m, d in m, A_m = A_v/r_N",
        ),
        assumptions=(
            (
                "The absorption follows the law of Lambert and Beer for a narrow ray of one energy. Scattered rays "
                "that still reach the detector are left out."
            ),
            "Both measurements see the same walls and internals. Vapour takes up as much per mass as the liquid.",
        ),
        limitations=(
            (
                "The coefficients depend on the energy of the source. Take them from tables, for example those of "
                "NIST, for the substances at hand."
            ),
            ("Scattered rays make the density look lower than it is, more so with an open detector and a wide column."),
            (
                "The activity is for planning only. Radioactive sources need a licence, trained people and measured "
                "dose rates."
            ),
        ),
        sources=(BEER,),
        related=(
            "mechanical/X-7303",
            "mechanical/X-3103",
            "mechanical/X-4001",
            "mechanical/S-4004",
        ),
        formula=_formula,
    )
)
