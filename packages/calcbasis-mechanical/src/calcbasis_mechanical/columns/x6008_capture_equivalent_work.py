"""mechanical/X-6008 — work that carbon capture costs."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import ZERO, inner_fraction, positive, scope_error, value_error

CALC_ID = "mechanical/X-6008"


REZAZADEH = Source(
    title="Energy performance of advanced reboiled and flash stripper configurations for CO2 capture using monoethanolamine",
    publisher="F. Rezazadeh, W. F. Gale, Y.-J. Lin and others, Industrial & Engineering Chemistry Research 55, 4622-4631",
    year=2016,
    license_status="method_cited",
    url="https://eprints.whiterose.ac.uk/id/eprint/98413/",
    note="Equations 1 to 3 with their assumptions, and Tables 3 and 4 for the verification.",
)
MOLAR_MASS = 44.0095


def _formula(v, ctx):
    pressure = v["stripper_pressure"]
    if not 1.0 < pressure < 20.0:
        raise scope_error(CALC_ID, "the equation of the compression holds between 1 and 20 bar.", "Check the pressure.")
    hydraulic = v["solvent_volume"], v["pump_head"]
    if v["pump_work"] is not None and hydraulic != (None, None):
        raise value_error(CALC_ID, "give the work of the pumps or the data to work it out, not both.", "Leave one out.")
    if (hydraulic[0] is None) != (hydraulic[1] is None):
        raise value_error(CALC_ID, "the pumps need both the solvent and the pressure rise.", "Give both or none.")
    steam = v["reboiler_temperature"] + v["steam_approach"]
    if steam <= v["sink_temperature"]:
        raise value_error(CALC_ID, "the steam is not hotter than the sink.", "Check the temperatures.")
    heat = v["turbine_efficiency"] * (steam - v["sink_temperature"]) / (steam + ZERO) * v["reboiler_heat"]
    squeeze = 14.85 - 3.48 * math.log(pressure)
    if hydraulic[0] is not None:
        pumps = hydraulic[0] * hydraulic[1] / 10.0 / v["pump_efficiency"]
    else:
        pumps = v["pump_work"] or 0.0
        if v["pump_work"] is None:
            ctx.warn("no_pumps", "The work of the pumps is left out; it is often near 0.5 kJ/mol.")
    whole = heat + squeeze + pumps
    out = {
        "equivalent_work": whole,
        "heat_work": heat,
        "compression_work": squeeze,
        "pumping_work": pumps,
        "specific_work": 1000.0 * whole / (3.6 * MOLAR_MASS),
        "specific_heat": v["reboiler_heat"] / MOLAR_MASS,
        "heat_share": 100.0 * heat / whole,
    }
    if v["captured"] is not None:
        out["lost_power"] = out["specific_work"] * v["captured"] / 1000.0
        if v["gross_power"] is not None:
            out["penalty"] = 100.0 * out["lost_power"] / v["gross_power"]
            if out["penalty"] >= 100.0:
                raise value_error(CALC_ID, "the capture would take more than the plant gives.", "Check the flows.")
    elif v["gross_power"] is not None:
        raise value_error(CALC_ID, "the captured flow is missing.", "The penalty needs it.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Carbon dioxide capture with amines: equivalent work of heat, compression and pumps",
        version="1.0.0",
        summary=(
            "Electricity that a power plant loses to carbon dioxide capture: work that the steam of the reboiler "
            "would have given, compression to 150 bar, and the pumps, per mole and per tonne."
        ),
        keywords=(
            "CO2 capture energy penalty",
            "equivalent work CO2 capture",
            "reboiler duty equivalent work",
            "CO2 compression work 150 bar",
            "post combustion capture energy",
            "amine capture power loss",
            "二氧化碳捕集 能耗",
            "等效功 碳捕集",
            "碳捕集 再沸器 电耗",
            "二氧化碳压缩功",
            "燃烧后捕集 能耗",
        ),
        inputs=(
            positive(
                "reboiler_heat", "Heat of the reboiler per mole of carbon dioxide.", "kJ/mol", "q_r", hard_max=2000.0
            ),
            Param(
                "reboiler_temperature",
                "Temperature of the liquid in the reboiler.",
                unit="degC",
                symbol="t_r",
                hard_min=40.0,
                hard_max=250.0,
            ),
            positive(
                "stripper_pressure", "Absolute pressure at which the carbon dioxide leaves the stripper.", "bar", "P_s"
            ),
            Param(
                "pump_work",
                "Work of the solvent pumps per mole of carbon dioxide.",
                unit="kJ/mol",
                symbol="w_P",
                hard_min=0.0,
                required=False,
            ),
            positive(
                "solvent_volume",
                "Solvent that is pumped per mole of carbon dioxide, if the work is not known.",
                "L/mol",
                "v_s",
                required=False,
            ),
            positive("pump_head", "Pressure rise of the solvent pumps, all together.", "bar", "Δp_P", required=False),
            inner_fraction(
                "pump_efficiency", "Efficiency of the pumps.", "η_P", default=0.75, default_reason="value of the source"
            ),
            Param(
                "steam_approach",
                "Temperature of the steam above the reboiler.",
                unit="delta_degC",
                symbol="ΔT",
                hard_min=0.0,
                hard_max=100.0,
                default=5.0,
                default_reason="value of the source",
            ),
            Param(
                "sink_temperature",
                "Temperature at which the turbine gives off its heat.",
                unit="degC",
                symbol="t_k",
                hard_min=-20.0,
                hard_max=100.0,
                default=40.0,
                default_reason="value of the source",
            ),
            inner_fraction(
                "turbine_efficiency",
                "Efficiency of the turbine against the ideal one.",
                "η_t",
                default=0.9,
                default_reason="value of the source",
            ),
            positive("captured", "Carbon dioxide that is captured.", "t/h", "m_C", required=False),
            positive("gross_power", "Power of the plant without capture.", "MW", "P_g", required=False),
        ),
        outputs=(
            Output("equivalent_work", "Equivalent work in all.", "kJ/mol", "w_e"),
            Output("heat_work", "Work that the steam would have given.", "kJ/mol", "w_H"),
            Output("compression_work", "Work of the compression to 150 bar.", "kJ/mol", "w_C"),
            Output("pumping_work", "Work of the pumps.", "kJ/mol", "w_p"),
            Output("specific_work", "Equivalent work per tonne.", "kW*h/t", "e_C"),
            Output("specific_heat", "Heat of the reboiler per tonne.", "GJ/t", "q_t"),
            Output("heat_share", "Share of the heat in the equivalent work.", "%", "s_H"),
            Output("lost_power", "Power lost.", "MW", "P_v"),
            Output("penalty", "The same over the power of the plant.", "%", "δ_P"),
        ),
        formulas=(
            "w_e = w_H + w_C + w_p",
            "w_H = η_t·(t_r + ΔT − t_k)/(t_r + ΔT + 273.15)·q_r",
            "w_C = 14.85 − 3.48·ln P_s, P_s in bar, 1 < P_s < 20",
            "w_p = w_P, or v_s·Δp_P/(10·η_P)",
            "e_C = w_e/(3.6·M)·1000, q_t = q_r/M, M = 44.0095 g/mol",
            "P_v = e_C·m_C/1000, δ_P = 100·P_v/P_g",
        ),
        assumptions=(
            (
                "Steam for the reboiler is taken from the turbine and would have expanded to the sink temperature. A "
                "Carnot engine times an efficiency stands for the rest of the turbine."
            ),
            (
                "Compression in stages with a ratio of 2 or less, 86 % polytropic efficiency, cooling to 40 °C and "
                "water removed between them."
            ),
        ),
        limitations=(
            "The blower for the flue gas and the cooling water pumps are left out.",
            (
                "Equivalent work compares processes fairly: a hotter stripper needs less heat and less compression, "
                "but its steam is worth more."
            ),
            "A reboiler above about 120 °C destroys monoethanolamine.",
        ),
        sources=(REZAZADEH,),
        related=(
            "mechanical/X-6001",
            "mechanical/X-6003",
            "mechanical/X-6004",
            "mechanical/X-6011",
        ),
        formula=_formula,
    )
)
