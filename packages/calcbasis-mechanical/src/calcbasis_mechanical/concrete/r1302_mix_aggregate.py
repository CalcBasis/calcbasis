"""mechanical/R-1302 — Sand and stone of a concrete mix by the mass method or the volume method (JGJ 55)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._mix import SCOPE_MIX, jgj55

CALC_ID = "mechanical/R-1302"


def _formula(v, ctx):
    water, cement, addition = v["water"], v["cement"], v["addition"]
    share = v["sand_ratio"] / 100.0
    paste = water + cement + addition
    result = {}
    if v["method"] == "mass":
        whole = v["fresh_mass"]
        rest = whole - paste
        if not 2350.0 <= whole <= 2450.0:
            ctx.warn("unusual_mass", "JGJ 55 takes 2350 to 2450 kg for one cubic metre of fresh concrete.")
    else:
        if v["sand_density"] is None or v["stone_density"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the volume method needs sand_density and stone_density.",
                hint="Measure both, for example 2650 kg/m³.",
            )
        if addition > 0.0 and v["addition_density"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: addition_density is needed with an addition.",
                hint="Fly ash has about 2200 kg/m³, slag about 2900 kg/m³.",
            )
        used = water / 1000.0 + cement / v["cement_density"] + v["air"] / 100.0
        if addition > 0.0:
            used += addition / v["addition_density"]
        result["paste_volume"] = 1000.0 * used
        rest = max(1.0 - used, 0.0) / (share / v["sand_density"] + (1.0 - share) / v["stone_density"])
        whole = paste + rest
    if rest <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: water and binder leave no room for sand and stone.",
            hint="All masses are for one cubic metre.",
        )
    sand = share * rest
    result.update(
        {
            "sand": sand,
            "stone": rest - sand,
            "aggregate": rest,
            "total_mass": whole,
            "sand_part": sand / (cement + addition),
            "stone_part": (rest - sand) / (cement + addition),
            "water_part": water / (cement + addition),
        }
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Sand and stone of a concrete mix by the mass method or the volume method (JGJ 55)",
        version="1.0.0",
        summary="Sand and coarse aggregate for one cubic metre of concrete when water, cement and additions are known, by the mass method or the absolute volume method, to JGJ 55.",
        keywords=(
            "concrete mix design",
            "absolute volume method",
            "mass method",
            "fine aggregate",
            "coarse aggregate",
            "mix proportions",
            "JGJ 55",
            "配合比",
            "砂石用量",
            "质量法",
            "体积法",
            "假定容重法",
        ),
        inputs=(
            Param(
                "method",
                "mass takes the weight of fresh concrete as known. volume adds up the volumes of all parts.",
                kind="choice",
                choices=("mass", "volume"),
                default="mass",
                default_reason="the usual way",
            ),
            positive("water", "Water per cubic metre.", "kg/m**3", "m_w0"),
            positive("cement", "Cement per cubic metre.", "kg/m**3", "m_c0"),
            Param(
                "addition",
                "Fly ash, slag and other additions per cubic metre.",
                unit="kg/m**3",
                symbol="m_f0",
                default=0.0,
                default_reason="cement only",
                hard_min=0.0,
            ),
            Param(
                "sand_ratio",
                "Sand over all aggregate.",
                unit="percent",
                symbol="β_s",
                default=35.0,
                default_reason="a middle value",
                hard_min=5.0,
                hard_max=70.0,
            ),
            Param(
                "fresh_mass",
                "Weight of one cubic metre of fresh concrete, for the mass method.",
                unit="kg/m**3",
                symbol="m_cp",
                default=2400.0,
                default_reason="middle of 2350 to 2450",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cement_density",
                "Density of the cement.",
                unit="kg/m**3",
                symbol="ρ_c",
                default=3000.0,
                default_reason="middle of 2900 to 3100",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("addition_density", "Density of the addition.", "kg/m**3", "ρ_f", False),
            positive("sand_density", "Apparent density of the sand.", "kg/m**3", "ρ_s", False),
            positive("stone_density", "Apparent density of the stone.", "kg/m**3", "ρ_g", False),
            Param(
                "air",
                "Air in the concrete.",
                unit="percent",
                symbol="α",
                default=1.0,
                default_reason="no air-entraining admixture",
                hard_min=0.0,
                hard_max=10.0,
            ),
        ),
        outputs=(
            Output("sand", "Sand per cubic metre.", "kg/m**3", "m_s0"),
            Output("stone", "Coarse aggregate per cubic metre.", "kg/m**3", "m_g0"),
            Output("aggregate", "Sand and stone together.", "kg/m**3", "m_a"),
            Output("total_mass", "Weight of one cubic metre of the mix.", "kg/m**3", "m_t"),
            Output("sand_part", "Sand over binder by mass.", "1", "r_s"),
            Output("stone_part", "Stone over binder by mass.", "1", "r_g"),
            Output("water_part", "Water over binder by mass.", "1", "r_w"),
            Output("paste_volume", "Volume of water, binder and air. Volume method only.", "L", "V_p"),
        ),
        formulas=(
            "Mass: m_a = m_cp − m_w0 − m_c0 − m_f0",
            "Volume: m_c0/ρ_c + m_f0/ρ_f + m_g0/ρ_g + m_s0/ρ_s + m_w0/1000 + 0.01·α = 1",
            "m_s0 = β_s·m_a, m_g0 = m_a − m_s0",
            "m_t = m_w0 + m_c0 + m_f0 + m_a",
            "r_s = m_s0/(m_c0 + m_f0), r_g = m_g0/(m_c0 + m_f0), r_w = m_w0/(m_c0 + m_f0)",
        ),
        assumptions=(
            "Sand and stone are dry.",
            "Water has a density of 1000 kg/m³.",
        ),
        limitations=(
            SCOPE_MIX,
            "Wet sand and stone on site bring water with them. Take it off the water and add it to the aggregate.",
            "The admixture is left out of the balance.",
        ),
        sources=(jgj55("5.5.1, 5.5.2", "Mass method and volume method."),),
        related=(
            "mechanical/R-1301",
            "mechanical/R-1303",
        ),
        formula=_formula,
    )
)
