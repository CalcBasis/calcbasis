"""mechanical/S-4101 — packed column diameter from the general flooding correlation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import PACKED_FLOODING, PACKED_SLIDES, G, liquid_heavier, positive, share

CALC_ID = "mechanical/S-4101"


def _formula(v, ctx):
    rg, rl = v["gas_density"], v["liquid_density"]
    liquid_heavier(CALC_ID, rl, rg)
    gas, liquid = v["gas_flow"] / 3600.0 * rg, v["liquid_flow"] / 3600.0 * rl
    flow = liquid / gas * math.sqrt(rg / rl)
    if flow > 10.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the flow parameter is {flow:.3g}, far more liquid than the correlation is used for. "
            "No result is returned.",
            hint="Check the units of both flows.",
        )
    if flow < 0.01:
        ctx.warn("little_liquid", "The flow parameter is below 0.01; the value at 0.01 is used, as the source does.")
    log = math.log10(max(flow, 0.01))
    ordinate = 10.0 ** (-1.668 - 1.085 * log - 0.297 * log**2)
    ratio = 1000.0 / rl
    limit = math.sqrt(ordinate * G * rg * (rl - rg) / (v["packing_factor"] * ratio * v["liquid_viscosity"] ** 0.2))
    least = math.sqrt(4.0 * gas / (math.pi * v["flooding_share"] * limit))
    d = least if v["column_diameter"] is None else v["column_diameter"]
    area = math.pi / 4.0 * d**2
    share_now = gas / area / limit
    if share_now >= 1.0:
        ctx.warn("floods", "The column floods at this diameter.")
    elif share_now > 0.8:
        ctx.warn("near_flooding", "Above 80 % of flooding there is no reserve; 60 to 75 % is usual.")
    return {
        "least_diameter": least,
        "diameter": d,
        "flooding_approach": share_now,
        "flooding_velocity": limit / rg,
        "gas_velocity": gas / rg / area,
        "liquid_load": v["liquid_flow"] / area,
        "flow_parameter": flow,
        "capacity_ordinate": ordinate,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Packed column diameter from the general flooding correlation",
        version="1.0.0",
        summary=(
            "Diameter of a column with random packing for a chosen distance to flooding, or how close to flooding "
            "a column you have runs. From the packing factor and the flooding line of the generalized "
            "correlation."
        ),
        keywords=(
            "packed column flooding diameter",
            "generalized pressure drop correlation",
            "Eckert",
            "GPDC",
            "flooding line",
            "packing factor flooding",
            "scrubber tower diameter",
            "填料塔塔径",
            "埃克特通用关联图",
            "通用压降关联图",
            "泛点线",
            "泛点气速 填料因子",
        ),
        inputs=(
            positive("gas_flow", "Gas flow at the pressure and temperature in the column.", "m**3/h", "Q_g"),
            positive("gas_density", "Density of the gas in the column.", "kg/m**3", "ρ_g"),
            positive("liquid_flow", "Liquid flow.", "m**3/h", "Q_l"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l"),
            positive("liquid_viscosity", "Dynamic viscosity of the liquid (water at 20 °C: 1 mPa·s).", "mPa*s", "μ_l"),
            positive(
                "packing_factor", "Packing factor of the packing from the maker (65 1/ft = 213 1/m).", "1/m", "F_p"
            ),
            share(
                "flooding_share",
                "Gas load wanted over the gas load at flooding, usually 0.6 to 0.75.",
                "x_f",
                required=False,
                default=0.7,
                default_reason="value of the source's example",
            ),
            positive("column_diameter", "Inside diameter of a column you have.", "m", "D_g", required=False),
        ),
        outputs=(
            Output("least_diameter", "Inside diameter for the chosen distance to flooding.", "m", "D_n"),
            Output("diameter", "Inside diameter, given or needed.", "m", "D"),
            Output("flooding_approach", "Gas load over the gas load at flooding.", "1", "x_a"),
            Output("flooding_velocity", "Gas velocity in the empty column at flooding.", "m/s", "u_f"),
            Output("gas_velocity", "Gas velocity in the empty column.", "m/s", "u_g"),
            Output("liquid_load", "Liquid flow per cross-section.", "m/h", "B"),
            Output("flow_parameter", "Flow parameter of liquid and gas.", "1", "X"),
            Output("capacity_ordinate", "Ordinate of the flooding line.", "1", "Y"),
        ),
        formulas=(
            "X = [Q_l·ρ_l/(Q_g·ρ_g)]·√(ρ_g/ρ_l), at least 0.01 in Y",
            "Y = 10^[−1.668 − 1.085·lg X − 0.297·(lg X)²]",
            "u_f = √{Y·g·(ρ_l − ρ_g)/[ρ_g·F_p·(1000/ρ_l)·μ_l^0.2]}, ρ in kg/m³, μ_l in mPa·s",
            "D_n = √[4·Q_g/(π·x_f·u_f)]",
            "u_g = 4·Q_g/(π·D²), x_a = u_g/u_f, B = 4·Q_l/(π·D²)",
        ),
        assumptions=(("Counter-current flow, evenly spread liquid, no foam."),),
        limitations=(
            (
                "The line was fitted to a chart. The source gives no limits for it; its own example was "
                "reproduced at a flow parameter of 0.05."
            ),
            (
                "The first source words the density ratio as liquid to water, the second as water to liquid. The "
                "second form is used; for water both are the same."
            ),
            ("Use the packing factor of the general chart, not the dry packing factor of mechanical/S-4103."),
            (
                "Check the wetting of the packing with mechanical/S-4106: with little liquid a wider column does "
                "not help."
            ),
        ),
        sources=(
            PACKED_FLOODING,
            PACKED_SLIDES,
        ),
        related=(
            "mechanical/S-4102",
            "mechanical/S-4103",
            "mechanical/S-4106",
            "mechanical/S-4107",
        ),
        formula=_formula,
    )
)
