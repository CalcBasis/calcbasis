"""mechanical/R-1301 — Concrete mix design: target strength, water-binder ratio, water and binder (JGJ 55)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._mix import CUBE, SCOPE_MIX, jgj55

CALC_ID = "mechanical/R-1301"
# α_a, α_b of table 5.1.2 and γ_c of table 5.1.4
STONE = {"crushed": (0.53, 0.20), "gravel": (0.49, 0.13)}
CEMENT_SPARE = {"32.5": 1.12, "42.5": 1.16, "52.5": 1.10}


def _formula(v, ctx):
    grade = v["cube_strength"]
    if grade >= 60.0:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the formulas hold below C60.", hint="Stronger concrete needs trial mixes."
        )
    if v["scatter"] is None:
        scatter = 4.0 if grade <= 20.0 else (5.0 if grade < 50.0 else 6.0)
    else:
        scatter = max(v["scatter"], 3.0 if grade <= 30.0 else 4.0)
    target = grade + 1.645 * scatter
    cement = v["cement_strength"]
    if cement is None:
        cement = CEMENT_SPARE[v["cement_class"]] * float(v["cement_class"])
    ash, slag = v["fly_ash_share"] / 100.0, v["slag_share"] / 100.0
    if ash + slag >= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: fly ash and slag must leave room for cement.",
            hint="Both shares are parts of the binder.",
        )
    for share, name in ((ash, "fly_ash_factor"), (slag, "slag_factor")):
        if share > 0.0 and v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed with this binder.",
                hint="Read it from table 5.1.3 of JGJ 55 for the share.",
            )
    binder = cement * (v["fly_ash_factor"] if ash > 0.0 else 1.0) * (v["slag_factor"] if slag > 0.0 else 1.0)
    a, b = STONE[v["stone"]]
    ratio = by_strength = a * binder / (target + a * b * binder)
    if v["largest_ratio"] is not None:
        ratio = min(ratio, v["largest_ratio"])
    slump = v["slump"]
    water = (v["base_water"] + 5.0 * max(slump - 90.0, 0.0) / 20.0) * (1.0 - v["water_cut"] / 100.0)
    mass = water / ratio
    result = {
        "target_strength": target,
        "scatter_used": scatter,
        "binder_strength": binder,
        "ratio_by_strength": by_strength,
        "water_binder_ratio": ratio,
        "water": water,
        "binder": mass,
        "cement": mass * (1.0 - ash - slag),
        "fly_ash": mass * ash,
        "slag": mass * slag,
        "admixture": mass * v["admixture_share"] / 100.0,
    }
    if v["base_sand_ratio"] is not None:
        result["sand_ratio"] = v["base_sand_ratio"] + max(slump - 60.0, 0.0) / 20.0
    if not 0.30 <= by_strength <= 0.68:
        ctx.warn(
            "ratio_outside_tests",
            "The strength formula was fitted to water-binder ratios from 0.30 to 0.68. Rely on trial mixes here.",
        )
    if ratio < 0.40:
        ctx.warn(
            "low_ratio", "Below a ratio of 0.40 the water tables of JGJ 55 do not hold. Find the water by trial mixes."
        )
    if slump > 180.0:
        ctx.warn("high_slump", "Above a slump of 180 mm less extra water is needed than taken here.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Concrete mix design: target strength, water-binder ratio, water and binder (JGJ 55)",
        version="1.0.0",
        summary="Target strength, water-binder ratio, water, cement, fly ash, slag, admixture and sand ratio of one cubic metre of normal concrete up to C55, to JGJ 55.",
        keywords=(
            "concrete mix design",
            "target strength",
            "water-cement ratio",
            "water-binder ratio",
            "cement content",
            "fly ash",
            "sand ratio",
            "JGJ 55",
            "配合比",
            "配制强度",
            "水胶比",
            "水灰比",
            "用水量",
            "胶凝材料用量",
            "砂率",
        ),
        inputs=(
            CUBE,
            positive(
                "scatter",
                "Standard deviation of the strength from at least 30 results of the last months. Left out: the value of table 4.0.2.",
                "MPa",
                "σ_m",
                False,
            ),
            Param("stone", "crushed stone or gravel.", kind="choice", choices=("crushed", "gravel")),
            Param(
                "cement_class",
                "Strength class of the cement.",
                kind="choice",
                choices=("32.5", "42.5", "52.5"),
                default="42.5",
                default_reason="usual for structures",
            ),
            positive(
                "cement_strength",
                "Measured strength of the cement at 28 days. Left out: the class times a factor.",
                "MPa",
                "f_ce",
                False,
            ),
            Param(
                "fly_ash_share",
                "Fly ash as a share of the binder.",
                unit="percent",
                symbol="β_f",
                default=0.0,
                default_reason="no fly ash",
                hard_min=0.0,
                hard_max=60.0,
            ),
            positive("fly_ash_factor", "Factor for fly ash from table 5.1.3 for that share.", "1", "γ_f", False),
            Param(
                "slag_share",
                "Ground slag as a share of the binder.",
                unit="percent",
                symbol="β_g",
                default=0.0,
                default_reason="no slag",
                hard_min=0.0,
                hard_max=70.0,
            ),
            positive("slag_factor", "Factor for slag from table 5.1.3 for that share.", "1", "γ_s", False),
            Param(
                "slump",
                "Slump of the fresh concrete.",
                unit="mm",
                symbol="S",
                default=90.0,
                default_reason="the wettest row of the water table",
                hard_min=10.0,
                hard_max=260.0,
            ),
            positive(
                "base_water",
                "Water per cubic metre from table 5.2.1-2 for the stone. Use the row of the slump, or the row 75 to 90 mm for more slump.",
                "kg/m**3",
                "m_w1",
            ),
            Param(
                "water_cut",
                "Water saved by the admixture.",
                unit="percent",
                symbol="β",
                default=0.0,
                default_reason="no admixture",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "admixture_share",
                "Admixture as a share of the binder.",
                unit="percent",
                symbol="β_a",
                default=0.0,
                default_reason="no admixture",
                hard_min=0.0,
                hard_max=10.0,
            ),
            positive("largest_ratio", "Largest water-binder ratio that durability allows.", "1", "W_m", False),
            positive(
                "base_sand_ratio", "Sand ratio from table 5.4.2 for a slump of up to 60 mm.", "percent", "β_s0", False
            ),
        ),
        outputs=(
            Output("target_strength", "Mean strength to aim for.", "MPa", "f_cu0"),
            Output("water_binder_ratio", "Water over binder that is used.", "1", "W_B"),
            Output("water", "Water per cubic metre.", "kg/m**3", "m_w0"),
            Output("binder", "Binder per cubic metre.", "kg/m**3", "m_b0"),
            Output("cement", "Cement per cubic metre.", "kg/m**3", "m_c0"),
            Output("fly_ash", "Fly ash per cubic metre.", "kg/m**3", "m_f0"),
            Output("slag", "Slag per cubic metre.", "kg/m**3", "m_g"),
            Output("admixture", "Admixture per cubic metre.", "kg/m**3", "m_a0"),
            Output("sand_ratio", "Sand over all aggregate. Only with base_sand_ratio.", "percent", "β_s"),
            Output("ratio_by_strength", "Water over binder that the strength allows.", "1", "W_s"),
            Output("binder_strength", "Strength of the binder at 28 days.", "MPa", "f_b"),
            Output("scatter_used", "Standard deviation that counts.", "MPa", "σ"),
        ),
        formulas=(
            "f_cu0 = f_cuk + 1.645·σ",
            "W_s = α_a·f_b/(f_cu0 + α_a·α_b·f_b), W_B = min(W_s, W_m)",
            "f_b = γ_f·γ_s·f_ce, f_ce = γ_c·class",
            "m_w0 = (m_w1 + 5·(S − 90)/20)·(1 − β), the slump term only above 90 mm",
            "m_b0 = m_w0/W_B, m_f0 = β_f·m_b0, m_g = β_g·m_b0, m_c0 = m_b0 − m_f0 − m_g",
            "m_a0 = β_a·m_b0",
            "β_s = β_s0 + (S − 60)/20 in percent, only above 60 mm",
        ),
        assumptions=(
            "The aggregate is dry.",
            "A measured σ counts with at least 3 MPa up to C30 and 4 MPa above.",
        ),
        limitations=(
            SCOPE_MIX,
            "The tables for water, sand ratio, fly ash and slag are not in the calculation. Read the values and enter them.",
            "Least binder content and the most fly ash and slag (3.0.4, 3.0.5) are not checked.",
            "Sand and stone follow in mechanical/R-1302.",
        ),
        sources=(
            jgj55("4.0.1, 4.0.2, 5.1.1 to 5.4.2", "Target strength, water-binder ratio, water, binder and sand ratio."),
        ),
        related=(
            "mechanical/R-1302",
            "mechanical/R-1303",
            "mechanical/R-1304",
        ),
        formula=_formula,
    )
)
