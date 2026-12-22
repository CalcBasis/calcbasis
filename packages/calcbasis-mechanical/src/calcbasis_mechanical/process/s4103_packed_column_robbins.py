"""mechanical/S-4103 — packed column diameter for a pressure drop after Robbins."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import EPA_ABSORBER, ROBBINS, liquid_heavier, positive

CALC_ID = "mechanical/S-4103"

LOAD = 737.33812  # kg/(s·m²) in lb/(h·ft²)
DENSITY = 0.062427961  # kg/m³ in lb/ft³
GRADIENT = 817.22083  # inch of water per foot in Pa/m


def gradient(gas: float, liquid: float, rg: float, rl: float, mu: float, factor: float) -> float:
    """Pressure gradient (Pa/m); loads in kg/(s·m²), viscosity in mPa·s, dry packing factor in 1/ft."""
    root = math.sqrt(factor / 20.0)
    lf = liquid * LOAD * 62.4 / (rl * DENSITY) * root * mu**0.1
    gf = gas * LOAD * math.sqrt(0.075 / (rg * DENSITY)) * root
    exponent = 2.7e-5 * lf
    if exponent > 30.0:
        return math.inf
    base = 7.4e-8 * gf**2 * 10.0**exponent
    return GRADIENT * (base + 0.4 * (lf / 20000.0) ** 0.1 * base**4)


def _formula(v, ctx):
    rg, rl = v["gas_density"], v["liquid_density"]
    liquid_heavier(CALC_ID, rl, rg)
    if (v["column_diameter"] is None) == (v["allowed_gradient"] is None):
        raise CalcError(
            "missing_input" if v["column_diameter"] is None else "invalid_value",
            f"{CALC_ID}: give exactly one of column_diameter and allowed_gradient.",
            hint="With the diameter you get the pressure loss, with the pressure loss per metre the diameter.",
        )
    gas, liquid = v["gas_flow"] / 3600.0 * rg, v["liquid_flow"] / 3600.0 * rl
    factor = v["packing_factor"] * 0.3048

    def loss(diameter: float) -> float:
        area = math.pi / 4.0 * diameter**2
        return gradient(gas / area, liquid / area, rg, rl, v["liquid_viscosity"], factor)

    if v["column_diameter"] is not None:
        d = v["column_diameter"]
    else:
        low, high = 1e-4, 1e3
        for _ in range(200):
            d = math.sqrt(low * high)
            if loss(d) > v["allowed_gradient"]:
                low = d
            else:
                high = d
    grad = loss(d)
    if grad > 817.0:
        ctx.warn("high_loss", "Scrubbers usually lose 400 to 800 Pa/m; check the distance to flooding.")
    if not math.isfinite(grad):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the liquid load is far beyond any packing. No result is returned.",
            hint="Raise the diameter or lower the liquid flow.",
        )
    area = math.pi / 4.0 * d**2
    return {
        "diameter": d,
        "pressure_gradient": grad,
        "pressure_drop": grad * v["packed_height"],
        "gas_velocity": gas / rg / area,
        "f_factor": gas / rg / area * math.sqrt(rg),
        "liquid_load": v["liquid_flow"] / area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Packed column diameter for a pressure drop after Robbins",
        version="1.0.0",
        summary=(
            "Diameter of a packed column or scrubber for a chosen pressure loss per metre, or the loss of a "
            "column you have. From the dry packing factor, which makers list for each packing, after Robbins."
        ),
        keywords=(
            "packed column diameter",
            "Robbins equation",
            "packing factor",
            "scrubber diameter",
            "random packing pressure drop",
            "F-factor column",
            "填料塔直径",
            "填料因子",
            "洗涤塔直径",
            "每米填料压降",
            "气相动能因子",
        ),
        inputs=(
            positive("gas_flow", "Gas flow at the pressure and temperature in the column.", "m**3/h", "Q_g"),
            positive("liquid_flow", "Liquid flow.", "m**3/h", "Q_l"),
            positive("gas_density", "Density of the gas in the column.", "kg/m**3", "ρ_g"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l"),
            positive("liquid_viscosity", "Dynamic viscosity of the liquid (water at 20 °C: 1 mPa·s).", "mPa*s", "μ_l"),
            positive("packing_factor", "Dry packing factor of the packing (24 1/ft = 78.7 1/m).", "1/m", "F_pd"),
            positive("column_diameter", "Inside diameter of a column you have.", "m", "D", required=False),
            positive("allowed_gradient", "Pressure loss allowed per metre of packing.", "Pa/m", "G_a", required=False),
            positive(
                "packed_height",
                "Height of the packing.",
                "m",
                "H",
                required=False,
                default=1.0,
                default_reason="loss per metre",
            ),
        ),
        outputs=(
            Output("diameter", "Inside diameter, given or needed.", "m", "D_u"),
            Output("pressure_gradient", "Pressure loss per metre of packing.", "Pa/m", "G_w"),
            Output("pressure_drop", "Pressure loss over the height of the packing.", "Pa", "Δp"),
            Output("gas_velocity", "Gas velocity in the empty column.", "m/s", "u_g"),
            Output("f_factor", "Gas velocity times the root of the gas density.", "kg**0.5/(m**0.5*s)", "F_s"),
            Output("liquid_load", "Liquid flow per cross-section.", "m/h", "B"),
        ),
        formulas=(
            "u_g = 4·Q_g/(π·D²), F_s = u_g·√ρ_g, B = 4·Q_l/(π·D²)",
            "G_f = G·√(0.075/ρ_g)·√(F_pd/20), gas load G in lb/(h·ft²), ρ_g in lb/ft³, F_pd in 1/ft",
            "L_f = L·(62.4/ρ_l)·√(F_pd/20)·μ_l^0.1, liquid load L in lb/(h·ft²), μ_l in mPa·s",
            "Y = 7.4e−8·G_f²·10^(2.7e−5·L_f)",
            "G_w = 817.2·[Y + 0.4·(L_f/20000)^0.1·Y⁴] Pa/m, or D from G_w = G_a",
            "Δp = G_w·H",
        ),
        assumptions=(("Counter-current flow, evenly spread liquid, no foam; gas near atmospheric pressure."),),
        limitations=(
            (
                "The correlation does not say where the column floods; check that with mechanical/S-4102 or the "
                "maker's chart."
            ),
            ("The dry packing factor is not the packing factor of the general pressure drop chart."),
            ("Usual scrubbers run at 400 to 800 Pa/m (0.5 to 1 inch of water per foot)."),
        ),
        sources=(
            ROBBINS,
            EPA_ABSORBER,
        ),
        related=(
            "mechanical/S-4102",
            "mechanical/S-4106",
            "mechanical/S-4107",
        ),
        formula=_formula,
    )
)
