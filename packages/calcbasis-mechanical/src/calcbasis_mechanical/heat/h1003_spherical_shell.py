"""mechanical/H-1003 — heat flow through a sphere of several layers."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import CONTACT, FOURIER, MAX_LAYERS, chain, coefficient, layer_table, positive, scope_error, temperature

CALC_ID = "mechanical/H-1003"


def _formula(v, ctx):
    def area(r):
        return 4.0 * math.pi * r**2

    r = v["inner_diameter"] / 2000.0
    inner_area = area(r)
    parts = [1.0 / (v["inner_coefficient"] * inner_area) if v["inner_coefficient"] is not None else 0.0]
    for row in v["layers"]:
        outer, k = r + row["thickness"] / 1000.0, row["conductivity"]
        parts += [(1.0 / r - 1.0 / outer) / (4.0 * math.pi * k), row["contact_resistance"] / area(outer)]
        r = outer
    outer_area = area(r)
    parts.append(1.0 / (v["outer_coefficient"] * outer_area) if v["outer_coefficient"] is not None else 0.0)
    total = sum(parts)
    if total <= 0.0:
        raise scope_error(CALC_ID, "the layers are too thin for their diameter.", "Use mechanical/H-1001.")
    flow, behind = chain(v["inner_temperature"], v["outer_temperature"], parts)
    out = {
        "heat_flow": flow,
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
        name="Heat flow through a spherical shell of several layers",
        version="1.0.0",
        summary=(
            "Heat flow through up to eight spherical shells in series, with films inside and outside: tanks for "
            "liquefied gas, spherical vessels, probes. Also the coefficients on both surfaces and all "
            "temperatures."
        ),
        keywords=(
            "composite sphere conduction",
            "spherical shell heat flow",
            "insulated spherical tank",
            "multilayer sphere",
            "多层球壳导热",
            "球壁热流",
            "球罐保温",
            "球形容器散热",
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
        ),
        outputs=(
            Output("heat_flow", "Heat flow outwards.", "W", "Q"),
            Output("total_resistance", "Resistance between the two temperatures.", "K/W", "R_t"),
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
            "R_i = (1/r_i − 1/r_{i+1})/(4·π·k_i), A(r) = 4·π·r²",
            "R_t = 1/(h_i·A(r_1)) + Σ(R_i + r_ci/A(r_{i+1})) + 1/(h_o·A(D_o/2))",
            "Q = (t_i − t_o)/R_t",
            "U_i = 1/(R_t·A(r_1)), U_o = 1/(R_t·A(D_o/2)), q_o = Q/A(D_o/2)",
            "t_si = t_i − Q/(h_i·A(r_1)), t_so = t_o + Q/(h_o·A(D_o/2))",
        ),
        assumptions=("Steady radial heat flow, no heat source, constant conductivities.",),
        limitations=("Supports, nozzles and gaps are not included.",),
        sources=(FOURIER,),
        related=(
            "mechanical/H-1001",
            "mechanical/H-1002",
            "mechanical/H-1004",
        ),
        formula=_formula,
    )
)
