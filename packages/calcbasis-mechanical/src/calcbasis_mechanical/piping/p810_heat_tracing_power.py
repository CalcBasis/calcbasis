"""mechanical/P-810 — electric heat tracing power to hold a pipe at its maintain temperature."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p801_bare_pipe_heat_loss import (
    AIR_PRESSURE,
    AIR_PROPERTIES,
    AMBIENT_TEMPERATURE,
    CHURCHILL_BERNSTEIN,
    CHURCHILL_CHU,
    EMISSIVITY,
    MIXED,
    RADIATION,
    WIND_SPEED,
)
from .p802_insulated_pipe_heat_loss import CONDUCTIVITY, CYLINDER_CONDUCTION, PIPE_DIAMETER, insulated_pipe

CALC_ID = "mechanical/P-810"

TRACING = Source(
    title="Heat tracing power as the heat loss of the insulated pipe at the maintain temperature, times a "
    "safety factor",
    license_status="own_derivation",
    note="The tracer has to replace the loss through the insulation at the lowest design ambient temperature "
    "with the design wind. IEEE 515 and IEC/IEEE 60079-30-2 (formerly IEC 62395 for industrial use) set out "
    "the design procedure and recommend a safety margin on the calculated loss; they were not read, and the "
    "margin is an input here.",
)


def _formula(v, ctx):
    r = insulated_pipe(
        v["outside_diameter"] / 1e3,
        [(v["insulation_thickness"] / 1e3, v["insulation_conductivity"])],
        v["maintain_temperature"],
        v["ambient_temperature"],
        v["emissivity"],
        v["wind_speed"],
        v["air_pressure"],
        CALC_ID,
    )
    loss = r["per_length"]
    if loss <= 0.0:
        ctx.warn(
            "no_heating_needed",
            "The ambient temperature is not below the maintain temperature, so the line needs no heat.",
        )
        return {"heat_loss_per_length": loss, "design_power_per_length": 0.0}
    design = v["safety_factor"] * loss
    out = {"heat_loss_per_length": loss, "design_power_per_length": design}
    heater = v["heater_output"]
    if heater is not None:
        passes = math.ceil(design / heater - 1e-9)
        out["tracer_passes"] = float(passes)
        out["installed_power_per_length"] = passes * heater
        if passes > 4:
            ctx.warn(
                "many_tracer_passes",
                f"{passes} passes of this heater are needed. More than a few parallel passes are impractical: "
                "use a higher-output heater or more insulation.",
            )
    if v["length"] is not None:
        out["total_power"] = out.get("installed_power_per_length", design) * v["length"] / 1e3
    if v["wind_speed"] == 0.0:
        ctx.warn(
            "still_air_assumed",
            "The loss was calculated for still air. Outdoor tracing is designed for the site's design wind "
            "speed, which raises the loss.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Electric heat tracing power",
        version="1.0.0",
        summary=(
            "Heating power per metre needed to hold an insulated pipe at its maintain temperature: the heat "
            "loss at the lowest ambient temperature and design wind from the P-802 model, times a safety "
            "factor. With a heater output per metre it gives the number of tracer passes and the total power."
        ),
        keywords=(
            "heat tracing power",
            "electric trace heating",
            "freeze protection tracing",
            "heat trace watts per metre",
            "temperature maintenance heating cable",
            "电伴热功率",
            "伴热带选型",
            "管道防冻伴热",
        ),
        inputs=(
            PIPE_DIAMETER,
            Param(
                "maintain_temperature",
                "Temperature the pipe is to be held at.",
                unit="degC",
                symbol="T_m",
                hard_min=-200.0,
                hard_max=700.0,
            ),
            Param(
                "insulation_thickness",
                "Thickness of the insulation.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            CONDUCTIVITY,
            AMBIENT_TEMPERATURE,
            EMISSIVITY,
            WIND_SPEED,
            Param(
                "safety_factor",
                "Margin on the calculated loss for insulation ageing, moisture, supports and voltage tolerance. "
                "Margins of 10 to 25 % (1.10 to 1.25) are typical; the project specification governs. No default.",
                symbol="SF",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "heater_output",
                "Rated output of the heating cable per metre at the maintain temperature. Optional: when "
                "given, the number of parallel passes is returned. Self-regulating cable output falls with "
                "temperature, so read it from the maker's curve at the maintain temperature.",
                unit="W/m",
                symbol="P_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the traced pipe. Optional: when given, the total power is returned.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            AIR_PRESSURE,
        ),
        outputs=(
            Output("design_power_per_length", "Required heating power per metre of pipe.", "W/m", "P_d"),
            Output("heat_loss_per_length", "Calculated heat loss per metre.", "W/m", "q_l"),
            Output("tracer_passes", "Number of parallel passes of the given heater.", "1", "n"),
            Output("installed_power_per_length", "Heater output installed per metre of pipe.", "W/m", "P_inst"),
            Output("total_power", "Power for the given length (installed if a heater is given).", "kW", "P_tot"),
        ),
        formulas=(
            "q_l from the insulated-pipe heat balance of P-802 at T_m and T_a",
            "P_d = SF·q_l",
            "n = ceil(P_d/P_h),   P_inst = n·P_h",
            "P_tot = P_inst·L   (or P_d·L without a heater)",
        ),
        assumptions=(
            "Same model as P-802: steady state, single horizontal pipe, one insulation layer, surroundings at "
            "the air temperature.",
            "The pipe wall is at the maintain temperature all round; the tracer adds no resistance.",
            "The ambient temperature is the lowest design value and the wind speed the design value for the site.",
        ),
        limitations=(
            "Valves, flanges, pumps and supports need extra tracer length (allowances come from the heater "
            "maker); they are not included.",
            "This is a maintenance load. Heating a line up from cold, or melting a frozen line, needs more "
            "power or time.",
            "Does not check the maximum sheath temperature, the temperature class in hazardous areas or the "
            "circuit length; those come from the standard and the maker's data.",
        ),
        sources=(TRACING, CYLINDER_CONDUCTION, CHURCHILL_CHU, CHURCHILL_BERNSTEIN, MIXED, AIR_PROPERTIES, RADIATION),
        related=("mechanical/P-802", "mechanical/P-809", "mechanical/P-804"),
        formula=_formula,
    )
)
