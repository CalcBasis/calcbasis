"""mechanical/H-9104 — heat sink needed for a junction temperature."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-9104"


CHAIN = own(
    "Thermal resistances in series",
    "Derived from the balance of heat along the way from the junction to the air.",
)


def _formula(v, ctx):
    power, inner, limit, outside = (
        v["power"],
        v["junction_case"] + v["case_sink"],
        v["junction_limit"],
        v["ambient_temperature"],
    )
    if limit <= outside:
        raise scope_error(CALC_ID, "the junction limit is not above the air.", "Check the temperatures.")
    heat, sink = v["count"] * power + v["other_heat"], limit - power * inner
    out = {"total_heat": heat, "sink_temperature": sink}
    if sink > outside:
        out["sink_needed"] = (sink - outside) / heat
    else:
        ctx.warn(
            "no_sink_will_do", "The way from junction to heat sink alone uses up the margin: take more or larger parts."
        )
    given = v["sink_resistance"]
    if given is not None:
        plate = outside + heat * given
        case = plate + power * v["case_sink"]
        junction = case + power * v["junction_case"]
        out |= {"sink": plate, "case": case, "junction": junction, "margin": limit - junction}
        spare = limit - outside - v["other_heat"] * given
        if spare > 0.0:
            out["power_limit"] = spare / (inner + v["count"] * given)
        if junction > limit:
            ctx.warn("too_hot", "The junction is above its limit with this heat sink.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat sink needed for a semiconductor, or its junction temperature",
        version="1.0.0",
        summary=(
            "Thermal resistance a heat sink may have so that the junctions of one or several equal semiconductors "
            "stay below their limit, or the junction temperature and the permitted power with a given heat sink."
        ),
        keywords=(
            "junction temperature calculation",
            "heat sink selection",
            "required heat sink thermal resistance",
            "junction to case resistance",
            "power transistor heat sink",
            "IGBT junction temperature",
            "结温计算",
            "散热器选型",
            "所需散热器热阻",
            "结壳热阻",
            "功率管散热",
            "IGBT 结温",
        ),
        inputs=(
            positive("power", "Power loss of one part.", "W", "P"),
            Param(
                "count",
                "Number of equal parts on the same heat sink.",
                unit="1",
                symbol="n",
                hard_min=1,
                whole=True,
                default=1,
                default_reason="one part",
            ),
            temperature("junction_limit", "Highest junction temperature allowed, with your margin taken off.", "t_j"),
            temperature("ambient_temperature", "Temperature of the air or coolant at the heat sink.", "t_a"),
            Param(
                "junction_case",
                "Resistance from junction to case, from the data sheet.",
                unit="K/W",
                symbol="R_c",
                hard_min=0.0,
            ),
            Param(
                "case_sink",
                "Resistance of grease, pad and contact from case to heat sink, see mechanical/H-1402.",
                unit="K/W",
                symbol="R_i",
                hard_min=0.0,
            ),
            positive("sink_resistance", "Resistance of the heat sink to be checked.", "K/W", "R_s", required=False),
            Param(
                "other_heat",
                "Heat of other parts on the same heat sink.",
                unit="W",
                symbol="P_o",
                hard_min=0.0,
                default=0.0,
                default_reason="none",
            ),
        ),
        outputs=(
            Output("sink_needed", "Largest resistance of the heat sink that keeps the limit.", "K/W", "R_n"),
            Output("sink_temperature", "Temperature of the heat sink at the limit.", "degC", "t_n"),
            Output("total_heat", "Heat into the heat sink.", "W", "Q"),
            Output("junction", "Junction temperature with the given heat sink.", "degC", "t_x"),
            Output("case", "Case temperature with it.", "degC", "t_c"),
            Output("sink", "Temperature of that heat sink.", "degC", "t_s"),
            Output("margin", "Limit less junction temperature.", "delta_degC", "Δt"),
            Output("power_limit", "Power of one part at which the junction reaches its limit.", "W", "P_x"),
        ),
        formulas=(
            "Q = n·P + P_o, t_n = t_j − P·(R_c + R_i), R_n = (t_n − t_a)/Q",
            "t_s = t_a + Q·R_s, t_c = t_s + P·R_i, t_x = t_c + P·R_c",
            "P_x = (t_j − t_a − P_o·R_s)/(R_c + R_i + n·R_s)",
        ),
        assumptions=(
            "Steady heat, and all of it goes through the case into the heat sink.",
            ("The heat sink has one temperature: spreading from small parts is not included, see mechanical/H-1405."),
        ),
        limitations=(
            (
                "Power losses rise with the junction temperature: take them at the limit, and check that the heat "
                "sink is not on the edge of thermal runaway."
            ),
            "Short pulses need the transient thermal impedance of the data sheet.",
            "A part between two others on a long heat sink is hotter than this mean, see mechanical/H-1406.",
        ),
        sources=(CHAIN,),
        related=(
            "mechanical/H-9101",
            "mechanical/H-9102",
            "mechanical/H-9105",
            "mechanical/H-1402",
            "mechanical/H-1405",
            "mechanical/H-1406",
        ),
        formula=_formula,
    )
)
