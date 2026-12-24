"""mechanical/C-8001 — Dynamic stiffness coefficient of the ground below a machine foundation (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive
from ._machine import SCOPE

CALC_ID = "mechanical/C-8001"
_CAPACITY = (80.0, 100.0, 150.0, 200.0, 250.0, 300.0)
_TABLE = {
    "clay": (18000.0, 25000.0, 35000.0, 45000.0, 55000.0, 66000.0),
    "silt": (16000.0, 22000.0, 31000.0, 40000.0, 49000.0, 59000.0),
    "sand": (None, 18000.0, 28000.0, 36000.0, 44000.0, 52000.0),
}


def _from_table(soil, capacity, ctx):
    values = _TABLE[soil]
    first = 0 if values[0] is not None else 1
    if capacity < _CAPACITY[first] * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the table for {soil} starts at {_CAPACITY[first]:.0f} kPa.",
            hint="Measure the stiffness on site, or improve the ground.",
        )
    if capacity > _CAPACITY[-1] * (1.0 + 1e-9):
        ctx.warn("above_table", "The table ends at 300 kPa. The value for 300 kPa is used.")
    capacity = min(max(capacity, _CAPACITY[first]), _CAPACITY[-1])
    for i in range(first, len(values) - 1):
        low, high = _CAPACITY[i], _CAPACITY[i + 1]
        if capacity <= high:
            break
    return values[i] + (values[i + 1] - values[i]) * (capacity - low) / (high - low)


def _formula(v, ctx):
    area = v["base_area"]
    layers, single = v["layers"], (v["soil"], v["bearing_capacity"])
    if (layers is None) == (single == (None, None)):
        raise CalcError(
            "missing_input" if layers is None else "invalid_value",
            f"{CALC_ID}: give soil and bearing_capacity for one soil, or layers for several.",
            hint="Not both.",
        )
    reach = 2.0 * math.sqrt(area)
    if layers is None:
        if None in single:
            raise CalcError("missing_input", f"{CALC_ID}: one soil needs soil and bearing_capacity.", hint="Give both.")
        value = _from_table(*single, ctx)
    else:
        top, total = 0.0, 0.0
        for row in layers:
            if row["bottom"] <= top or row["coefficient"] <= 0.0:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: each layer needs a deeper bottom than the one above and a coefficient above zero.",
                    hint="Start with the layer right below the base. Depths count from the base.",
                )
            bottom = min(row["bottom"], reach)
            total += (1.0 / (1.0 + 2.0 * top / reach) - 1.0 / (1.0 + 2.0 * bottom / reach)) / row["coefficient"]
            top = bottom
            if top >= reach:
                break
        if top < reach * (1.0 - 1e-6):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the layers end at {top:.4g} m, but the soil counts down to {reach:.4g} m.",
                hint="Add the layers below.",
            )
        value = 2.0 / 3.0 / total
    factor = (20.0 / area) ** (1.0 / 3.0) if area < 20.0 else 1.0
    return {
        "coefficient": value * factor,
        "large_base_coefficient": value,
        "area_factor": factor,
        "influence_depth": reach,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Dynamic stiffness coefficient of the ground below a machine foundation (GB 50040)",
        version="1.0.0",
        summary="Coefficient of vertical stiffness C_z of natural ground below a machine foundation, from the kind of soil and its bearing capacity or from several layers, to GB 50040-2020, 3.4.2 to 3.4.4.",
        keywords=(
            "machine foundation",
            "dynamic stiffness",
            "subgrade coefficient",
            "coefficient of uniform compression",
            "layered soil",
            "动力机器基础",
            "抗压刚度系数",
            "地基刚度系数",
            "地基动力特性参数",
            "影响深度",
            "天然地基",
            "GB 50040",
            "Cz",
        ),
        inputs=(
            positive("base_area", "Area of the base.", "m**2", "A"),
            Param(
                "soil",
                "Kind of soil, when the ground is one soil down to the influence depth.",
                kind="choice",
                choices=("clay", "silt", "sand"),
                required=False,
            ),
            positive(
                "bearing_capacity",
                "Characteristic bearing capacity of this soil, without corrections for depth and width.",
                "kPa",
                "f_ak",
                False,
            ),
            Param(
                "layers",
                "Layers from the base down, for ground with several soils.",
                kind="table",
                min_rows=1,
                max_rows=50,
                required=False,
                fields=(
                    Param(
                        "bottom",
                        "Depth of the bottom of the layer below the base.",
                        unit="m",
                        symbol="h_i",
                        hard_min=0.0,
                    ),
                    Param(
                        "coefficient",
                        "Coefficient of the soil of this layer for a large base, from this calculation or from Table 3.4.2.",
                        unit="kN/m**3",
                        symbol="C_zi",
                        hard_min=0.0,
                    ),
                ),
            ),
        ),
        outputs=(
            Output("coefficient", "Coefficient of vertical stiffness for this base.", "kN/m**3", "C_z"),
            Output("large_base_coefficient", "Coefficient for a base of 20 m² or more.", "kN/m**3", "C_z0"),
            Output("area_factor", "Factor for a small base.", "1", "β_r"),
            Output("influence_depth", "Depth to which the soil counts.", "m", "h_d"),
        ),
        formulas=(
            "one soil: C_z0 from Table 3.4.2 by soil and f_ak",
            "layers: C_z0 = (2/3)/Σ(1/C_zi·(1/(1 + 2·h_j/h_d) − 1/(1 + 2·h_i/h_d))), j = i − 1",
            "h_d = 2·√A",
            "β_r = (20/A)^(1/3) for A < 20 m², else 1",
            "C_z = β_r·C_z0",
        ),
        assumptions=(
            "Between the columns of the table the value is interpolated. The standard does not say how to read values in between.",
            "A square base has h_d = 2·b, which is the same as 2·√A.",
        ),
        limitations=(
            SCOPE,
            "The standard prefers values measured on site to GB/T 50269.",
            "Liquefiable and soft soil should not carry a machine foundation without treatment (3.1.5).",
            "For the other directions, embedment and floors see C-8002, for piles C-8004.",
        ),
        sources=(
            gb50040(
                "3.4.2, 3.4.3, 3.4.4", "Table of the coefficient, factor for small bases, influence depth and layers."
            ),
        ),
        related=(
            "mechanical/C-8002",
            "mechanical/C-8003",
            "mechanical/C-8004",
            "mechanical/C-8101",
        ),
        formula=_formula,
    )
)
