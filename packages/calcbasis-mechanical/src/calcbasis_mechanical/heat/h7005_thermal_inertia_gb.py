"""mechanical/H-7005 — heat storage coefficient and thermal inertia index to GB 50176."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MAX_LAYERS, gb50176, layer_table, positive

CALC_ID = "mechanical/H-7005"


GB_INERTIA = gb50176(
    "Clauses 3.4.7 to 3.4.10, table B.1",
    "Read for the heat storage coefficient and the thermal inertia index; values of table B.1 serve as verification.",
)


def _formula(v, ctx):
    out = {}
    index = resistance = capacity = 0.0
    for i, row in enumerate(v["layers"], 1):
        k, d = row["correction"] * row["conductivity"], row["thickness"] / 1000.0
        heat = row["specific_heat"] * row["density"]
        storage = math.sqrt(2.0 * math.pi * k * heat / (3.6 * v["period"]))
        out[f"storage_{i}"] = storage
        out[f"inertia_{i}"] = d / k * storage
        index += d / k * storage
        resistance += d / k
        capacity += heat * d
    return {"inertia": index, "layer_resistance": resistance, "heat_capacity": capacity, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Heat storage coefficient S and thermal inertia index D (GB 50176)",
        version="1.0.0",
        summary=(
            "Heat storage coefficient of each material and the thermal inertia index D of a wall or roof, the "
            "measure of how heavy it is and thus how far it damps the daily swing of the temperature."
        ),
        keywords=(
            "GB 50176 thermal inertia",
            "heat storage coefficient",
            "thermal mass wall index",
            "D value wall",
            "periodic heat flow",
            "热惰性指标",
            "蓄热系数",
            "D值计算",
            "围护结构热稳定性",
            "材料蓄热",
        ),
        inputs=(
            layer_table(
                "Layers from the inside to the outside. An air layer counts with the specific heat 0.",
                Param("density", "Dry density of the layer.", unit="kg/m**3", symbol="ρ_i", hard_min=0.0),
                Param("specific_heat", "Specific heat of the layer.", unit="kJ/(kg*K)", symbol="c_i", hard_min=0.0),
                Param(
                    "correction",
                    "Factor on the conductivity for moisture, joints and compression, table B.2.",
                    unit="1",
                    symbol="a_i",
                    hard_min=1.0,
                    default=1.0,
                    default_reason="conductivity already corrected",
                ),
            ),
            positive(
                "period",
                "Period of the temperature swing.",
                "hour",
                "T",
                required=False,
                default=24.0,
                default_reason="GB 50176-2016 clause 3.4.7: the daily swing",
            ),
        ),
        outputs=(
            Output("inertia", "Thermal inertia index D of the whole element.", "1", "D"),
            Output("layer_resistance", "Resistance R of the layers.", "m**2*K/W", "R"),
            Output("heat_capacity", "Heat capacity per area.", "kJ/(m**2*K)", "C_A"),
            *(
                Output(
                    f"storage_{i}",
                    f"Heat storage coefficient S of layer {i}, where there is one.",
                    "W/(m**2*K)",
                    f"S_{i}",
                )
                for i in range(1, MAX_LAYERS + 1)
            ),
            *(
                Output(f"inertia_{i}", f"Thermal inertia index of layer {i}, where there is one.", "1", f"D_{i}")
                for i in range(1, MAX_LAYERS + 1)
            ),
        ),
        formulas=(
            "S_i = √(2·π·a_i·k_i·c_i·ρ_i/(3.6·T)) (3.4.7)",
            "D_i = R_i·S_i (3.4.8), R_i = d_i/(a_i·k_i)",
            "D = Σ D_i (3.4.9), R = Σ R_i",
            "C_A = Σ c_i·ρ_i·d_i",
        ),
        assumptions=("A sinusoidal swing of the temperature with the given period.",),
        limitations=(
            (
                "For parts of different materials side by side take the mean of their D weighted with the areas "
                "(3.4.10)."
            ),
            "The code tabulates S for many materials; the values may differ from this formula by about 1 %.",
            "The code rounds π to 3.14; here the full value is used.",
        ),
        sources=(GB_INERTIA,),
        related=(
            "mechanical/H-7001",
            "mechanical/H-7006",
        ),
        formula=_formula,
    )
)
