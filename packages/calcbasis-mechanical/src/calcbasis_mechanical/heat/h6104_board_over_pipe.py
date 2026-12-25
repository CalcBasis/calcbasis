"""mechanical/H-6104 — insulation board above a shallow water pipe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error
from ._ground import AHTT_ICE, DAY, INDEX, LATENT_WATER, UFC_COLD

CALC_ID = "mechanical/H-6104"


BOARD = own(
    "Frost through a board into wet soil",
    "Derived from the balance of latent heat and conduction through the frozen layers in series (Stefan).",
)


def _formula(v, ctx):
    k, below = v["soil_conductivity"], v["board_depth"]
    room = v["pipe_depth"] - v["clearance"] - below
    if room <= 0.0:
        raise scope_error(
            CALC_ID, "the board lies at the pipe or within the clearance.", "Raise the board or lower the pipe."
        )
    supply = v["surface_index"] * DAY / (v["dry_density"] * v["water_content"] * LATENT_WATER * 1000.0)  # m²·K·s/J
    bare = math.sqrt(2.0 * k * supply)
    out = {"bare_depth": bare}
    if bare <= v["pipe_depth"] - v["clearance"]:
        ctx.warn("no_board", "The frost does not reach the pipe: no board is needed.")
        resistance = 0.0
    else:
        resistance = (supply - (below**2 + room**2) / (2.0 * k)) / room - below / k
        out["overhang"] = bare
        out["board_width"] = v["pipe_diameter"] / 1000.0 + 2.0 * bare
    out["needed_resistance"] = resistance
    out["needed_thickness"] = resistance * v["board_conductivity"] * 1000.0
    if v["board_thickness"] is not None:
        rest = supply - below**2 / (2.0 * k)
        if rest <= 0.0:
            reached = bare
        else:
            above = below / k + v["board_thickness"] / 1000.0 / v["board_conductivity"]
            reached = below + 2.0 * rest / (above + math.sqrt(above**2 + 2.0 * rest / k))
        out["frost_depth"] = reached
        out["margin"] = v["pipe_depth"] - reached
        if reached > v["pipe_depth"] - v["clearance"] + 1e-9:
            ctx.warn("too_thin", "The frost comes closer to the pipe than the clearance: take a thicker board.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Insulation board above a buried water pipe: thickness and width against frost",
        version="1.0.0",
        summary=(
            "Thickness and width of a board of insulation laid above a water pipe that cannot be buried below the "
            "frost, from the freezing index of the winter and the water in the soil."
        ),
        keywords=(
            "insulation board over buried water pipe",
            "shallow buried water main frost protection",
            "frost shield insulation width",
            "rigid foam above pipe",
            "reduce burial depth insulation",
            "frost depth under insulation board",
            "埋地水管上方铺保温板",
            "浅埋水管防冻",
            "保温板宽度",
            "给水管浅埋防冻",
            "挤塑板防冻",
            "减小埋深保温",
        ),
        inputs=(
            INDEX,
            positive("pipe_depth", "Depth of the top of the pipe.", "m", "z_p"),
            positive("pipe_diameter", "Outer diameter of the pipe, or width of a bundle of pipes.", "mm", "d"),
            positive("board_depth", "Depth of the board.", "m", "z_b"),
            positive(
                "board_conductivity",
                "Thermal conductivity of the board, wet as it will be after years.",
                "W/(m*K)",
                "k_b",
            ),
            positive("soil_conductivity", "Thermal conductivity of the frozen soil.", "W/(m*K)", "k"),
            positive("dry_density", "Dry density of the soil.", "kg/m**3", "ρ_d"),
            Param(
                "water_content",
                "Water that freezes, over the dry mass of the soil.",
                unit="1",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "clearance",
                "Distance to be kept between the frost and the pipe.",
                unit="m",
                symbol="c",
                hard_min=0.0,
                default=0.1,
                default_reason="covers the heat that leaves past the edge of the board",
            ),
            positive("board_thickness", "Thickness of a board to be checked.", "mm", "s", required=False),
        ),
        outputs=(
            Output("bare_depth", "Depth of frost without the board.", "m", "X_0"),
            Output("needed_thickness", "Thickness of the board.", "mm", "s_n"),
            Output("board_width", "Width of the board, centred above the pipe.", "m", "B"),
            Output("overhang", "How far the board goes past the side of the pipe.", "m", "u"),
            Output("needed_resistance", "Thermal resistance of the board.", "m**2*K/W", "R_n"),
            Output("frost_depth", "Depth of frost below the middle of the board to be checked.", "m", "X"),
            Output(
                "margin",
                "Distance from this frost to the top of the pipe; negative if the pipe is reached.",
                "m",
                "c_m",
            ),
        ),
        formulas=(
            "L = ρ_d·w·333.3 kJ/kg, X_0 = (2·k·I_s/L)^(1/2)",
            "x = z_p − c − z_b",
            "R_n = (I_s/L − z_b²/(2·k) − x²/(2·k))/x − z_b/k, s_n = R_n·k_b",
            "u = X_0, B = d + 2·u",
            "with a board s: I_s/L = z_b²/(2·k) + x_s·(z_b/k + s/k_b) + x_s²/(2·k), X = z_b + x_s",
            "c_m = z_p − X",
        ),
        assumptions=(
            (
                "Only the latent heat of the water counts; the heat stored in the soil is left out, which gives more "
                "frost than there is."
            ),
            "The board is thin and holds no water; the frost comes down straight in the middle.",
            "The board goes past the pipe by the whole depth of the frost beside it.",
        ),
        limitations=(
            (
                "Heat also leaves sideways to the frozen soil beside the board. In six numerical models of the "
                "section the frost reached up to 2 cm deeper than under an endless board; the clearance has to cover "
                "this."
            ),
            (
                "The index is that of the ground surface. A road cleared of snow has almost that of the air, times a "
                "factor from local records."
            ),
            (
                "Water that stands still in the pipe needs a check of its own; service lines, valves and hydrants "
                "need their own cover."
            ),
            (
                "Boards take up water in the ground: use the conductivity after years of use. Check the load of "
                "traffic on the board."
            ),
            "Local rules on the depth of water pipes come first.",
        ),
        sources=(
            BOARD,
            UFC_COLD,
            AHTT_ICE,
        ),
        related=(
            "mechanical/H-2205",
            "mechanical/H-2204",
            "mechanical/H-2206",
            "mechanical/H-6105",
            "mechanical/P-809",
        ),
        formula=_formula,
    )
)
