"""mechanical/M-3206 — thermally permissible speed of a radial rolling bearing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing_heat import (
    AXOMEK,
    NSK_THERMAL,
    PARKER_PERMISSIBLE,
    REFERENCE_RISE,
    balance_speed,
    heat_flow_density,
    load_factor,
    seat_area,
    torques,
)
from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-3206"
OIL_HEAT = 28.6  # W for 1 L/min and 1 K


def _formula(v, ctx):
    area = seat_area(CALC_ID, v)
    mean = (v["bore"] + v["outside_diameter"]) / 2.0
    load = v["load"] * 1e3
    factor = load_factor(CALC_ID, v, load)
    rise = v["bearing_temperature"] - v["ambient_temperature"]
    if rise <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bearing ({v['bearing_temperature']:g} °C) is not hotter than its surroundings.",
            hint="Give the highest permissible bearing temperature. It has to be above the ambient temperature.",
        )
    transfer = v["heat_transfer"]
    if transfer is None:
        transfer = heat_flow_density(area) / REFERENCE_RISE * 1e6
    seats = transfer * 1e-6 * area * rise  # W; W/(m²·K) is 1e-6 W/(mm²·K)
    oil = 0.0
    if v["oil_flow"]:
        need(CALC_ID, v, "cooling by the oil flow", "oil_temperature_rise")
        oil = OIL_HEAT * v["oil_flow"] * v["oil_temperature_rise"]
    heat = seats + oil - v["external_heat"]
    if heat <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the heat from outside ({v['external_heat']:g} W) is more than the bearing can give off ({seats + oil:.4g} W).",
            hint="Use more cooling oil or allow a higher bearing temperature.",
        )
    base, viscosity = v["base_factor"], v["viscosity"]
    speed = balance_speed(heat, viscosity, mean, base, factor, load)
    out = {
        "permissible_speed": speed,
        "heat_through_seats": seats,
        "heat_by_oil": oil,
        "total_heat_flow": heat,
        "load_factor_used": factor,
        "heat_transfer_used": transfer,
    }
    reference = v["reference_speed"]
    if reference is not None:
        free, loaded = torques(reference, viscosity, mean, base, factor, load)
        turn = math.pi * reference / 30000.0
        lubricant, loading = turn * free / heat, turn * loaded / heat
        out["speed_ratio"] = speed / reference
        out["lubricant_parameter"], out["load_parameter"] = lubricant, loading
        if 0.01 <= lubricant <= 10.0 and 0.01 <= loading <= 10.0:
            out["speed_ratio_by_formula"] = 490.77 / (
                1.0 + 498.78 * lubricant**0.599 + 852.88 * loading**0.963 - 504.5 * lubricant**0.055 * loading**0.832
            )
    actual = v["speed"]
    if actual is not None:
        out["speed_utilization"] = actual / speed
        out["friction_power"] = math.pi * actual / 30000.0 * sum(torques(actual, viscosity, mean, base, factor, load))
        if actual > speed:
            ctx.warn(
                "too_fast",
                f"The bearing gets hotter than {v['bearing_temperature']:g} °C: the speed is above {speed:.0f} rpm. "
                "Use thinner oil, less load or more cooling.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermally permissible speed of a radial bearing",
        version="1.0.0",
        summary="Highest speed at which a radial rolling bearing stays below a chosen temperature with its real load, oil, cooling oil flow "
        "and surroundings, by the heat balance of DIN 732.",
        keywords=(
            "thermally permissible speed",
            "thermally safe operating speed",
            "permissible speed bearing",
            "DIN 732",
            "bearing heat balance",
            "bearing overheating",
            "oil cooling bearing",
            "speed ratio",
            "热许用转速",
            "热允许转速",
            "轴承发热",
            "轴承温度",
            "轴承许用转速",
        ),
        inputs=(
            positive("bore", "Bore of the bearing.", "mm", "d"),
            positive("outside_diameter", "Outside diameter of the bearing.", "mm", "D"),
            positive("width", "Width of the bearing.", "mm", "B"),
            positive("load", "Load that causes the friction. For light axial load, the radial load.", "kN", "P_1"),
            positive("viscosity", "Kinematic viscosity of the oil at the bearing temperature.", "mm**2/s", "ν"),
            positive(
                "base_factor",
                "Factor f_0 for the friction without load. Oil bath as in the catalogue, about half for run-in grease or oil mist, "
                "double for an oil jet or a vertical shaft.",
                None,
                "f_0",
                required=False,
                default=2.0,
                default_reason="deep groove ball bearings 62 in an oil bath",
            ),
            optional(
                "load_factor",
                "Factor f_1 for the friction from the load. Left out, the formula for deep groove ball bearings is used.",
                None,
                "f_1",
            ),
            optional(
                "static_load_rating", "Basic static load rating, for f_1 of a deep groove ball bearing.", "kN", "C_0"
            ),
            Param(
                "bearing_temperature",
                "Highest permissible mean temperature of the bearing.",
                unit="degC",
                symbol="θ",
                default=70.0,
                default_reason="temperature of the reference conditions",
            ),
            Param(
                "ambient_temperature",
                "Temperature around the housing.",
                unit="degC",
                symbol="θ_A",
                default=20.0,
                default_reason="room temperature",
            ),
            optional(
                "heat_transfer",
                "Heat transfer coefficient of the seats, usually 200 to 1000 W/(m²·K). Left out, the reference value, 320 up to "
                "50000 mm².",
                "W/(m**2*K)",
                "k_q",
            ),
            optional("seat_area", "Area of both seats, if it is known. Left out, π·B·(D + d).", "mm**2", "A_S"),
            Param(
                "oil_flow",
                "Oil that flows through the bearing.",
                unit="L/min",
                symbol="V_L",
                default=0.0,
                default_reason="oil bath or grease without circulation",
                hard_min=0.0,
            ),
            optional(
                "oil_temperature_rise", "Temperature of the oil at the outlet minus the inlet.", "delta_degC", "Δθ_L"
            ),
            Param(
                "external_heat",
                "Heat that flows into the bearing from outside. Negative for outside cooling.",
                unit="W",
                symbol="Φ_E",
                default=0.0,
                default_reason="no other heat source",
            ),
            optional("reference_speed", "Thermal reference speed, for the parameters of DIN 732.", "rpm", "n_θr"),
            optional("speed", "Speed of the machine, to check.", "rpm", "n"),
        ),
        outputs=(
            Output("permissible_speed", "Thermally permissible speed.", "rpm", "n_θ"),
            Output("speed_utilization", "Speed over permissible speed.", "1", "n/n_θ"),
            Output("friction_power", "Friction power at the speed of the machine.", "W", "N_f"),
            Output("total_heat_flow", "Heat that the friction may bring in.", "W", "Φ"),
            Output("heat_through_seats", "Heat that leaves through the seats.", "W", "Φ_S"),
            Output("heat_by_oil", "Heat that the oil carries away.", "W", "Φ_L"),
            Output("speed_ratio", "Permissible speed over reference speed.", "1", "f_n"),
            Output("lubricant_parameter", "Lubricant film parameter.", "1", "K_L"),
            Output("load_parameter", "Load parameter.", "1", "K_P"),
            Output("speed_ratio_by_formula", "Speed ratio by the closed formula of DIN 732, to compare.", "1", "f_n,a"),
            Output("load_factor_used", "Factor f_1 used.", "1", "f_1,u"),
            Output("heat_transfer_used", "Heat transfer coefficient used.", "W/(m**2*K)", "k_q,u"),
        ),
        formulas=(
            "π·n_θ/30000·[10⁻⁷·f_0·(ν·n_θ)^⅔·d_m³ + f_1·P_1·d_m] = Φ",
            "Φ = Φ_S + Φ_L − Φ_E",
            "Φ_S = k_q·A_S·(θ − θ_A), A_S = π·B·(D + d)",
            "Φ_L = 28.6·V_L·Δθ_L in W, V_L in L/min",
            "K_L·f_n^(5/3) + K_P·f_n = 1, n_θ = f_n·n_θr",
            "K_L = π·n_θr/30000·10⁻⁷·f_0·(ν·n_θr)^⅔·d_m³/Φ, K_P = π·n_θr/30000·f_1·P_1·d_m/Φ",
            "f_n,a = 490.77/(1 + 498.78·K_L^0.599 + 852.88·K_P^0.963 − 504.5·K_L^0.055·K_P^0.832)",
            "f_1 = 0.0009·(P_1/C_0)^0.5 (deep groove ball bearings)",
        ),
        assumptions=(
            "The speed comes from the heat balance itself. The closed formula of DIN 732 is shown only to compare.",
            "One mean temperature for the whole bearing. Without a value, k_q is the reference heat flow density over 50 K.",
            "Lengths in mm and torques in N·mm in the formulas.",
        ),
        limitations=(
            "The heat transfer of a housing is known only roughly: published values range from 200 to 1000 W/(m²·K).",
            "Rubbing seals, a high oil level and fresh grease make more heat. Just after greasing f_0 can be twice as large.",
            "The cage and the oil film set other limits: check mechanical/M-3207. Thrust ball bearings are not covered.",
            "DIN 732 was not read itself. The formulas come from papers and makers that print them.",
        ),
        sources=(PARKER_PERMISSIBLE, NSK_THERMAL, AXOMEK),
        related=("mechanical/M-3205", "mechanical/M-3207", "mechanical/M-3201", "mechanical/M-3203"),
        formula=_formula,
    )
)
