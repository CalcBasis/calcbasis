"""mechanical/H-8001 — multilayer furnace wall."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import positive
from ._furnace import AHTT_WALL, HEIGHT, HOT, LAYERS, MAX_LAYERS, OUTSIDE, WALL, Outside, solve_wall, warn_limits

CALC_ID = "mechanical/H-8001"


def _formula(v, ctx):
    rows, hot = v["layers"], v["hot_face"]
    outside = Outside(CALC_ID, v, height=v["height"])
    flux, behind = solve_wall(CALC_ID, rows, hot, [r["thickness"] / 1000.0 for r in rows], outside)
    shell = behind[-1]
    warn_limits(ctx, rows, [hot, *behind[:-1]])
    convection = outside.convection(shell)
    out = {
        "heat_flux": flux,
        "heat_flow": flux * v["area"] / 1000.0,
        "shell_temperature": shell,
        "outer_coefficient": flux / (shell - outside.ambient),
        "convection_used": convection,
        "radiant_share": 1.0 - convection * (shell - outside.ambient) / flux,
        "wall_resistance": (hot - shell) / flux,
    }
    return out | {f"interface_{i}": t for i, t in enumerate(behind[:-1], 1)}


register(
    Calculation(
        id=CALC_ID,
        name="Furnace wall of several layers: heat loss, interface and shell temperatures",
        version="1.0.0",
        summary=(
            "Heat flux through a furnace, oven or boiler wall of up to six layers whose conductivities change "
            "with the temperature, the temperature at each interface and at the shell, found from convection and "
            "radiation outside, with a check of the service limit of each layer."
        ),
        keywords=(
            "furnace wall heat loss",
            "refractory lining interface temperature",
            "furnace shell temperature",
            "multilayer refractory wall",
            "kiln wall heat loss",
            "oven wall heat loss",
            "炉墙散热",
            "炉壁温度计算",
            "多层炉衬",
            "炉墙界面温度",
            "炉壳外壁温度",
            "窑墙散热",
        ),
        inputs=(
            HOT,
            LAYERS,
            *OUTSIDE,
            HEIGHT,
            positive("area", "Area of the wall.", "m**2", "A", default=1.0, default_reason="result per square metre"),
        ),
        outputs=(
            Output("heat_flux", "Heat flux through the wall.", "W/m**2", "q"),
            Output("heat_flow", "Heat flow through the area.", "kW", "Q"),
            Output("shell_temperature", "Temperature of the outer surface.", "degC", "t_s"),
            *(
                Output(
                    f"interface_{i}", f"Temperature behind layer {i}, where another layer follows.", "degC", f"t_{i}"
                )
                for i in range(1, MAX_LAYERS)
            ),
            Output("outer_coefficient", "Coefficient outside with radiation.", "W/(m**2*K)", "h"),
            Output("convection_used", "Coefficient of convection used.", "W/(m**2*K)", "h_u"),
            Output("radiant_share", "Share of the loss that is radiated.", "1", "x_r"),
            Output("wall_resistance", "Resistance of the lining.", "m**2*K/W", "R"),
        ),
        formulas=(
            "k(t) = k_i + b_i·t, K(t) = k_i·t + b_i·t²/2",
            "K(t_{i−1}) − K(t_i) = q·d_i, t_0 = t_h",
            "q_o(t_s) = h_c·(t_s − t_a) + ε·σ·(T_s⁴ − T_a⁴)",
            "q = q_o(t_s), t_s: behind the last layer",
            "h_u = h_c, or natural convection on a vertical wall of height H",
            "Q = q·A, h = q/(t_s − t_a), R = (t_h − t_s)/q, x_r = ε·σ·(T_s⁴ − T_a⁴)/q",
        ),
        assumptions=(
            "Steady state; heat flows straight through the wall.",
            "The layers touch without a gap; the surroundings have the temperature of the air.",
        ),
        limitations=(
            (
                "Joints, cracks, anchors and openings add to the loss; for anchors see mechanical/H-8004, for "
                "openings H-8101."
            ),
            (
                "Without convection_coefficient still air and a vertical wall are assumed; a roof gives off more, a "
                "floor less. Wind has to be given as a coefficient."
            ),
            "Conductivities of fresh, dry material grow with use, slag and hydrogen in the furnace gas.",
        ),
        sources=(
            WALL,
            AHTT_WALL,
        ),
        related=(
            "mechanical/H-1001",
            "mechanical/H-8002",
            "mechanical/H-8003",
            "mechanical/H-8007",
            "mechanical/H-4008",
        ),
        formula=_formula,
    )
)
