"""mechanical/S-5007 — disc turbine with gas: flooding, dispersion and power."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, register

from ._common import GAS_FLOODING, GASSED_POWER, G, positive

CALC_ID = "mechanical/S-5007"


def _formula(v, ctx):
    d, tank = v["impeller_diameter"] / 1000.0, v["tank_diameter"] / 1000.0
    n, q = v["speed"] / 60.0, v["gas_flow"] / 3600.0
    ratio = d / tank
    flow_number, froude = q / (n * d**3), n**2 * d / G
    flooded = 30.0 * ratio**3.5 * froude
    spread = 0.2 * math.sqrt(ratio * froude)
    plain = v["power_number"] * v["liquid_density"] * n**3 * d**5
    if flow_number < 0.035:
        share = 1.0 - 12.6 * flow_number
    else:
        share = 0.62 - 1.85 * flow_number
    michel = 0.706 * (plain**2 * n * d**3 / q**0.56) ** 0.45
    out = {
        "flow_number": flow_number,
        "froude_number": froude,
        "flooding_flow": flooded * n * d**3 * 3600.0,
        "flooding_use": flow_number / flooded,
        "flooding_speed": (q * G / (30.0 * ratio**3.5 * d**4)) ** (1.0 / 3.0) * 60.0,
        "dispersion_flow": spread * n * d**3 * 3600.0,
        "dispersion_speed": math.sqrt(q * math.sqrt(G) / (0.2 * math.sqrt(ratio) * d**3.5)) * 60.0,
        "ungassed_power": plain / 1000.0,
        "power_michel": min(michel, plain) / 1000.0,
    }
    if share > 0.0:
        out["power_calderbank"] = share * plain / 1000.0
    if out["flooding_use"] > 1.0 + 1e-9:
        ctx.warn("flooded", "The impeller is flooded: the gas rises past it and is not dispersed.")
    elif flow_number > spread * (1.0 + 1e-9):
        ctx.warn("not_dispersed", "The gas does not reach the lower part of the tank; more speed is needed for that.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stirred tank with gas: flooding and power of a disc turbine",
        version="1.0.0",
        summary=(
            "Checks if a disc turbine (Rushton) can take a gas flow: the flow and speed at which it floods, the "
            "speed that spreads the gas through the whole tank, and the power it still draws with gas."
        ),
        keywords=(
            "gassed power",
            "aerated stirred tank power",
            "impeller flooding",
            "Rushton turbine flooding",
            "Michel Miller",
            "complete gas dispersion speed",
            "aeration number",
            "通气功率",
            "通气搅拌",
            "气泛",
            "泛点转速",
            "搅拌桨气泛",
            "通气准数",
            "发酵罐搅拌",
        ),
        inputs=(
            positive("gas_flow", "Gas flow at the conditions near the impeller.", "m**3/h", "Q_g"),
            positive("impeller_diameter", "Diameter of the disc turbine.", "mm", "D"),
            positive("tank_diameter", "Inside diameter of the tank.", "mm", "T"),
            positive("speed", "Speed of the impeller.", "rpm", "N"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ"),
            positive(
                "power_number",
                "Power number of the turbine without gas.",
                "1",
                "N_p",
                required=False,
                default=5.0,
                default_reason="disc turbine in turbulent flow",
            ),
        ),
        checks=(
            Check(
                "impeller_in_tank",
                "hard",
                "The impeller must be smaller than the tank.",
                lambda v: v["impeller_diameter"] < v["tank_diameter"],
                hint="Check the two diameters.",
            ),
        ),
        outputs=(
            Output("flow_number", "Gas flow number.", "1", "Fl"),
            Output("froude_number", "Froude number.", "1", "Fr"),
            Output("flooding_flow", "Gas flow at which the impeller floods at this speed.", "m**3/h", "Q_f"),
            Output("flooding_use", "Gas flow over this one.", "1", "x_f"),
            Output("flooding_speed", "Speed below which this gas flow floods the impeller.", "rpm", "N_f"),
            Output("dispersion_flow", "Greatest gas flow that is spread through the whole tank.", "m**3/h", "Q_c"),
            Output("dispersion_speed", "Speed that spreads this gas flow through the whole tank.", "rpm", "N_c"),
            Output("ungassed_power", "Power without gas.", "kW", "P_0"),
            Output("power_michel", "Power with gas after Michel and Miller.", "kW", "P_m"),
            Output("power_calderbank", "Power with gas after Calderbank.", "kW", "P_c"),
        ),
        formulas=(
            "Fl = Q_g/(N·D³), Fr = N²·D/g",
            "Q_f = 30·(D/T)^3.5·Fr·N·D³, x_f = Q_g/Q_f",
            "N_f = {Q_g·g/[30·(D/T)^3.5·D⁴]}^(1/3)",
            "Q_c = 0.2·(D/T)^0.5·Fr^0.5·N·D³",
            "N_c = {Q_g·g^0.5/[0.2·(D/T)^0.5·D^3.5]}^0.5",
            "P_0 = N_p·ρ·N³·D⁵",
            "P_m = 0.706·(P_0²·N·D³/Q_g^0.56)^0.45 ≤ P_0 (W, 1/s, m, m³/s)",
            "P_c = (1 − 12.6·Fl)·P_0 (Fl < 0.035), (0.62 − 1.85·Fl)·P_0 (above)",
        ),
        assumptions=(
            ("One disc turbine with flat blades in a tank with baffles, turbulent flow and thin liquid."),
            ("The gas enters below the impeller."),
        ),
        limitations=(
            (
                "The two power correlations differ; take both as estimates. One review calls that of Michel and "
                "Miller unsuitable for large tanks with several impellers. Size the motor for the power without "
                "gas."
            ),
            ("Propellers, pitched blades and hydrofoils flood in another way and are not covered."),
            ("For the transfer of the gas into the liquid use mechanical/S-5008."),
        ),
        sources=(
            GAS_FLOODING,
            GASSED_POWER,
        ),
        related=(
            "mechanical/S-5001",
            "mechanical/S-5008",
            "mechanical/S-5004",
        ),
        formula=_formula,
    )
)
