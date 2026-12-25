"""mechanical/H-8002 — round furnace lining and kiln shell."""

from __future__ import annotations

import math
from itertools import pairwise

from calcbasis import Calculation, Output, register

from ._common import positive
from ._furnace import AHTT_WALL, HOT, LAYERS, MAX_LAYERS, OUTSIDE, WALL, Outside, solve_wall, warn_limits

CALC_ID = "mechanical/H-8002"


def _formula(v, ctx):
    rows, hot, inner = v["layers"], v["hot_face"], v["inner_diameter"] / 1000.0
    diameters = [inner]
    for row in rows:
        diameters.append(diameters[-1] + 2.0 * row["thickness"] / 1000.0)
    outer = diameters[-1]
    outside = Outside(CALC_ID, v, diameter=outer)
    # flux at the hot face times D/2·ln(D_i/D_(i−1)) takes the place of flux times thickness
    shares = [inner / 2.0 * math.log(b / a) for a, b in pairwise(diameters)]
    flux, behind = solve_wall(CALC_ID, rows, hot, shares, outside, wider=outer / inner)
    shell = behind[-1]
    warn_limits(ctx, rows, [hot, *behind[:-1]])
    line = math.pi * inner * flux / 1000.0
    out = {
        "loss_per_length": line,
        "heat_flow": line * v["length"],
        "shell_temperature": shell,
        "hot_flux": flux,
        "shell_flux": flux * inner / outer,
        "outer_diameter": outer * 1000.0,
        "outer_coefficient": flux * inner / outer / (shell - outside.ambient),
        "convection_used": outside.convection(shell),
    }
    return out | {f"interface_{i}": t for i, t in enumerate(behind[:-1], 1)}


register(
    Calculation(
        id=CALC_ID,
        name="Round furnace or rotary kiln: heat loss and shell temperature through the lining",
        version="1.0.0",
        summary=(
            "Heat loss per metre and in total, interface and shell temperatures of a round lining of up to six "
            "layers, for rotary kilns, shaft furnaces, ladles, stacks and lined pipes, with conductivities that "
            "change with the temperature."
        ),
        keywords=(
            "rotary kiln shell temperature",
            "kiln shell heat loss",
            "cylindrical refractory lining",
            "lined pipe heat loss",
            "ladle lining heat loss",
            "stack lining temperature",
            "回转窑筒体散热",
            "回转窑筒体温度",
            "圆筒炉衬",
            "钢包包壁温度",
            "衬里管道散热",
            "竖炉炉衬",
        ),
        inputs=(
            HOT,
            positive("inner_diameter", "Diameter inside the lining.", "mm", "D"),
            LAYERS,
            *OUTSIDE,
            positive("length", "Length of the cylinder.", "m", "L", default=1.0, default_reason="result per metre"),
        ),
        outputs=(
            Output("loss_per_length", "Heat loss per metre.", "kW/m", "q_L"),
            Output("heat_flow", "Heat loss over the length.", "kW", "Q"),
            Output("shell_temperature", "Temperature of the shell.", "degC", "t_s"),
            *(
                Output(
                    f"interface_{i}", f"Temperature behind layer {i}, where another layer follows.", "degC", f"t_{i}"
                )
                for i in range(1, MAX_LAYERS)
            ),
            Output("hot_flux", "Heat flux at the hot face.", "W/m**2", "q_h"),
            Output("shell_flux", "Heat flux at the shell.", "W/m**2", "q_s"),
            Output("outer_diameter", "Outer diameter.", "mm", "D_o"),
            Output("outer_coefficient", "Coefficient outside with radiation.", "W/(m**2*K)", "h"),
            Output("convection_used", "Coefficient of convection used.", "W/(m**2*K)", "h_u"),
        ),
        formulas=(
            "k(t) = k_i + b_i·t, K(t) = k_i·t + b_i·t²/2",
            "K(t_{i−1}) − K(t_i) = q_L/(2·π)·ln(D_i/D_{i−1}), t_0 = t_h",
            "D_i = D_{i−1} + 2·d_i, D_0 = D, D_o: after the last layer",
            "q_o(t_s) = h_c·(t_s − t_a) + ε·σ·(T_s⁴ − T_a⁴)",
            "q_L = π·D_o·q_o(t_s), q_s = q_o(t_s), q_h = q_L/(π·D), Q = q_L·L",
            "h_u = h_c, or natural convection on a horizontal cylinder",
        ),
        assumptions=(
            "Steady state; heat flows only outwards.",
            "The hot face has one temperature around and along the furnace.",
        ),
        limitations=(
            (
                "The brick of a rotary kiln swings around its mean temperature at each turn; mechanical/H-2103 gives "
                "the depth of that swing."
            ),
            (
                "A turning shell, wind and neighbouring kilns change the convection: give convection_coefficient. "
                "Without it a horizontal cylinder in still air is assumed."
            ),
            "Coating and worn brick change the thickness along the kiln: calculate it section by section.",
        ),
        sources=(
            WALL,
            AHTT_WALL,
        ),
        related=(
            "mechanical/H-1002",
            "mechanical/H-8001",
            "mechanical/D-4209",
            "mechanical/H-2103",
        ),
        formula=_formula,
    )
)
