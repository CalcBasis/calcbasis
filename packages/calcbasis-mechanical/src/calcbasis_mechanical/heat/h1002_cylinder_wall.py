"""mechanical/H-1002 — heat flow through a cylinder of several layers."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import (
    AHTT_RESISTANCE,
    CONTACT,
    FOURIER,
    MAX_LAYERS,
    chain,
    coefficient,
    layer_table,
    positive,
    scope_error,
    temperature,
)

CALC_ID = "mechanical/H-1002"


def _formula(v, ctx):
    length = v["length"]

    def area(r):
        return 2.0 * math.pi * r * length

    r = v["inner_diameter"] / 2000.0
    inner_area = area(r)
    parts = [1.0 / (v["inner_coefficient"] * inner_area) if v["inner_coefficient"] is not None else 0.0]
    for row in v["layers"]:
        outer, k = r + row["thickness"] / 1000.0, row["conductivity"]
        parts += [math.log(outer / r) / (2.0 * math.pi * k * length), row["contact_resistance"] / area(outer)]
        r = outer
    outer_area = area(r)
    parts.append(1.0 / (v["outer_coefficient"] * outer_area) if v["outer_coefficient"] is not None else 0.0)
    total = sum(parts)
    if total <= 0.0:
        raise scope_error(CALC_ID, "the layers are too thin for their diameter.", "Use mechanical/H-1001.")
    flow, behind = chain(v["inner_temperature"], v["outer_temperature"], parts)
    out = {
        "heat_flow": flow,
        "heat_per_length": flow / length,
        "total_resistance": total,
        "inner_transmittance": 1.0 / (total * inner_area),
        "outer_transmittance": 1.0 / (total * outer_area),
        "outer_diameter": 2000.0 * r,
        "inner_surface": behind[0],
        "outer_surface": behind[-2],
        "outer_flux": flow / outer_area,
    }
    for i in range(1, len(v["layers"])):
        out[f"interface_{i}"] = behind[2 * i - 1]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat flow through a cylinder of several layers",
        version="1.0.0",
        summary=(
            "Heat flow through up to eight layers around a cylinder, with films inside and outside: drums, "
            "linings, tubes, round vessels. Also the coefficients on both surfaces and all interface "
            "temperatures."
        ),
        keywords=(
            "composite cylinder conduction",
            "multilayer cylinder wall",
            "radial heat conduction",
            "lined drum heat loss",
            "interface temperature cylinder",
            "多层圆筒壁导热",
            "圆筒壁热流",
            "径向导热",
            "衬里圆筒",
            "圆筒界面温度",
        ),
        inputs=(
            temperature(
                "inner_temperature",
                "Temperature inside: of the fluid when its coefficient is given, else of the surface.",
                "t_i",
            ),
            temperature(
                "outer_temperature",
                "Temperature outside: of the fluid when its coefficient is given, else of the surface.",
                "t_o",
            ),
            positive("inner_diameter", "Inner diameter of the first layer.", "mm", "D_i"),
            layer_table("Layers from the inside to the outside.", CONTACT),
            coefficient("inner_coefficient", "Surface coefficient inside.", "h_i", required=False),
            coefficient("outer_coefficient", "Surface coefficient outside, with radiation.", "h_o", required=False),
            positive(
                "length",
                "Length of the cylinder.",
                "m",
                "L",
                required=False,
                default=1.0,
                default_reason="result per metre",
            ),
        ),
        outputs=(
            Output("heat_flow", "Heat flow outwards.", "W", "Q"),
            Output("heat_per_length", "Heat flow outwards per metre of length.", "W/m", "q_l"),
            Output("total_resistance", "Resistance between the two temperatures, for the whole length.", "K/W", "R_t"),
            Output("inner_transmittance", "Overall coefficient based on the inner surface.", "W/(m**2*K)", "U_i"),
            Output("outer_transmittance", "Overall coefficient based on the outer surface.", "W/(m**2*K)", "U_o"),
            Output("outer_diameter", "Outer diameter over all layers.", "mm", "D_o"),
            Output("inner_surface", "Temperature of the inner surface.", "degC", "t_si"),
            Output("outer_surface", "Temperature of the outer surface.", "degC", "t_so"),
            Output("outer_flux", "Heat flux at the outer surface.", "W/m**2", "q_o"),
            *(
                Output(
                    f"interface_{i}", f"Temperature behind layer {i}, where another layer follows.", "degC", f"t_b{i}"
                )
                for i in range(1, MAX_LAYERS)
            ),
        ),
        formulas=(
            "r_{i+1} = r_i + d_i, r_1 = D_i/2",
            "R_i = ln(r_{i+1}/r_i)/(2·π·k_i·L), A(r) = 2·π·r·L",
            "R_t = 1/(h_i·A(r_1)) + Σ(R_i + r_ci/A(r_{i+1})) + 1/(h_o·A(D_o/2))",
            "Q = (t_i − t_o)/R_t, q_l = Q/L",
            "U_i = 1/(R_t·A(r_1)), U_o = 1/(R_t·A(D_o/2)), q_o = Q/A(D_o/2)",
            "t_si = t_i − Q/(h_i·A(r_1)), t_so = t_o + Q/(h_o·A(D_o/2))",
        ),
        assumptions=("Steady radial heat flow, no heat source, constant conductivities.",),
        limitations=(
            "The ends of the cylinder are not included.",
            "A pipe with insulation and its surface coefficient from wind and radiation is in mechanical/P-802.",
        ),
        sources=(
            AHTT_RESISTANCE,
            FOURIER,
        ),
        related=(
            "mechanical/H-1001",
            "mechanical/H-1003",
            "mechanical/H-1004",
            "mechanical/P-802",
        ),
        formula=_formula,
    )
)
