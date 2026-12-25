"""mechanical/H-9305 — error of a sensor pressed on a surface."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import AHTT_FIN, coefficient, own, positive, scope_error, temperature

CALC_ID = "mechanical/H-9305"


SPOT = own(
    "Heat that a sensor draws from a thick body",
    "Derived from conduction in a half space under a disc with an even heat flux, whose mean rise is 8/(3·π²·k·a) times "
    "the heat flow, in series with the contact and the leads.",
)


def _formula(v, ctx):
    h, spot = v["lead_coefficient"], v["contact_diameter"] / 1000.0
    conductance = 0.0
    for row in v["leads"]:
        d, k = row["diameter"] / 1000.0, row["conductivity"]
        reach = 1.0 if v["lead_length"] is None else math.tanh(math.sqrt(4.0 * h / (k * d)) * v["lead_length"] / 1000.0)
        conductance += math.pi / 2.0 * math.sqrt(h * k * d**3) * reach
    body = 16.0 / (3.0 * math.pi**2 * v["body_conductivity"] * spot)
    joint = v["contact_resistance"] / (math.pi / 4.0 * spot**2)
    share = (body + joint) * conductance / (1.0 + (body + joint) * conductance)
    air = v["air_temperature"]
    if v["reading"] == "surface":
        surface = v["temperature"]
        shown = surface + share * (air - surface)
    else:
        shown = v["temperature"]
        if share > 0.9:
            raise scope_error(
                CALC_ID, "the sensor shows little more than the temperature of the air.", "Improve the contact."
            )
        surface = (shown - share * air) / (1.0 - share)
        if surface < -273.15:
            raise scope_error(CALC_ID, "the surface would be below absolute zero.", "Check the temperatures.")
    if share > 0.05:
        ctx.warn("large_error", "The sensor misses more than 5 % of the difference to the air: use thinner leads.")
    return {
        "error": shown - surface,
        "surface_temperature": surface,
        "indicated_temperature": shown,
        "error_ratio": share,
        "lead_flow": conductance * (shown - air),
        "lead_conductance": conductance,
        "spot_resistance": body,
        "joint_resistance": joint,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sensor on a surface: error by the heat its leads draw off",
        version="1.0.0",
        summary=(
            "Error of a thermocouple or other contact sensor on a warm or cold surface, because its leads carry "
            "heat to the air and cool the spot they touch, and the true surface temperature."
        ),
        keywords=(
            "surface thermocouple error",
            "contact thermometer error",
            "surface temperature measurement",
            "thermocouple attached to surface",
            "lead wire conduction error",
            "thermocouple installation error",
            "表面测温误差",
            "表面热电偶",
            "贴片热电偶误差",
            "引线导热误差",
            "壁温测量",
            "接触测温",
        ),
        inputs=(
            Param(
                "reading",
                "What the given temperature is: that shown by the sensor, or the true one of the surface.",
                kind="choice",
                choices=("indicated", "surface"),
            ),
            temperature("temperature", "Temperature shown by the sensor, or true temperature of the surface.", "t_x"),
            temperature("air_temperature", "Temperature of the air around the leads.", "t_a"),
            positive("body_conductivity", "Conductivity of the body under the surface.", "W/(m*K)", "k_b"),
            positive("contact_diameter", "Diameter of the spot that the sensor touches.", "mm", "d_c"),
            Param(
                "contact_resistance",
                "Resistance of the contact, times its area.",
                unit="m**2*K/W",
                symbol="r_c",
                hard_min=0.0,
                default=0.0,
                default_reason="sensor soldered or welded on",
            ),
            Param(
                "leads",
                "Leads that leave the surface into the air, one row each.",
                kind="table",
                fields=(
                    positive("diameter", "Diameter of the wire.", "mm", "d_i"),
                    positive("conductivity", "Conductivity of the wire.", "W/(m*K)", "k_i"),
                ),
                min_rows=1,
                max_rows=4,
            ),
            coefficient("lead_coefficient", "Surface coefficient of the air on the leads, radiation included.", "h"),
            positive(
                "lead_length", "Length of the leads in the air; left out for long leads.", "mm", "L", required=False
            ),
        ),
        outputs=(
            Output("error", "Temperature shown less that of the surface.", "K", "Δt"),
            Output("surface_temperature", "True temperature of the surface.", "degC", "t_s"),
            Output("indicated_temperature", "Temperature shown by the sensor.", "degC", "t_i"),
            Output("error_ratio", "Error over the difference between air and surface.", "1", "x"),
            Output("lead_flow", "Heat that the leads carry off.", "W", "Q"),
            Output("lead_conductance", "Heat flow of all leads per kelvin.", "W/K", "G"),
            Output("spot_resistance", "Resistance of the body around the spot.", "K/W", "R_b"),
            Output("joint_resistance", "Resistance of the contact.", "K/W", "R_c"),
        ),
        formulas=(
            "G = Σ (h·π·d_i·k_i·π·d_i²/4)^0.5·tanh(m_i·L), m_i = [4·h/(k_i·d_i)]^0.5",
            "R_b = 16/(3·π²·k_b·d_c)",
            "R_c = r_c/(π·d_c²/4)",
            "x = (R_b + R_c)·G/[1 + (R_b + R_c)·G]",
            "t_i = t_s + x·(t_a − t_s), Q = G·(t_i − t_a)",
        ),
        assumptions=(
            "The body is thick against the spot, and heat enters the spot with an even flux.",
            "The leads stand free in the air, side by side, and lose no heat at their far ends.",
            "The sensor has the temperature of its side of the contact.",
        ),
        limitations=(
            (
                "Leads that run along the surface for some 20 diameters or more before they leave it make the error "
                "far smaller."
            ),
            "A thin sheet cools more than a thick body: this error is then too small.",
            (
                "The pad or tape over a sensor changes the heat flow from the surface as well, which is not included; "
                "insulated leads lose more heat than bare ones if their cover is thin."
            ),
        ),
        sources=(
            SPOT,
            AHTT_FIN,
        ),
        related=(
            "mechanical/H-1301",
            "mechanical/H-1405",
            "mechanical/H-9301",
            "mechanical/H-5302",
        ),
        formula=_formula,
    )
)
