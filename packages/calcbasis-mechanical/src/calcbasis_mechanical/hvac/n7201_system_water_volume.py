"""mechanical/N-7201 — water a closed system holds."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..piping.p122_water_properties import KELL_1975
from ..piping.p122_water_properties import density as water_density
from ._common import missing, own

CALC_ID = "mechanical/N-7201"


def _formula(v, ctx):
    rows = v["pipes"] or ()
    pipes = sum(math.pi * r["inner_diameter"] ** 2 * r["length"] / 4000.0 for r in rows)
    counted = pipes + v["plant_volume"] + v["terminal_volume"] + v["tank_volume"] + v["other_volume"]
    if counted <= 0.0:
        raise missing(CALC_ID, "no water was given anywhere.", "Give the pipes or one of the volumes.")
    volume = v["allowance"] * counted
    density = water_density(v["water_temperature"])
    out = {
        "pipe_volume": pipes,
        "counted": counted,
        "volume": volume,
        "mass": volume * density / 1000.0,
        "pipe_share": pipes / counted,
        "length": sum(r["length"] for r in rows),
    }
    if v["load"] is not None:
        out["volume_per_load"] = volume / v["load"]
        if v["index"] is not None:
            out["index_volume"] = v["index"] * v["load"]
            out["shortfall"] = v["index"] * v["load"] - volume
            if out["shortfall"] > 0.0:
                ctx.warn(
                    "too_little",
                    "The system holds less water than the figure per kW asks for. A buffer tank may be needed.",
                )
    elif v["index"] is not None:
        raise missing(CALC_ID, "the figure per kW needs a load.", "Give load as well.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Water volume of a closed heating or cooling system",
        version="1.0.1",
        summary=(
            "Water that a closed system holds: the pipes from their bore and their length, the plant, the "
            "terminals and the tanks, with the volume per kW and a comparison against a figure per kW."
        ),
        keywords=(
            "system water volume",
            "water content of pipes",
            "closed system volume",
            "litres per kW",
            "loop volume chiller",
            "expansion vessel sizing input",
            "系统水容量",
            "管道容水量",
            "闭式系统",
            "单位容水量",
            "升每千瓦",
            "定压补水",
        ),
        inputs=(
            Param(
                "pipes",
                "The pipes of the system, gathered by bore.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
                fields=(
                    Param(
                        "inner_diameter",
                        "Inner bore of the pipe.",
                        unit="mm",
                        symbol="d_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "length",
                        "Length of pipe of this bore, flow and return counted separately.",
                        unit="m",
                        symbol="L",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "plant_volume",
                "Water in the boilers or the chillers.",
                unit="L",
                symbol="V_p",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "terminal_volume",
                "Water in the radiators, the coils and the fan coil units.",
                unit="L",
                symbol="V_t",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "tank_volume",
                "Water in a buffer tank, a hydraulic separator or a header.",
                unit="L",
                symbol="V_b",
                hard_min=0.0,
                default=0.0,
                default_reason="there is no tank",
            ),
            Param(
                "other_volume",
                "Water anywhere else: heat exchangers, strainers, valves and what is not counted elsewhere.",
                unit="L",
                symbol="V_o",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "allowance",
                "Factor on the volume that was counted, for the bends, the valves and the pipe that is not on the drawing yet.",
                symbol="k",
                hard_min=1.0,
                hard_max=1.5,
                default=1.0,
                default_reason="the volume is counted as it stands",
            ),
            Param(
                "load",
                "Heat or cold the system carries, for the volume per kW.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "index",
                "Figure per kW to compare against, for a check before the pipes are drawn: about 2 to 4 L/kW for a radiator system, 1 to 2 L/kW for fan coils, and chiller makers often ask for 6 to 10 L/kW so that the machine does not cycle.",
                unit="L/kW",
                symbol="v_i",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "water_temperature",
                "Mean temperature of the water, for its density and its mass.",
                unit="degC",
                symbol="t",
                hard_min=0.0,
                hard_max=120.0,
                default=50.0,
                default_reason="the mean of a usual heating circuit",
            ),
        ),
        outputs=(
            Output("pipe_volume", "Water in the pipes.", "L", "V_pipe"),
            Output("counted", "Water counted in all, before the allowance.", "L", "V_c"),
            Output("volume", "Water the system holds.", "L", "V"),
            Output("mass", "Mass of that water.", "kg", "m"),
            Output("volume_per_load", "Water per kW.", "L/kW", "v"),
            Output("index_volume", "Water that the figure per kW asks for.", "L", "V_x"),
            Output(
                "shortfall",
                (
                    "How much water the figure per kW asks for over what the system holds. Negative when the system holds "
                    "enough."
                ),
                "L",
                "ΔV",
            ),
            Output("pipe_share", "Share of the water that stands in the pipes.", "1", "r"),
            Output("length", "Length of pipe in all.", "m", "L_t"),
        ),
        formulas=(
            "V_pipe = Σ π·d_i²/4·L, in litres with d_i in mm and L in m: π·d_i²·L/4000",
            "V_c = V_pipe + V_p + V_t + V_b + V_o",
            "V = k·V_c",
            "v = V/Q, V_x = v_i·Q",
            "m = V·ρ(t)/1000",
        ),
        assumptions=(
            "The pipes run full of water and their bore is the one that was given.",
            "The system is closed, so nothing is lost and the whole volume takes part in the expansion.",
            "The density of the water comes from its mean temperature, as in mechanical/P-122.",
        ),
        limitations=(
            (
                "The volume is only as good as the list of pipes. Before the pipes are drawn, the figure per kW is "
                "the better guide, and it is the one that should then be used."
            ),
            (
                "The figures per kW in the description are a usual range, not a rule. The maker of the chiller or of "
                "the boiler sets the volume their machine needs."
            ),
            (
                "This is the volume a system holds. The expansion vessel that goes with it is sized from this volume "
                "and the swing of the temperature; work that out with mechanical/S-1101."
            ),
            (
                "The water inside valves, strainers and short connections is small one by one but adds up. The "
                "allowance factor is there for it."
            ),
        ),
        sources=(
            own(
                "Volume of the water in a closed system",
                "The pipes are cylinders and the rest is added as it is given. The comparison against a figure per kW is the definition of that figure. No empirical constant is used but the density of water.",
            ),
            KELL_1975,
        ),
        related=(
            "mechanical/S-1101",
            "mechanical/N-7202",
            "mechanical/N-7108",
            "mechanical/N-7109",
            "mechanical/N-8301",
        ),
        formula=_formula,
    )
)
