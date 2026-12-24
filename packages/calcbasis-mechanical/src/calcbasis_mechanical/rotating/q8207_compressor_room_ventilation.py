"""mechanical/Q-8207 — ventilation of a compressor room."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE

CALC_ID = "mechanical/Q-8207"


def _formula(v, ctx):
    heat = v["heat_share"] * v["electrical_power"] + v["other_heat"]
    needed = 3.6e6 * heat / (v["density"] * v["specific_heat"] * v["temperature_rise"])
    supply = max(needed, v["intake_flow"])
    if v["intake_flow"] > needed:
        ctx.warn(
            "intake_decides", "The compressors draw more air than the heat needs; the opening must pass that flow."
        )
    out = {
        "supply_flow": supply,
        "exhaust_flow": supply - v["intake_flow"],
        "heat": heat,
        "flow_per_kilowatt": supply / v["electrical_power"],
    }
    if v["opening_velocity"] is not None:
        out["free_area"] = supply / 3600.0 / v["opening_velocity"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ventilation of a compressor room",
        version="1.0.0",
        summary="Air flow that carries the heat of compressors, blowers or pumps out of a machine room for a permitted temperature rise, with the air drawn in by the compressors and the free area of the openings.",
        keywords=(
            "compressor room ventilation",
            "machine room heat",
            "cooling air flow",
            "louvre area",
            "air cooled compressor",
            "空压机房通风",
            "机房散热",
            "通风量",
            "进风口面积",
            "风冷空压机",
        ),
        inputs=(
            Param(
                "electrical_power",
                "Electrical input of all running machines.",
                unit="kW",
                symbol="P_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_share",
                "Share of that power that is given to the air of the room.",
                symbol="y",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "temperature_rise",
                "Permitted temperature rise of the room above the outside air.",
                unit="delta_degC",
                symbol="Δt",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "intake_flow",
                "Air that the compressors draw from the room.",
                unit="m**3/h",
                symbol="Q_c",
                required=False,
                default=0.0,
                default_reason="intake from outside",
                hard_min=0.0,
            ),
            Param(
                "other_heat",
                "Heat of dryers, pipes and sun.",
                unit="kW",
                symbol="q_x",
                required=False,
                default=0.0,
                default_reason="machines only",
                hard_min=0.0,
            ),
            Param(
                "opening_velocity",
                "Velocity in the free area of the inlet opening.",
                unit="m/s",
                symbol="u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the outside air.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1.2,
                default_reason="air of 20 °C at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_heat",
                "Specific heat of the air.",
                unit="J/(kg*K)",
                symbol="c_p",
                required=False,
                default=1006.0,
                default_reason="dry air at room temperature",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("supply_flow", "Outside air that must enter.", "m**3/h", "Q_s"),
            Output("exhaust_flow", "Air that a fan must take out, at the density of the outside air.", "m**3/h", "Q_e"),
            Output("heat", "Heat given to the room.", "kW", "q"),
            Output("free_area", "Free area of the inlet.", "m**2", "A"),
            Output("flow_per_kilowatt", "Supply air for each kW of electrical input.", "m**3/(hour*kW)", "s_q"),
        ),
        formulas=(
            "q = y·P_1 + q_x",
            "Q_s = max(q/(ρ·c_p·Δt); Q_c)",
            "Q_e = Q_s − Q_c",
            "A = Q_s/u, s_q = Q_s/P_1",
        ),
        assumptions=(
            "The air of the room is well mixed and leaves at its temperature.",
            "Walls and roof lose no heat.",
        ),
        limitations=(
            "Hot air of a duct that leads outside does not count as heat to the room; lower the share for it.",
            "Louvres and nets have a free area well below their outer size.",
            "Close the openings in part in winter, so that condensate does not freeze.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/F-9310",
            "mechanical/Q-6011",
            "mechanical/Q-6001",
        ),
        formula=_formula,
    )
)
