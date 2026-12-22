"""mechanical/F-7206 — cooler in its own circuit."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._heat import HAWE_OIL, HEAT_CAPACITY, HEAT_DENSITY
from ._oil import positive

CALC_ID = "mechanical/F-7206"

LOOP = Source(
    title="CalcBasis derivation: heat balance of a tank with a cooler in its own circuit",
    license_status="own_derivation",
    note="In the steady state the cooler takes the heat of the system. Its rating is the power per kelvin between the oil "
    "that enters and the air or water that enters.",
)


def _temperature(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit="degC", symbol=symbol, hard_min=-60.0, hard_max=200.0, **kwargs)


def _formula(v, ctx):
    heat, rating, medium = v["heat"], v["cooler_rating"], v["medium_temperature"]
    carried = v["density"] * v["specific_heat"] * v["loop_flow"] / 6e7  # kW/K
    if rating > carried:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the oil flow carries only {carried:.4g} kW per kelvin, so no cooler can take away "
            f"{rating:.4g} kW per kelvin from it. No result is returned.",
            hint="Read the rating of the cooler at this oil flow, or raise the flow.",
        )
    oil = medium + heat / rating
    drop = heat / carried
    out = {
        "oil_temperature": oil,
        "cooler_drop": drop,
        "return_temperature": oil - drop,
        "cooler_effectiveness": rating / carried,
    }
    if v["oil_volume"] is not None:
        out["tank_changes"] = 60.0 * v["loop_flow"] / v["oil_volume"]
    limit = v["maximum_temperature"]
    if limit is not None:
        if limit <= medium:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: oil cannot be cooled below the medium that cools it. No result is returned.",
                hint="Raise the oil temperature, or use colder water.",
            )
        out["rating_needed"] = heat / (limit - medium)
        out["smallest_flow"] = out["rating_needed"] * 6e7 / (v["density"] * v["specific_heat"])
        if oil > limit:
            ctx.warn("oil_too_hot", f"The oil settles at {oil:.4g} °C, above the {limit:.4g} °C allowed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Offline cooling loop: oil temperature, cooler rating and loop flow",
        version="1.0.0",
        summary=(
            "Temperature at which the oil settles with an air or water cooler in its own pump circuit, the "
            "temperature drop in the cooler, and the rating in kW per kelvin and the smallest loop flow an "
            "allowed temperature needs."
        ),
        keywords=(
            "offline cooler",
            "kidney loop cooling",
            "air oil cooler rating",
            "kW per kelvin cooler",
            "cooler selection hydraulic",
            "离线冷却",
            "旁路冷却回路",
            "风冷却器选型",
            "比冷却功率",
            "独立冷却循环",
        ),
        inputs=(
            positive("heat", "Heat the cooler has to take away, see mechanical/F-7101 and F-7105.", "kW", "P_H"),
            positive(
                "cooler_rating",
                "Cooling power of the cooler per kelvin between incoming oil and incoming air or "
                "water, at this oil flow, from its data sheet.",
                "kW/K",
                "k_C",
            ),
            positive("loop_flow", "Oil flow through the cooler.", "L/min", "Q"),
            _temperature("medium_temperature", "Temperature of the air or water that enters the cooler.", "T_a"),
            _temperature("maximum_temperature", "Oil temperature allowed in the tank.", "T_max", required=False),
            positive("oil_volume", "Oil in the tank.", "L", "V", required=False),
            HEAT_DENSITY,
            HEAT_CAPACITY,
        ),
        outputs=(
            Output("oil_temperature", "Temperature of the oil in the tank when it has settled.", "degC", "T_1"),
            Output("cooler_drop", "Temperature drop of the oil in the cooler.", "delta_degC", "ΔT_C"),
            Output("return_temperature", "Temperature of the oil that comes back.", "degC", "T_2"),
            Output("rating_needed", "Cooler rating for the allowed temperature.", "kW/K", "k_n"),
            Output("smallest_flow", "Loop flow below which no cooler could do it.", "L/min", "Q_min"),
            Output("cooler_effectiveness", "Share of the possible heat the cooler takes out.", "1", "ε"),
            Output("tank_changes", "How often the oil passes the cooler.", "1/h", "z_h"),
        ),
        formulas=(
            "T_1 = T_a + P_H/k_C",
            "ΔT_C = P_H/(ρ·c·Q), T_2 = T_1 − ΔT_C",
            "ε = k_C/(ρ·c·Q)",
            "k_n = P_H/(T_max − T_a), Q_min = k_n/(ρ·c)",
            "z_h = Q/V",
        ),
        assumptions=(
            ("Steady state, and the oil in the tank is well mixed."),
            ("The tank itself gives off no heat, which is on the safe side."),
        ),
        limitations=(
            ("The rating depends on the oil flow and on the viscosity: read it at your flow."),
            ("Dirt on an air cooler lowers its rating; leave a reserve."),
        ),
        sources=(
            LOOP,
            HAWE_OIL,
        ),
        related=(
            "mechanical/F-7105",
            "mechanical/F-7101",
            "mechanical/F-1310",
            "mechanical/F-7207",
        ),
        formula=_formula,
    )
)
