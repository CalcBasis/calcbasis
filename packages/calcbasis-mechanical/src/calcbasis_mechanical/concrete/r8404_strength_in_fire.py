"""mechanical/R-8404 — Strength of hot concrete and bars (EN 1992-1-2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    BAR_STRENGTH,
    CYLINDER,
    ES,
    check_range,
)
from ._fire_en import (
    AGGREGATE,
    BAR_PROCESS,
    SCOPE_FIRE,
    concrete_in_fire,
    en1992_fire,
    steel_in_fire,
)

CALC_ID = "mechanical/R-8404"


def _formula(v, ctx):
    theta, bar = v["temperature"], v["bar_temperature"]
    if bar is None:
        bar = theta
    check_range("en1992", v["concrete_strength"], v["yield_strength"], CALC_ID)
    if v["concrete_strength"] > 50.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: only for concrete up to C50/60.",
            hint="Stronger concrete loses its strength faster. EN 1992-1-2, section 6, has its own values.",
        )
    share, peak, end = concrete_in_fire(v["aggregate"], theta)
    top = share * v["concrete_strength"]
    strength, limit, modulus = steel_in_fire(v["bar_process"], bar)
    fy, fp, es = strength * v["yield_strength"], limit * v["yield_strength"], modulus * ES
    result = {
        "concrete_factor": share,
        "hot_concrete_strength": top,
        "tension_factor": min(max(1.0 - (theta - 100.0) / 500.0, 0.0), 1.0),
        "bar_factor": strength,
        "hot_yield_strength": fy,
        "hot_limit": fp,
        "hot_modulus": es / 1000.0,
    }
    if theta <= 1100.0 * (1.0 + 1e-12):
        result.update({"peak_strain": peak, "end_strain": end})
    if share < 0.5:
        ctx.warn(
            "weak_concrete",
            "The concrete has lost more than half of its strength. The 500 °C isotherm method leaves out all concrete above 500 °C.",
        )
    strain = v["strain"]
    if strain is None:
        return result
    e = strain / 1000.0
    if theta <= 1100.0 * (1.0 + 1e-12):
        if strain <= peak:
            r = strain / peak
            result["concrete_stress"] = 3.0 * r * top / (2.0 + r**3)
        else:
            result["concrete_stress"] = max(top * (end - strain) / (end - peak), 0.0)
    if es > 0.0:
        ep = fp / es
        if e <= ep:
            stress = e * es
        elif e < 0.02:
            c = (fy - fp) ** 2 / ((0.02 - ep) * es - 2.0 * (fy - fp)) if fy > fp else 0.0
            a = math.sqrt((0.02 - ep) * (0.02 - ep + c / es))
            b = math.sqrt(c * (0.02 - ep) * es + c * c)
            stress = fp - c + b / a * math.sqrt(a * a - (0.02 - e) ** 2)
        elif e <= 0.15:
            stress = fy
        else:
            stress = max(fy * (1.0 - (e - 0.15) / 0.05), 0.0)
        result["bar_stress"] = stress
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Strength of hot concrete and bars (EN 1992-1-2)",
        version="1.0.0",
        summary="Strength, strains and stiffness of normal concrete and of ribbed bars at a high temperature, to EN 1992-1-2, 3.2, with the stress at a given strain.",
        keywords=(
            "fire",
            "elevated temperature",
            "concrete strength",
            "reinforcement",
            "reduction factor",
            "stress-strain curve",
            "EN 1992-1-2",
            "Eurocode 2",
            "抗火",
            "高温强度",
            "强度折减系数",
            "应力应变曲线",
        ),
        inputs=(
            Param(
                "temperature",
                "Temperature of the concrete at the point of interest, from a fire calculation.",
                unit="degC",
                symbol="θ_c",
                hard_min=20.0,
                hard_max=1200.0,
            ),
            positive(
                "strain",
                "Strain at which to give the stress of the concrete in compression and of the bars.",
                "mm/m",
                "ε",
                False,
            ),
            Param(
                "bar_temperature",
                "Temperature of the bars, if it differs from that of the concrete.",
                unit="degC",
                symbol="θ_s",
                required=False,
                hard_min=20.0,
                hard_max=1200.0,
            ),
            CYLINDER,
            BAR_STRENGTH,
            AGGREGATE,
            BAR_PROCESS,
        ),
        outputs=(
            Output("concrete_factor", "Strength of the concrete over its strength at 20 °C.", "1", "k_c"),
            Output("hot_concrete_strength", "Strength of the hot concrete.", "MPa", "f_cθ"),
            Output("tension_factor", "The same ratio for the strength in tension.", "1", "k_ct"),
            Output("bar_factor", "Strength of the bars over their strength at 20 °C.", "1", "k_s"),
            Output(
                "hot_yield_strength", "Highest stress of the hot bars, reached at a strain of 20 mm/m.", "MPa", "f_syθ"
            ),
            Output("hot_limit", "Stress of the hot bars up to which they stay elastic.", "MPa", "f_spθ"),
            Output("hot_modulus", "Modulus of the hot bars.", "GPa", "E_sθ"),
            Output("peak_strain", "Strain of the concrete at its highest stress.", "mm/m", "ε_c1"),
            Output("end_strain", "Strain at the end of the falling branch.", "mm/m", "ε_cu1"),
            Output("concrete_stress", "Stress of the concrete at the strain.", "MPa", "σ_c"),
            Output("bar_stress", "Stress of the bars at the strain.", "MPa", "σ_s"),
        ),
        formulas=(
            "f_cθ = k_c·f_ck, f_syθ = k_s·f_yk, with k_c, k_s, f_spθ, E_sθ, ε_c1 and ε_cu1 from Tables 3.1 and 3.2a, linear between the temperatures",
            "k_ct = 1 up to 100 °C, then 1 − (θ_c − 100)/500, not below 0",
            "ε ≤ ε_c1: σ_c = 3·ε·f_cθ/(ε_c1·(2 + (ε/ε_c1)³)), then a straight line down to zero at ε_cu1",
            "ε ≤ f_spθ/E_sθ: σ_s = ε·E_sθ",
            "up to 20 mm/m: σ_s = f_spθ − c + (b/a)·√(a² − (0.02 − ε)²), with a, b, c of Figure 3.3",
            "20 to 150 mm/m: σ_s = f_syθ, then a straight line down to zero at 200 mm/m",
        ),
        assumptions=(
            "The strengths are characteristic values. In a fire the partial factors are 1.0.",
            "The heating is between 2 and 50 K per minute, as in most fires. Creep is inside the values.",
        ),
        limitations=(
            SCOPE_FIRE,
            "For normal concrete up to C50/60 with a density of 2000 to 2600 kg/m³, and for bars of class N, which is the recommended class.",
            "The end of the bar curve is that of ductility classes B and C. Class A bars break earlier, at a strain between 50 and 100 mm/m.",
            "Concrete does not get its strength back when it cools down.",
            "No loss from spalling is counted.",
        ),
        sources=(
            en1992_fire("3.2.2, Table 3.1, Figures 3.1 and 3.2", "Concrete."),
            en1992_fire("3.2.3, Table 3.2a, Figure 3.3", "Bars, class N."),
        ),
        related=(
            "mechanical/R-8405",
            "mechanical/R-8406",
            "mechanical/R-8401",
            "mechanical/G-8405",
        ),
        formula=_formula,
    )
)
