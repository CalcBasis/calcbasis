"""mechanical/V-9001 — heat duty of a stream: sensible and latent heat, or the outlet temperature for a duty."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p808_fluid_temperature_drop import SPECIFIC_HEAT

CALC_ID = "mechanical/V-9001"

ENERGY_BALANCE = Source(
    title="Steady-flow energy balance on one stream of a heat exchanger (standard thermodynamics)",
    license_status="public_domain",
    note="Q = ṁ·c_p·|T_2 − T_1| for a single-phase stream with constant specific heat, plus ṁ·x·h_fg where a "
    "mass fraction x of the stream evaporates or condenses. The first law for a steady-flow device with no "
    "work and negligible kinetic and potential energy change; in every heat transfer and thermodynamics text. "
    "Checked on 2026-12-17 against Holman's example 10-8 as reproduced in the documentation of the "
    "open-source ht library (1.45 kg/s at 1900 J/(kg·K) heated from 15 to 85 °C: 192 850 W).",
    url="https://ht.readthedocs.io/en/release/ht.hx.html",
)


def _formula(v, ctx):
    flow, cp, t1 = v["mass_flow"], v["specific_heat"], v["inlet_temperature"]
    t2, duty_kw = v["outlet_temperature"], v["heat_duty"]
    heated = v["stream"] == "heated"
    if (t2 is None) == (duty_kw is None):
        raise CalcError(
            "invalid_value" if t2 is not None else "missing_input",
            f"{CALC_ID}: give either outlet_temperature (to get the duty) or heat_duty (to get the outlet "
            "temperature), not both and not neither.",
            hint="Leave out the one to be calculated.",
        )
    latent_heat, fraction = v["latent_heat"], v["phase_change_fraction"]
    if (latent_heat is None) != (fraction is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: latent_heat and phase_change_fraction go together.",
            hint="Give both for a stream that evaporates or condenses (fraction 1 when all of it changes "
            "phase), or neither for a single-phase stream.",
        )
    latent = 0.0 if latent_heat is None else flow * fraction * latent_heat * 1e3
    capacity = flow * cp
    if t2 is not None:
        rise = t2 - t1
        if (heated and rise < 0.0) or (not heated and rise > 0.0):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the stream is given as {v['stream']} but goes from {t1:g} °C to {t2:g} °C.",
                hint="Check stream, or exchange the inlet and outlet temperatures.",
            )
        sensible = capacity * abs(rise)
        if sensible + latent == 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the temperature does not change and no phase "
                "change is given, so no heat is exchanged. No result is returned.",
                hint="For a stream that condenses or boils at constant temperature give latent_heat and "
                "phase_change_fraction.",
            )
    else:
        sensible = duty_kw * 1e3 - latent
        if sensible < -1e-9 * latent:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the duty of {duty_kw:g} kW is less than the "
                f"{latent / 1e3:.5g} kW of the phase change alone. No result is returned.",
                hint="Lower phase_change_fraction: at this duty only part of the stream changes phase.",
            )
        sensible = max(sensible, 0.0)
        t2 = t1 + (sensible / capacity if heated else -sensible / capacity)
        if t2 < -273.15:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the duty would cool the stream below absolute "
                "zero. No result is returned.",
                hint="Check the duty, the mass flow and the units of the specific heat.",
            )
    if latent > 0.0 and sensible > 0.0:
        ctx.warn(
            "sensible_and_latent",
            "The stream both changes temperature and changes phase. Its temperature is then not linear in "
            "the heat exchanged: a single log mean temperature difference does not describe the exchanger, "
            "which must be split into zones.",
        )
    return {
        "heat_duty_result": (sensible + latent) / 1e3,
        "outlet_temperature_result": t2,
        "sensible_duty": sensible / 1e3,
        "latent_duty": latent / 1e3,
        "heat_capacity_rate": capacity,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat duty of a stream (sensible and latent heat, outlet temperature)",
        version="1.0.0",
        summary=(
            "Heat a stream takes up or gives off in a heat exchanger, Q = ṁ·c_p·|T_2 − T_1| plus ṁ·x·h_fg "
            "for a phase change, or the outlet temperature the stream reaches for a given duty. Used to "
            "close the heat balance between the hot and the cold side."
        ),
        keywords=(
            "heat duty",
            "heat load",
            "heat balance",
            "sensible heat",
            "latent heat",
            "outlet temperature",
            "heat capacity rate",
            "m cp delta T",
            "热负荷",
            "热平衡",
            "显热",
            "潜热",
            "出口温度",
            "换热量",
            "热容流率",
        ),
        inputs=(
            Param(
                "stream",
                "Whether the stream is heated (takes up heat) or cooled (gives off heat).",
                kind="choice",
                choices=("heated", "cooled"),
            ),
            Param(
                "mass_flow", "Mass flow of the stream.", unit="kg/s", symbol="ṁ", hard_min=0.0, hard_min_exclusive=True
            ),
            SPECIFIC_HEAT,
            Param(
                "inlet_temperature",
                "Temperature of the stream at the inlet.",
                unit="degC",
                symbol="T_1",
                hard_min=-273.15,
                hard_max=2000.0,
            ),
            Param(
                "outlet_temperature",
                "Temperature of the stream at the outlet. Give this or heat_duty, not both.",
                unit="degC",
                symbol="T_2",
                required=False,
                hard_min=-273.15,
                hard_max=2000.0,
            ),
            Param(
                "heat_duty",
                "Heat exchanged by the stream, as a positive number. Give this or outlet_temperature, not both.",
                unit="kW",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "latent_heat",
                "Latent heat of evaporation of the fluid at the operating pressure (optional; for a stream "
                "that evaporates or condenses).",
                unit="kJ/kg",
                symbol="h_fg",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "phase_change_fraction",
                "Mass fraction of the stream that evaporates or condenses (1 when all of it does). Required "
                "with latent_heat.",
                unit="1",
                symbol="x",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("heat_duty_result", "Heat exchanged by the stream (positive).", "kW", "Q"),
            Output("outlet_temperature_result", "Temperature of the stream at the outlet.", "degC", "T_2"),
            Output("sensible_duty", "Part of the duty that changes the temperature.", "kW", "Q_s"),
            Output("latent_duty", "Part of the duty that changes the phase.", "kW", "Q_l"),
            Output("heat_capacity_rate", "Mass flow times specific heat.", "W/K", "C", intermediate=True),
        ),
        formulas=(
            "Q = ṁ·c_p·|T_2 − T_1| + ṁ·x·h_fg",
            "T_2 = T_1 ± (Q − ṁ·x·h_fg)/(ṁ·c_p)   (+ heated, − cooled)",
            "C = ṁ·c_p",
        ),
        assumptions=(
            "Steady flow, no heat loss to the surroundings and no shaft work.",
            "Constant specific heat: use the value at the mean of inlet and outlet temperature.",
            "With a phase change, one specific heat is used for the whole temperature change; where the "
            "liquid and the vapour both change temperature noticeably, calculate each zone separately.",
        ),
        limitations=(
            "The duty of the hot side equals that of the cold side only without heat loss: run the "
            "calculation for each side and compare.",
            "Mixtures that condense or boil over a temperature range need an enthalpy curve, not a single latent heat.",
        ),
        sources=(ENERGY_BALANCE,),
        related=("mechanical/V-9002", "mechanical/V-9006", "mechanical/V-9011", "mechanical/P-123"),
        formula=_formula,
    )
)
