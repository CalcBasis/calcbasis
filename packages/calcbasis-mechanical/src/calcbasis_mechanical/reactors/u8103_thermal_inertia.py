"""mechanical/U-8103 — thermal inertia of a calorimeter test."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import GAS_CONSTANT, ZERO, missing, own, positive, temperature

CALC_ID = "mechanical/U-8103"


def _formula(v, ctx):
    phi = 1.0 + v["container_mass"] * v["container_heat"] / (v["sample_mass"] * v["sample_heat"])
    out = {"phi": phi}
    if v["measured_rise"] is not None:
        out["rise"] = phi * v["measured_rise"]
        out["reaction_heat"] = v["sample_heat"] * out["rise"]
        if v["onset"] is not None:
            out["final_temperature"] = v["onset"] + out["rise"]
    if v["measured_rate"] is not None:
        out["rate"] = phi * v["measured_rate"]
        out["heat_rate"] = 1000.0 * v["sample_heat"] * out["rate"] / 60.0
    if v["measured_time"] is not None:
        out["time"] = v["measured_time"] / phi
    if v["activation_energy"] is not None:
        if v["onset"] is None:
            raise missing(CALC_ID, "the correction of the onset needs the onset.", "Give onset.")
        inverse = 1.0 / (v["onset"] + ZERO) + GAS_CONSTANT / (1000.0 * v["activation_energy"]) * math.log(phi)
        out["onset_corrected"] = 1.0 / inverse - ZERO
    if phi > 2.0:
        ctx.warn("high_inertia", "The thermal inertia is above 2: the corrected values are uncertain.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal inertia of an adiabatic test: phi factor and corrected values",
        version="1.0.0",
        summary=(
            "Thermal inertia (phi factor) of an adiabatic calorimeter test from sample and container, with the "
            "temperature rise, the self-heat rate, the time to maximum rate and the onset temperature corrected "
            "to a large vessel."
        ),
        keywords=(
            "phi factor",
            "thermal inertia",
            "ARC test correction",
            "adiabatic calorimetry",
            "self-heat rate correction",
            "onset temperature correction",
            "热惯量",
            "φ因子",
            "绝热量热",
            "修正绝热温升",
            "起始温度修正",
            "ARC数据",
        ),
        inputs=(
            positive("sample_mass", "Mass of the sample.", "g", "m_s"),
            positive("sample_heat", "Specific heat capacity of the sample.", "kJ/(kg*K)", "c_s"),
            positive("container_mass", "Mass of the container.", "g", "m_b"),
            positive(
                "container_heat",
                "Specific heat capacity of the container.",
                "kJ/(kg*K)",
                "c_b",
                required=False,
                default=0.5,
                default_reason="about steel; titanium has nearly the same",
            ),
            positive("measured_rise", "Temperature rise measured in the test.", "delta_degC", "Δ t_m", required=False),
            temperature("onset", "Temperature at which the self-heating was detected.", "t_m", required=False),
            positive("measured_rate", "Self-heat rate measured at the onset.", "delta_degC/min", "w_m", required=False),
            positive("measured_time", "Time to the maximum rate measured from the onset.", "h", "θ_m", required=False),
            positive(
                "activation_energy", "Activation energy, for the corrected onset.", "kJ/mol", "E_a", required=False
            ),
        ),
        outputs=(
            Output("phi", "Thermal inertia.", "1", "φ"),
            Output("rise", "Adiabatic temperature rise of the sample alone.", "delta_degC", "Δ t_ad"),
            Output("reaction_heat", "Heat released per mass of sample.", "kJ/kg", "q_r"),
            Output("rate", "Self-heat rate of the sample alone at the same temperature.", "delta_degC/min", "w"),
            Output("heat_rate", "Heat released per mass at the onset.", "W/kg", "q_0"),
            Output("time", "Time to the maximum rate of the sample alone from the same temperature.", "h", "θ"),
            Output(
                "onset_corrected",
                "Temperature at which the sample alone would show the same self-heat rate.",
                "degC",
                "t_o",
            ),
            Output("final_temperature", "End temperature of the sample alone from the measured onset.", "degC", "t_f"),
        ),
        formulas=(
            "φ = 1 + m_b·c_b/(m_s·c_s)",
            "Δt_ad = φ·Δt_m, q_r = c_s·Δt_ad, t_f = t_m + Δt_ad",
            "w = φ·w_m, q_0 = 1000·c_s·w/60, θ = θ_m/φ",
            "1/T_o = 1/T_m + (R/E_a)·ln φ",
        ),
        assumptions=(
            "Sample and container have the same temperature, and no heat is lost.",
            ("For rate, time and onset the reactant is hardly used up, so the rate depends on the temperature alone."),
        ),
        limitations=(
            (
                "The correction gets uncertain for a thermal inertia above about 2: at the higher temperatures of a "
                "real vessel other reactions can start."
            ),
            "Vapour pressure and gas at the higher temperature are not part of the correction.",
            (
                "Use measured heats and rates from calorimetry. A safety assessment needs a specialist and the local "
                "rules."
            ),
        ),
        sources=(
            own(
                "Heat balance of sample and container",
                "The heat of the reaction warms both; the factor is the ratio of both heat capacities to that of the sample.",
            ),
        ),
        related=(
            "mechanical/U-8101",
            "mechanical/U-8002",
            "mechanical/U-2002",
        ),
        formula=_formula,
    )
)
