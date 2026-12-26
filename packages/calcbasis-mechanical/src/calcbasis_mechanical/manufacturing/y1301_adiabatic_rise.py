"""mechanical/Y-1301 — adiabatic temperature rise of the chip."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MIT, scope_error

CALC_ID = "mechanical/Y-1301"


def _formula(v, ctx):
    rise = v["heat_share"] * v["specific_energy"] * 1.0e6 / (v["density"] * v["specific_heat"])
    out = {"temperature_rise": rise, "chip_temperature": v["start_temperature"] + rise}
    if v["melting_temperature"] is not None:
        room = v["melting_temperature"] - v["start_temperature"]
        if room <= 0.0:
            raise scope_error(CALC_ID, "the work is not below its melting point.", "Check both temperatures.")
        out["melting_share"] = 100.0 * rise / room
        if rise > room:
            ctx.warn(
                "above_melting", "The rise passes the melting point: heat is lost or the specific energy is too high."
            )
    if v["removal_rate"] is not None:
        # MPa·cm³/min = J/min
        power = v["specific_energy"] * v["removal_rate"] / 60000.0
        out["chip_heat"] = v["heat_share"] * power
        out["other_heat"] = (1.0 - v["heat_share"]) * power
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Adiabatic temperature rise of the chip",
        version="1.0.0",
        summary="Mean temperature of a chip that keeps the heat of its own cutting, from the specific cutting energy, the density and the specific heat, with the share of the melting point and the heat flow.",
        keywords=(
            "adiabatic temperature",
            "chip temperature",
            "cutting heat",
            "specific energy",
            "绝热温升",
            "切屑温度",
            "切削热",
            "比能",
        ),
        inputs=(
            Param(
                "specific_energy",
                "Specific cutting energy, equal to the specific cutting force.",
                unit="MPa",
                symbol="u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("density", "Density of the work.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "specific_heat",
                "Specific heat of the work near the mean temperature.",
                unit="J/(kg*K)",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_share",
                "Share of the cutting energy that stays in the chip.",
                symbol="β",
                required=False,
                default=1.0,
                default_reason="upper limit, no heat lost to work and tool",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "start_temperature",
                "Temperature of the work before the cut.",
                unit="degC",
                symbol="T_0",
                required=False,
                default=20.0,
                default_reason="room temperature",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "melting_temperature",
                "Melting temperature, to compare.",
                unit="degC",
                symbol="T_m",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "removal_rate",
                "Volume cut per minute, for the heat flow.",
                unit="cm**3/min",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("temperature_rise", "Rise of the mean chip temperature.", "delta_degC", "ΔT"),
            Output("chip_temperature", "Mean temperature of the chip.", "degC", "T_c"),
            Output("melting_share", "Rise over the rise needed to reach the melting point.", "percent", "q_m"),
            Output("chip_heat", "Heat carried away by the chips.", "kW", "P_c"),
            Output("other_heat", "Heat left to work, tool and coolant.", "kW", "P_w"),
        ),
        formulas=(
            "ΔT = β·u/(ρ·c)",
            "T_c = T_0 + ΔT",
            "P_c = β·u·Q",
        ),
        assumptions=("The whole chip has one temperature and the specific heat does not change with it.",),
        limitations=(
            "The face of the tool gets hotter than the mean of the chip; see mechanical/Y-1302.",
            "At high temperature the specific heat of steel is far above its value at room temperature, so the real rise is smaller.",
        ),
        sources=(MIT,),
        related=(
            "mechanical/Y-1302",
            "mechanical/Y-1303",
            "mechanical/Y-1201",
        ),
        formula=_formula,
    )
)
