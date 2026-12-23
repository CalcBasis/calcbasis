"""mechanical/D-3302 — cooling time and surface of a batch cooling crystallizer."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, one_of, positive, scope_error

CALC_ID = "mechanical/D-3302"


def _formula(v, ctx):
    hot, cold, water = v["start_temperature"], v["end_temperature"], v["coolant_temperature"]
    if not hot > cold:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the start must be hotter than the end.",
            hint="The batch is cooled.",
        )
    if water >= cold:
        raise scope_error(
            CALC_ID,
            f"a coolant of {water:.4g} °C cannot cool the batch to {cold:.4g} °C.",
            "Use a colder coolant.",
        )
    heat = v["batch_mass"] * v["specific_heat"] * (hot - cold) / 1000.0
    crystals = v["crystal_mass"] * v["crystallization_heat"]
    capacity = 1000.0 * (heat + crystals) / (hot - cold)  # J/K
    if capacity <= 0.0:
        raise scope_error(CALC_ID, "the crystals would take up all the heat.", "Check the heat of crystallization.")
    units = math.log((hot - water) / (cold - water))
    u = v["heat_transfer_coefficient"]
    stream = None
    if v["coolant_flow"] is not None:
        stream = v["coolant_flow"] * v["coolant_specific_heat"] / 3600.0  # W/K
    if one_of(CALC_ID, v, ("area", "cooling_time")) == "area":
        area = v["area"]
        conductance = u * area
        if stream is not None:
            conductance = -stream * math.expm1(-conductance / stream)
        hours = capacity * units / conductance / 3600.0
    else:
        hours = v["cooling_time"]
        conductance = capacity * units / (3600.0 * hours)
        if stream is not None:
            if conductance >= stream:
                raise scope_error(
                    CALC_ID, "this coolant flow cannot take up the heat in this time.", "Use more coolant or more time."
                )
            conductance = -stream * math.log1p(-conductance / stream)
        area = conductance / u
    return {
        "time": hours,
        "surface": area,
        "total_heat": (heat + crystals) / 1000.0,
        "crystallization_share": crystals / (heat + crystals),
        "mean_duty": (heat + crystals) / (3600.0 * hours),
        "first_duty": capacity * units / (3600.0 * hours) * (hot - water) / 1000.0,
        "first_cooling_rate": units * (hot - water) / hours,
        "last_cooling_rate": units * (cold - water) / hours,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cooling time and surface of a batch crystallizer",
        version="1.0.0",
        summary=(
            "Time to cool a batch of solution with its heat of crystallization through a jacket or coil, or the "
            "surface for a given time, with the heat and the cooling rate at the start and at the end."
        ),
        keywords=(
            "batch cooling crystallizer",
            "cooling time",
            "jacketed crystallizer",
            "cooling surface",
            "cooling rate",
            "heat of crystallization",
            "冷却结晶器",
            "降温时间",
            "冷却面积",
            "夹套冷却",
            "降温速率",
            "间歇结晶",
        ),
        inputs=(
            positive("batch_mass", "Mass of the batch.", "kg", "m"),
            positive("specific_heat", "Mean specific heat of the batch.", "J/(kg*K)", "c_p"),
            Param(
                "start_temperature",
                "Temperature at the start.",
                unit="degC",
                symbol="t_1",
                hard_min=-100.0,
                hard_max=400.0,
            ),
            Param(
                "end_temperature", "Temperature at the end.", unit="degC", symbol="t_2", hard_min=-100.0, hard_max=400.0
            ),
            Param(
                "coolant_temperature",
                "Temperature of the coolant at its inlet.",
                unit="degC",
                symbol="t_c",
                hard_min=-150.0,
                hard_max=400.0,
            ),
            positive("heat_transfer_coefficient", "Overall heat transfer coefficient.", "W/(m**2*K)", "U"),
            positive("area", "Cooling surface. Give this or the time.", "m**2", "A", required=False),
            positive("cooling_time", "Time wanted.", "hour", "t", required=False),
            Param(
                "crystal_mass",
                "Crystals that form during cooling.",
                unit="kg",
                symbol="C",
                required=False,
                default=0.0,
                default_reason="no crystals",
                hard_min=0.0,
            ),
            Param(
                "crystallization_heat",
                "Heat set free per kg of crystals; negative if crystallizing takes up heat.",
                unit="kJ/kg",
                symbol="h_c",
                required=False,
                default=0.0,
                default_reason="no heat of crystallization given",
                hard_min=-2000.0,
                hard_max=2000.0,
            ),
            positive(
                "coolant_flow",
                "Flow of the coolant. Without it the coolant keeps its temperature.",
                "kg/h",
                "m_c",
                required=False,
            ),
            positive(
                "coolant_specific_heat",
                "Specific heat of the coolant.",
                "J/(kg*K)",
                "c_c",
                required=False,
                default=4186.0,
                default_reason="water",
            ),
        ),
        outputs=(
            Output("time", "Cooling time.", "hour", "t_k"),
            Output("surface", "Cooling surface.", "m**2", "A_k"),
            Output("total_heat", "Heat removed from the batch.", "MJ", "Q"),
            Output("crystallization_share", "Share of the heat that comes from crystallization.", "1", "x_h"),
            Output("mean_duty", "Mean cooling duty.", "kW", "q_m"),
            Output("first_duty", "Cooling duty at the start.", "kW", "q_1"),
            Output("first_cooling_rate", "Cooling rate at the start.", "K/hour", "r_1"),
            Output("last_cooling_rate", "Cooling rate at the end.", "K/hour", "r_2"),
        ),
        formulas=(
            "Q = [m·c_p·(t_1 − t_2)/1000 + C·h_c]/1000",
            "K_e = 10⁶·Q/(t_1 − t_2), N = ln[(t_1 − t_c)/(t_2 − t_c)]",
            "k = U·A_k, or with a coolant flow k = w·[1 − exp(−U·A_k/w)], w = m_c·c_c/3600",
            "t_k = K_e·N/(3600·k)",
            "x_h = C·h_c/(1000·Q), q_m = Q/(3.6·t_k)",
            "r_1 = N·(t_1 − t_c)/t_k, r_2 = N·(t_2 − t_c)/t_k, q_1 = K_e·r_1/(3.6·10⁶)",
        ),
        assumptions=(
            ("The batch is well mixed, and the crystals form in proportion to the drop in temperature."),
            ("The heat transfer coefficient stays the same; the vessel wall is left out."),
        ),
        limitations=(
            (
                "Cooling with a constant coolant is fastest at the start, when there are few crystals: this makes "
                "many fine ones. Control the coolant instead."
            ),
            (
                "Crystals that grow on the cooling surface lower the coefficient. Keep the wall only slightly "
                "colder than the batch."
            ),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-3001",
            "mechanical/D-3301",
            "mechanical/D-3209",
        ),
        formula=_formula,
    )
)
