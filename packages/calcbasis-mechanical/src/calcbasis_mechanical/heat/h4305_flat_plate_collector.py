"""mechanical/H-4305 — flat plate solar collector."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import coefficient, own, positive, scope_error, temperature
from ._radiation import emissive_power, emissivity

CALC_ID = "mechanical/H-4305"


COLLECTOR = own(
    "Balance of energy of a flat plate collector",
    "Derived from the balances of cover, plate, fin between the tubes and liquid; no empirical constant is used.",
)


def _bisect(function, low: float, high: float) -> float:
    """Root of a rising function."""
    for _ in range(80):
        middle = (low + high) / 2.0
        if function(middle) < 0.0:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def _formula(v, ctx):
    air, area, absorbed = v["air_temperature"], v["area"], v["optical_efficiency"] * v["irradiance"]
    spacing, tube = v["tube_spacing"] / 1000.0, v["tube_diameter"] / 1000.0
    if spacing < tube or v["tube_bore"] >= v["tube_diameter"]:
        raise scope_error(CALC_ID, "the tubes overlap, or their bore is not smaller than they are.", "Check the sizes.")
    exchange = 1.0 / (1.0 / v["plate_emissivity"] + 1.0 / v["cover_emissivity"] - 1.0)
    capacity = v["mass_flow"] / 3600.0 * v["specific_heat"]

    def upward(plate, cover):
        return v["gap_coefficient"] * (plate - cover) + exchange * (emissive_power(plate) - emissive_power(cover))

    def cover_of(plate):
        def surplus(t):
            away = v["wind_coefficient"] * (t - air) + v["cover_emissivity"] * (emissive_power(t) - emissive_power(air))
            return away - upward(plate, t)

        return _bisect(surplus, min(plate, air), max(plate, air))

    def loss(plate):
        if abs(plate - air) < 0.01:
            plate = air + 0.01
        return v["back_transmittance"] + upward(plate, cover_of(plate)) / (plate - air)

    def work(plate):
        u = loss(plate)
        z = math.sqrt(u / (v["plate_conductivity"] * v["plate_thickness"] / 1000.0)) * (spacing - tube) / 2.0
        fin = math.tanh(z) / z if z > 1e-6 else 1.0
        inside = 1.0 / (math.pi * v["tube_bore"] / 1000.0 * v["liquid_coefficient"])
        factor = 1.0 / (spacing * u * (1.0 / (u * (tube + (spacing - tube) * fin)) + inside))
        removal = capacity / (area * u) * -math.expm1(-factor * area * u / capacity)
        heat = removal * area * (absorbed - u * (v["inlet_temperature"] - air))
        return u, factor, removal, heat, v["inlet_temperature"] + heat * (1.0 - removal) / (area * removal * u)

    hottest = air + 1.0
    while loss(hottest) * (hottest - air) < absorbed:
        hottest = air + 2.0 * (hottest - air)
        if hottest > 3000.0:
            raise scope_error(CALC_ID, "without flow the plate would melt.", "Check irradiance and coefficients.")
    still = _bisect(lambda t: loss(t) * (t - air) - absorbed, air, hottest)
    ends = min(air, v["inlet_temperature"]), max(still, v["inlet_temperature"])
    plate = _bisect(lambda t: t - work(t)[4], *ends)
    u, factor, removal, heat, _ = work(plate)
    outlet = v["inlet_temperature"] + heat / capacity
    if heat <= 0.0:
        ctx.warn("no_gain", "The collector loses more than it takes up: the pump should not run.")
    return {
        "useful_heat": heat,
        "efficiency": heat / (area * v["irradiance"]),
        "outlet_temperature": outlet,
        "loss_coefficient": u,
        "plate_temperature": plate,
        "cover_temperature": cover_of(plate),
        "plate_factor": factor,
        "removal_factor": removal,
        "stagnation_temperature": still,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flat plate solar collector: loss coefficient, useful heat, efficiency",
        version="1.0.0",
        summary=(
            "Loss coefficient of a flat plate collector with one glass cover, its plate and heat removal factors, "
            "the useful heat, the outlet temperature, the efficiency and the temperature it reaches without flow."
        ),
        keywords=(
            "flat plate solar collector efficiency",
            "collector heat removal factor",
            "collector overall loss coefficient",
            "solar water heater collector",
            "stagnation temperature collector",
            "collector efficiency factor",
            "平板集热器效率",
            "集热器热损失系数",
            "太阳能热水器集热量",
            "热迁移因子",
            "集热器闷晒温度",
        ),
        inputs=(
            positive("area", "Area of the absorber plate.", "m**2", "A"),
            positive("irradiance", "Solar irradiance on the collector.", "W/m**2", "I"),
            emissivity(
                "optical_efficiency",
                "Share of the sunshine that reaches and stays in the plate, transmittance of the cover times absorptance.",
                "η_o",
            ),
            temperature("air_temperature", "Air temperature.", "t_a"),
            temperature("inlet_temperature", "Temperature of the liquid at the inlet.", "t_i"),
            positive("mass_flow", "Mass flow of the liquid through the collector.", "kg/h", "m"),
            positive("specific_heat", "Specific heat of the liquid.", "J/(kg*K)", "c"),
            coefficient("wind_coefficient", "Coefficient of convection from the cover to the air.", "h_w"),
            coefficient(
                "gap_coefficient",
                "Coefficient of convection between plate and cover; see mechanical/H-3208 for closed layers.",
                "h_g",
            ),
            emissivity("plate_emissivity", "Emissivity of the plate in the infrared.", "ε_p"),
            emissivity("cover_emissivity", "Emissivity of the cover in the infrared.", "ε_c"),
            Param(
                "back_transmittance",
                "Loss coefficient of back and edges, per area of the plate.",
                unit="W/(m**2*K)",
                symbol="U_b",
                hard_min=0.0,
            ),
            positive("tube_spacing", "Distance between the axes of the tubes.", "mm", "W"),
            positive("tube_diameter", "Outer diameter of the tubes.", "mm", "D"),
            positive("tube_bore", "Inner diameter of the tubes.", "mm", "D_i"),
            positive("plate_thickness", "Thickness of the plate.", "mm", "δ"),
            positive("plate_conductivity", "Thermal conductivity of the plate.", "W/(m*K)", "k"),
            coefficient("liquid_coefficient", "Surface coefficient inside the tubes.", "h_i"),
        ),
        outputs=(
            Output("useful_heat", "Heat that the liquid takes up; negative if it loses heat.", "W", "Q"),
            Output("efficiency", "Useful heat over the sunshine on the plate.", "1", "η"),
            Output("outlet_temperature", "Temperature of the liquid at the outlet.", "degC", "t_o"),
            Output("loss_coefficient", "Loss coefficient per area of the plate.", "W/(m**2*K)", "U"),
            Output("plate_temperature", "Mean temperature of the plate.", "degC", "t_p"),
            Output("cover_temperature", "Temperature of the cover.", "degC", "t_c"),
            Output("plate_factor", "Useful heat over that of a plate at the temperature of the liquid.", "1", "F_p"),
            Output("removal_factor", "Useful heat over that of a plate at the inlet temperature.", "1", "F_R"),
            Output("stagnation_temperature", "Temperature of the plate without flow.", "degC", "t_s"),
        ),
        formulas=(
            "Q = F_R·A·[η_o·I − U·(t_i − t_a)], η = Q/(A·I), t_o = t_i + Q/(m·c)",
            "F_R = m·c/(A·U)·[1 − exp(−F_p·A·U/(m·c))]",
            "F_p = 1/{W·U·[1/(U·(D + (W − D)·F)) + 1/(π·D_i·h_i)]}",
            "F = tanh(z)/z, z = (U/(k·δ))^0.5·(W − D)/2",
            "U = U_b + q_t/(t_p − t_a), t_p = t_i + Q·(1 − F_R)/(A·F_R·U)",
            "q_t = h_g·(t_p − t_c) + σ·(T_p⁴ − T_c⁴)/(1/ε_p + 1/ε_c − 1)",
            "q_t = h_w·(t_c − t_a) + ε_c·σ·(T_c⁴ − T_a⁴)",
            "η_o·I = U(t_s)·(t_s − t_a)",
        ),
        assumptions=(
            "Steady state; the loss coefficient is that at the mean temperature of the plate.",
            "The sky has the temperature of the air, and back and edges lose heat to the same air.",
            (
                "The tubes lie side by side on or under the plate, joined to it without resistance, and share the "
                "flow evenly."
            ),
        ),
        limitations=(
            "A clear sky is colder than the air and raises the loss, see mechanical/H-4304.",
            "The glass is taken to take up no sunshine; it lets no infrared radiation through.",
            "For the design of a real collector use the curve of its test report.",
        ),
        sources=(COLLECTOR,),
        related=(
            "mechanical/H-4303",
            "mechanical/H-4304",
            "mechanical/H-1301",
            "mechanical/D-4308",
        ),
        formula=_formula,
    )
)
