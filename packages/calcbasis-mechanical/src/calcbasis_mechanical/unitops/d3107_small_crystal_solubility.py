"""mechanical/D-3107 — solubility of small crystals."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GIBBS_THOMSON, one_of, positive, scope_error

CALC_ID = "mechanical/D-3107"


def _formula(v, ctx):
    rt = 8.314463 * (v["temperature"] + 273.15)
    # size in µm times ln of the ratio
    product = 4.0 * v["interfacial_energy"] / 1000.0 * v["molar_volume"] * 1e-6 / (v["ion_count"] * rt) * 1e6
    if one_of(CALC_ID, v, ("crystal_size", "solubility_ratio")) == "crystal_size":
        size = v["crystal_size"]
        exponent = product / size
        if exponent > 10.0:
            raise scope_error(CALC_ID, "a crystal this small is only a few molecules.", "Give a size above 1 nm.")
        ratio = math.exp(exponent)
    else:
        ratio = v["solubility_ratio"]
        if ratio <= 1.0:
            raise scope_error(CALC_ID, "small crystals are more soluble than large ones.", "Use a ratio above 1.")
        size = product / math.log(ratio)
    if size < 0.005:
        ctx.warn("few_molecules", "Below about 5 nm the surface energy is no longer that of a large crystal.")
    out = {
        "size_result": size,
        "ratio_result": ratio,
        "solubility_increase": ratio - 1.0,
        "one_percent_size": product / math.log(1.01),
    }
    if v["solubility"] is not None:
        out["small_solubility"] = v["solubility"] * ratio
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Solubility of small crystals (Gibbs-Thomson)",
        version="1.0.0",
        summary=(
            "Higher solubility of very small crystals and the size that neither grows nor dissolves at a given "
            "supersaturation, which explains why large crystals grow at the cost of small ones."
        ),
        keywords=(
            "Gibbs-Thomson effect",
            "Ostwald ripening",
            "Ostwald-Freundlich equation",
            "nanoparticle solubility",
            "critical crystal size",
            "奥斯特瓦尔德熟化",
            "小晶体溶解度",
            "吉布斯汤姆逊",
            "晶体粒径与溶解度",
        ),
        inputs=(
            positive(
                "crystal_size", "Diameter of the crystals. Give it, or the solubility ratio.", "um", "L", required=False
            ),
            positive(
                "solubility_ratio",
                "Concentration over the solubility of large crystals, to find the size in balance.",
                "1",
                "S",
                required=False,
            ),
            Param("temperature", "Temperature.", unit="degC", symbol="t", hard_min=-100.0, hard_max=1000.0),
            positive(
                "interfacial_energy",
                "Energy of the surface between crystal and solution.",
                "mJ/m**2",
                "γ",
                hard_max=2000.0,
            ),
            positive(
                "molar_volume",
                "Volume of one mole of the crystal, its molar mass over its density.",
                "cm**3/mol",
                "V_m",
                hard_max=100000.0,
            ),
            Param(
                "ion_count",
                "Ions per formula unit, 1 for molecules.",
                symbol="ν",
                hard_min=1,
                whole=True,
                required=False,
                default=1,
                default_reason="molecules",
                hard_max=10,
            ),
            positive("solubility", "Solubility of large crystals.", "kg/m**3", "c_s", required=False),
        ),
        outputs=(
            Output("size_result", "Diameter of the crystals in balance.", "um", "L_c"),
            Output("ratio_result", "Solubility over that of large crystals.", "1", "R_s"),
            Output("solubility_increase", "Relative increase of the solubility.", "1", "σ_s"),
            Output("one_percent_size", "Diameter at which the solubility is one percent higher.", "um", "L_1"),
            Output("small_solubility", "Solubility of the small crystals.", "kg/m**3", "c_L"),
        ),
        formulas=(
            "ln R_s = 4·γ·V_m/(ν·R·T·L)",
            "L_c = 4·γ·V_m/(ν·R·T·ln S)",
            "σ_s = R_s − 1, c_L = c_s·R_s",
            "L_1 = 4·γ·V_m/(ν·R·T·ln 1.01)",
        ),
        assumptions=(
            ("The crystals are spheres with one surface energy on all faces."),
            ("The solution is ideal."),
        ),
        limitations=(
            ("The effect is only noticeable below about one micrometre. The speed of ripening is not calculated."),
        ),
        sources=(GIBBS_THOMSON,),
        related=(
            "mechanical/D-3101",
            "mechanical/D-3006",
            "mechanical/D-3104",
        ),
        formula=_formula,
    )
)
