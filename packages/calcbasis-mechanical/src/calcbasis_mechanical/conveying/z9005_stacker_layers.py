"""mechanical/Z-9005 — travel speed and layers of a stacker."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LAYERS

CALC_ID = "mechanical/Z-9005"


def _formula(v, ctx):
    line = v["pile_section"] * v["bulk_density"]  # kg/m
    layer = 1000.0 * v["mass_flow"] / 60.0 / v["travel_speed"]
    count = line / layer
    out = {
        "layer_mass": layer,
        "layer_section": layer / v["bulk_density"],
        "layers": count,
        "pile_mass": line * v["pile_length"] / 1000.0,
        "fill_time": line * v["pile_length"] / 1000.0 / v["mass_flow"],
        "pass_time": v["pile_length"] / v["travel_speed"],
    }
    if v["wanted_layers"] is not None:
        out["needed_speed"] = v["travel_speed"] * v["wanted_layers"] / count
    if count < 1.0:
        ctx.warn("not_one_pass", "The pile is full before the stacker has passed once: no layers form.")
    elif v["input_deviation"] is not None:
        out["output_deviation"] = v["input_deviation"] / math.sqrt(count)
    if v["wanted_layers"] is not None and count < v["wanted_layers"] * (1.0 - 1e-9):
        ctx.warn("too_few_layers", "The pile gets fewer layers than wanted: let the stacker travel faster.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Travel speed and layers of a stacker",
        version="1.0.0",
        summary="Mass of one layer and number of layers that a travelling stacker puts into a long pile, the travel speed for a wanted number of layers, and how much independent layers even out the quality.",
        keywords=(
            "stacker travel speed",
            "chevron layers",
            "blending bed",
            "homogenisation",
            "layer count",
            "堆料机",
            "走行速度",
            "布料层数",
            "均化",
            "预均化堆场",
            "人字形堆料",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Flow of material to the stacker.",
                unit="t/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "travel_speed",
                "Travel speed of the stacker.",
                unit="m/min",
                symbol="v_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pile_section",
                "Cross section of the finished pile.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bulk_density",
                "Bulk density in the pile.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pile_length",
                "Length over which the stacker travels.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_layers",
                "Number of layers wanted.",
                symbol="N_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "input_deviation",
                "Standard deviation of the quality in the incoming material between one layer and the next, in any unit.",
                symbol="σ_in",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("layer_mass", "Mass per length of one layer.", "kg/m", "m_1"),
            Output("layer_section", "Mean cross section of one layer.", "m**2", "A_1"),
            Output("layers", "Number of layers in the pile.", "1", "N"),
            Output("pile_mass", "Mass of the pile over this length.", "t", "m_p"),
            Output("fill_time", "Time to build the pile.", "h", "t_p"),
            Output("pass_time", "Time of one pass.", "min", "t_1"),
            Output("needed_speed", "Travel speed for the wanted layers.", "m/min", "v_w"),
            Output(
                "output_deviation",
                "Standard deviation in the slices of the pile, if the layers are independent.",
                "1",
                "σ_out",
            ),
        ),
        formulas=(
            "m_1 = Q/(0.06·v_s), N = A·ρ/m_1",
            "v_w = N_w·Q/(0.06·A·ρ)",
            "σ_out = σ_in/√N",
        ),
        assumptions=(
            "The stacker travels at the same speed in both directions, and the material keeps its flow.",
            "The conical ends of the pile are left out.",
        ),
        limitations=(
            "Real layers are not independent: slow swings in quality even out less than this. The value is the best that can be reached.",
            "The reclaimer must cut across all layers at once. The turning points at the ends get double layers.",
        ),
        sources=(LAYERS,),
        related=(
            "mechanical/Z-9002",
            "mechanical/Z-9007",
            "mechanical/Z-1102",
        ),
        formula=_formula,
    )
)
