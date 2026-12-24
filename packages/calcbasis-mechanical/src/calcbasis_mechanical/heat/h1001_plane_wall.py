"""mechanical/H-1001 — heat flow through a wall of several plane layers."""

from __future__ import annotations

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
    temperature,
)

CALC_ID = "mechanical/H-1001"


def _formula(v, ctx):
    layers = v["layers"]
    films = [1.0 / v[n] if v[n] is not None else 0.0 for n in ("coefficient_1", "coefficient_2")]
    parts = [films[0]]
    for row in layers:
        parts += [row["thickness"] / 1000.0 / row["conductivity"], row["contact_resistance"]]
    parts.append(films[1])
    flux, behind = chain(v["temperature_1"], v["temperature_2"], parts)
    solid = parts[1:-1:2]
    total = sum(parts)
    largest = max(range(len(solid)), key=solid.__getitem__)
    out = {
        "heat_flux": flux,
        "heat_flow": flux * v["area"],
        "wall_resistance": sum(parts[1:-1]),
        "total_resistance": total,
        "transmittance": 1.0 / total,
        "surface_1": behind[0],
        "surface_2": behind[-2],
        "largest_layer": largest + 1,
        "largest_share": solid[largest] / total,
    }
    for i in range(1, len(layers)):
        out[f"interface_{i}"] = behind[2 * i - 1]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat flow through a plane wall of several layers",
        version="1.0.0",
        summary=(
            "Heat flux through up to eight plane layers in series with surface films and contact resistances, the "
            "overall coefficient, and the temperature at each surface and interface."
        ),
        keywords=(
            "composite plane wall",
            "multilayer wall heat flux",
            "interface temperature",
            "thermal resistance in series",
            "overall heat transfer coefficient wall",
            "多层平壁导热",
            "平壁热流",
            "界面温度",
            "串联热阻",
            "总传热系数",
        ),
        inputs=(
            temperature(
                "temperature_1",
                "Temperature on side 1: of the fluid when its coefficient is given, else of the surface.",
                "t_1",
            ),
            temperature(
                "temperature_2",
                "Temperature on side 2: of the fluid when its coefficient is given, else of the surface.",
                "t_2",
            ),
            layer_table("Layers from side 1 to side 2.", CONTACT),
            coefficient("coefficient_1", "Surface coefficient on side 1, with radiation.", "h_1", required=False),
            coefficient("coefficient_2", "Surface coefficient on side 2, with radiation.", "h_2", required=False),
            positive(
                "area",
                "Area of the wall.",
                "m**2",
                "A",
                required=False,
                default=1.0,
                default_reason="result per square metre",
            ),
        ),
        outputs=(
            Output("heat_flux", "Heat flux from side 1 to side 2.", "W/m**2", "q_A"),
            Output("heat_flow", "Heat flow through the area.", "W", "Q"),
            Output("wall_resistance", "Resistance of the layers and contacts, per area.", "m**2*K/W", "R_w"),
            Output("total_resistance", "Resistance with the surface films, per area.", "m**2*K/W", "R_t"),
            Output("transmittance", "Overall heat transfer coefficient.", "W/(m**2*K)", "U"),
            Output("surface_1", "Surface temperature on side 1.", "degC", "t_s1"),
            Output("surface_2", "Surface temperature on side 2.", "degC", "t_s2"),
            *(
                Output(
                    f"interface_{i}", f"Temperature behind layer {i}, where another layer follows.", "degC", f"t_b{i}"
                )
                for i in range(1, MAX_LAYERS)
            ),
            Output("largest_layer", "Number of the layer with the greatest resistance.", "1", "i_m"),
            Output("largest_share", "Its share of the total resistance.", "1", "x_m"),
        ),
        formulas=(
            "R_w = Σ(d_i/k_i + r_i)",
            "R_t = 1/h_1 + R_w + 1/h_2",
            "q_A = (t_1 − t_2)/R_t, Q = q_A·A, U = 1/R_t",
            "t_s1 = t_1 − q_A/h_1, t_s2 = t_2 + q_A/h_2",
            "t_bi = t_s1 − q_A·(Σ_{j<i}(d_j/k_j + r_j) + d_i/k_i)",
        ),
        assumptions=("Steady heat flow at right angles to the layers, no heat source, constant conductivities.",),
        limitations=(
            "Studs, bolts and other bridges are not included; see mechanical/H-1005 and mechanical/H-1007.",
            "An interface temperature is that of the side facing side 1 when there is a contact resistance.",
        ),
        sources=(
            AHTT_RESISTANCE,
            FOURIER,
        ),
        related=(
            "mechanical/H-1002",
            "mechanical/H-1004",
            "mechanical/H-1005",
            "mechanical/H-7001",
        ),
        formula=_formula,
    )
)
