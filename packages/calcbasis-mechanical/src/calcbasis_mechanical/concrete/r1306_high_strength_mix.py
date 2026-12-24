"""mechanical/R-1306 — Mix design of high strength concrete (JGJ/T 281)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, not_negative, positive, zero
from ._mix import CUBE, jgj55

CALC_ID = "mechanical/R-1306"
jgj281 = _read(
    "JGJ/T 281-2012, Technical specification for application of high strength concrete",
    _MOHURD,
    2012,
    _LIBRARY + "d7550bbe3c.html",
)
# Table 6.0.3: water-binder ratio and binder in kg/m³ up to C75, C95 and C100
RANGES = (
    (80.0, (0.28, 0.34), (480.0, 560.0)),
    (100.0, (0.26, 0.28), (520.0, 580.0)),
    (101.0, (0.24, 0.26), (550.0, 600.0)),
)


def _formula(v, ctx):
    grade = v["cube_strength"]
    if grade < 60.0:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: these rules start at C60.", hint="Use R-1301 for ordinary concrete."
        )
    ratios, binders = next((a, b) for limit, a, b in RANGES if grade < limit)
    ratio = v["water_binder_ratio"] if v["water_binder_ratio"] is not None else sum(ratios) / 2.0
    binder = v["binder_mass"] if v["binder_mass"] is not None else sum(binders) / 2.0
    if not ratios[0] * (1.0 - 1e-9) <= ratio <= ratios[1] * (1.0 + 1e-9):
        ctx.warn("ratio_outside", "The water-binder ratio is outside the range of Table 6.0.3. Tests must justify it.")
    if not binders[0] * (1.0 - 1e-9) <= binder <= binders[1] * (1.0 + 1e-9):
        ctx.warn("binder_outside", "The binder is outside the range of Table 6.0.3. Tests must justify it.")
    ash, slag, fume = v["fly_ash_share"] / 100.0, v["slag_share"] / 100.0, v["silica_fume_share"] / 100.0
    minerals = ash + slag + fume
    if minerals >= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the mineral admixtures must leave room for cement.",
            hint="All shares are parts of the binder.",
        )
    if not 0.25 * (1.0 - 1e-9) <= minerals <= 0.40 * (1.0 + 1e-9):
        ctx.warn("minerals_outside", "The mineral admixtures together should be 25 to 40 % of the binder (6.0.3).")
    if fume > 0.10 * (1.0 + 1e-9):
        ctx.warn("much_silica_fume", "Silica fume should be at most 10 % of the binder (6.0.3).")
    sand_ratio = v["sand_ratio"] / 100.0
    if not 0.35 * (1.0 - 1e-9) <= sand_ratio <= 0.42 * (1.0 + 1e-9):
        ctx.warn("sand_outside", "The sand should be 35 to 42 % of all aggregate (Table 6.0.3).")
    water = ratio * binder
    aggregate = v["fresh_density"] - water - binder
    if aggregate <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: binder and water leave no room for aggregate.",
            hint="Check fresh_density, in kg/m³, and binder_mass.",
        )
    cement = binder * (1.0 - minerals)
    result = {
        "target_strength": 1.15 * grade,
        "water": water,
        "binder": binder,
        "cement": cement,
        "fly_ash": binder * ash,
        "slag": binder * slag,
        "silica_fume": binder * fume,
        "sand": aggregate * sand_ratio,
        "stone": aggregate * (1.0 - sand_ratio),
        "ratio_used": ratio,
        "least_ratio": ratios[0],
        "largest_ratio": ratios[1],
        "least_binder": binders[0],
        "largest_binder": binders[1],
    }
    if v["cement_alkali"] is not None:
        parts = (
            cement * v["cement_alkali"]
            + binder * ash * v["fly_ash_alkali"] / 6.0
            + binder * slag * v["slag_alkali"] / 2.0
            + binder * fume * v["silica_fume_alkali"] / 2.0
        )
        result["alkali"] = parts / 100.0 + v["other_alkali"]
        if result["alkali"] > 3.0 * (1.0 + 1e-9):
            ctx.warn(
                "much_alkali",
                "The alkali is above 3.0 kg/m³, the limit where alkali-aggregate reaction must be prevented (6.0.4).",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Mix design of high strength concrete (JGJ/T 281)",
        version="1.0.0",
        summary="Target strength, ranges for water-binder ratio, binder and sand, the masses of one cubic metre and the alkali content of concrete from C60 to C100, to JGJ/T 281, chapter 6.",
        keywords=(
            "high strength concrete",
            "C60",
            "C80",
            "C100",
            "mix design",
            "silica fume",
            "water-binder ratio",
            "alkali content",
            "高强混凝土",
            "配合比",
            "硅灰",
            "水胶比",
            "碱含量",
            "JGJ/T 281",
        ),
        inputs=(
            CUBE,
            positive("water_binder_ratio", "Water over binder. Left out: the middle of the range.", "1", "k_w", False),
            positive(
                "binder_mass", "All binder in a cubic metre. Left out: the middle of the range.", "kg", "m_b0", False
            ),
            Param(
                "fly_ash_share",
                "Fly ash as a share of the binder.",
                unit="percent",
                symbol="β_f",
                default=15.0,
                default_reason="a start for the tests",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "slag_share",
                "Slag as a share of the binder.",
                unit="percent",
                symbol="β_g",
                default=10.0,
                default_reason="a start for the tests",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "silica_fume_share",
                "Silica fume as a share of the binder.",
                unit="percent",
                symbol="β_s",
                default=5.0,
                default_reason="a start for the tests",
                hard_min=0.0,
                hard_max=30.0,
            ),
            Param(
                "sand_ratio",
                "Sand as a share of all aggregate.",
                unit="percent",
                symbol="S_p",
                default=38.0,
                default_reason="inside 35 to 42 %",
                hard_min=20.0,
                hard_max=60.0,
            ),
            Param(
                "fresh_density",
                "Assumed mass of a cubic metre of fresh concrete.",
                unit="kg/m**3",
                symbol="ρ_0",
                default=2450.0,
                default_reason="typical for high strength concrete; correct it with the trial batch",
                hard_min=2000.0,
                hard_max=2800.0,
            ),
            not_negative("cement_alkali", "Alkali of the cement (as Na2O).", "percent", "a_c", False),
            zero("fly_ash_alkali", "Alkali of the fly ash. One sixth counts.", "percent", "a_f", "not given"),
            zero("slag_alkali", "Alkali of the slag. Half counts.", "percent", "a_g", "not given"),
            zero("silica_fume_alkali", "Alkali of the silica fume. Half counts.", "percent", "a_s", "not given"),
            zero(
                "other_alkali",
                "Alkali from admixtures, water and aggregate in a cubic metre.",
                "kg",
                "A_o",
                "not given",
            ),
        ),
        outputs=(
            Output("target_strength", "Smallest target strength of the mix.", "MPa", "f_cu0"),
            Output("binder", "All binder.", "kg", "m_b"),
            Output("water", "Water.", "kg", "m_w"),
            Output("cement", "Cement.", "kg", "m_c"),
            Output("fly_ash", "Fly ash.", "kg", "m_f"),
            Output("slag", "Slag.", "kg", "m_gs"),
            Output("silica_fume", "Silica fume.", "kg", "m_sf"),
            Output("sand", "Sand.", "kg", "m_s"),
            Output("stone", "Stones.", "kg", "m_g"),
            Output("alkali", "Alkali that counts in a cubic metre. Only with cement_alkali.", "kg", "A_t"),
            Output("ratio_used", "Water over binder in this mix.", "1", "w_b"),
            Output("least_ratio", "Smallest water-binder ratio of the table.", "1", "w_1"),
            Output("largest_ratio", "Largest water-binder ratio of the table.", "1", "w_2"),
            Output("least_binder", "Least binder of the table.", "kg", "m_1"),
            Output("largest_binder", "Most binder of the table.", "kg", "m_2"),
        ),
        formulas=(
            "f_cu0 = 1.15·f_cuk",
            "C60 to below C80: w_1 = 0.28, w_2 = 0.34, m_1 = 480 kg, m_2 = 560 kg",
            "C80 to below C100: 0.26, 0.28, 520 kg, 580 kg; C100: 0.24, 0.26, 550 kg, 600 kg",
            "m_w = w_b·m_b, m_c = m_b·(1 − β_f − β_g − β_s)",
            "m_f = β_f·m_b, m_gs = β_g·m_b, m_sf = β_s·m_b",
            "m_s = S_p·(ρ_0 − m_w − m_b), m_g = (1 − S_p)·(ρ_0 − m_w − m_b)",
            "A_t = m_c·a_c + m_f·a_f/6 + m_gs·a_g/2 + m_sf·a_s/2 + A_o ≤ 3.0 kg",
        ),
        assumptions=(
            "All masses are for one cubic metre.",
            "Sand and stones are dry.",
            "The method of assumed mass gives sand and stones.",
        ),
        limitations=(
            "Follows JGJ/T 281-2012. No newer edition was found in December 2026; check before use.",
            "This is the first trial mix. The final mix needs tests (6.0.5 and later).",
            "The ratio is a choice from the table. No formula gives the strength of such concrete from the ratio.",
        ),
        sources=(
            jgj281("6.0.2", "Target strength."),
            jgj281("6.0.3", "Ranges of the mix."),
            jgj281("6.0.4", "Alkali."),
            jgj55("5.5.2", "Method of assumed mass."),
        ),
        related=(
            "mechanical/R-1301",
            "mechanical/R-1302",
            "mechanical/R-1305",
        ),
        formula=_formula,
    )
)
