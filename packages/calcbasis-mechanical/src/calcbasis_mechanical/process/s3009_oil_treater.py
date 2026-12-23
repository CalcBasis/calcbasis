"""mechanical/S-3009 — upright oil treater: droplet size, diameter, retention and heat."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import OIL_TREATER, droplet_velocity, positive

CALC_ID = "mechanical/S-3009"


def _formula(v, ctx):
    flow, mu = v["oil_flow"] / 3600.0, v["oil_viscosity"]
    delta = v["water_density"] - v["oil_density"]
    drop = 700.0 * v["water_cut"] ** 0.33 * (min(mu, 70.0) / 70.0) ** 0.25
    fall = droplet_velocity(drop * 1e-6, delta, mu / 1000.0)
    least = math.sqrt(4.0 * flow / (math.pi * fall))
    if least > 1.22:
        least = least**2 / 1.22
    d = least if v["diameter"] is None else v["diameter"] / 1000.0
    spread = max(1.0, d / 1.22)
    area = math.pi * d**2 / 4.0
    oil = spread * flow * v["oil_time"] * 60.0 / area
    water = v["water_flow"] / 3600.0 * v["water_time"] * 60.0 / area
    out = {
        "droplet_size": drop,
        "settling_velocity": fall * 1000.0,
        "least_diameter": least * 1000.0,
        "flow_factor": spread,
        "oil_height": oil * 1000.0,
        "water_height": water * 1000.0,
        "liquid_height": (oil + water) * 1000.0,
    }
    if v["temperature_rise"] is not None:
        out["heat"] = (
            1.1
            * v["temperature_rise"]
            * (0.5 * v["oil_flow"] * v["oil_density"] + v["water_flow"] * v["water_density"])
            / 999.0
        )
    if d < least * (1.0 - 1e-9):
        ctx.warn("too_narrow", "The oil rises faster than the water droplets settle; take a wider vessel.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Upright oil treater: diameter, retention height and heat",
        version="1.0.0",
        summary=(
            "First size of a vertical treater that takes emulsified water out of oil: droplet size from the "
            "wanted water content, diameter for settling, height for the retention time that breaks the emulsion, "
            "and the heat to warm oil and water."
        ),
        keywords=(
            "heater treater sizing",
            "oil treater",
            "emulsion breaking retention time",
            "crude oil dehydration",
            "water droplet size in treater",
            "demulsification time",
            "破乳",
            "乳化液",
            "原油脱水",
            "加热处理器",
            "热化学沉降",
            "破乳停留时间",
            "电脱水前处理",
        ),
        inputs=(
            positive("oil_flow", "Oil flow.", "m**3/h", "Q_o"),
            positive("oil_density", "Density of the oil at the treating temperature.", "kg/m**3", "ρ_o"),
            positive("water_density", "Density of the water.", "kg/m**3", "ρ_w"),
            positive("oil_viscosity", "Dynamic viscosity of the oil at the treating temperature.", "mPa*s", "μ_o"),
            positive(
                "water_cut",
                "Water that may remain in the treated oil, in per cent of the volume.",
                "percent",
                "W_c",
                hard_max=50.0,
            ),
            positive(
                "oil_time",
                "Retention time of the oil. A bottle test gives it; 20 to 30 minutes are a starting point.",
                "min",
                "t_o",
                required=False,
                default=20,
                default_reason="lower end of the starting range",
            ),
            Param(
                "water_flow",
                "Water that is separated in the vessel.",
                unit="m**3/h",
                symbol="Q_w",
                hard_min=0.0,
                required=False,
                default=0.0,
                default_reason="only the oil side",
            ),
            positive(
                "water_time",
                "Retention time of the water.",
                "min",
                "t_w",
                required=False,
                default=20,
                default_reason="same as the oil",
            ),
            positive("diameter", "Inside diameter of an existing or chosen vessel.", "mm", "D", required=False),
            positive(
                "temperature_rise",
                "Temperature rise of oil and water, as a difference in kelvin.",
                "K",
                "Δt",
                required=False,
            ),
        ),
        checks=(
            Check(
                "oil_lighter",
                "hard",
                "The oil must be lighter than the water.",
                lambda v: v["oil_density"] < v["water_density"],
                hint="Heavier oil sinks; this vessel does not work then.",
            ),
        ),
        outputs=(
            Output("droplet_size", "Water droplet that has to settle.", "µm", "d_m"),
            Output("settling_velocity", "Settling velocity of this droplet in the oil.", "mm/s", "w"),
            Output("least_diameter", "Least inside diameter.", "mm", "D_m"),
            Output("flow_factor", "Factor for uneven flow in vessels wider than 1.22 m.", "1", "F"),
            Output("oil_height", "Height of the oil layer.", "mm", "h_o"),
            Output("water_height", "Height of the water layer.", "mm", "h_w"),
            Output("liquid_height", "Both layers together.", "mm", "h"),
            Output("heat", "Heat to warm oil and water, without losses.", "kW", "q"),
        ),
        formulas=(
            "d_m = 700·W_c^0.33·(μ_o/70)^0.25 (μ_o ≤ 70 mPa·s), 700·W_c^0.33 (above), in µm",
            "w = g·d_m²·(ρ_w − ρ_o)/(18·μ_o)",
            "F = max(1, D/1.22 m)",
            "D_m = [4·F·Q_o/(π·w)]^0.5",
            "h_o = 4·F·Q_o·t_o/(π·D²), h_w = 4·Q_w·t_w/(π·D²), h = h_o + h_w",
            "q = 1.1·Δt·(0.5·Q_o·s_o + Q_w·s_w), s = ρ/999 kg/m³ (kW, m³/h)",
        ),
        assumptions=(
            ("The emulsion breaks within the retention time. Chemicals and heat help; how much, only a test shows."),
            ("Free water has been taken out before; it only adds to the heat and the water layer."),
        ),
        limitations=(
            ("The droplet size is an empirical guide for crude oil. Bottle tests with the real emulsion come first."),
            ("Vessels with electrodes take more oil per area; this calculation does not cover them."),
            ("The heat has no loss to the surroundings and no evaporation in it."),
        ),
        sources=(OIL_TREATER,),
        related=(
            "mechanical/S-3001",
            "mechanical/S-3106",
            "mechanical/S-3007",
        ),
        formula=_formula,
    )
)
