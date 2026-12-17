"""mechanical/V-9608 — surface load (watt density) and sheath temperature of electric immersion heaters."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9608"

BASIS = Source(
    title="Surface load of sheathed electric heating elements (heat balance; Newton's law of cooling)",
    license_status="public_domain_theory",
    note="The surface load is the power divided by the heated sheath area, q = P/(n·π·d·L). In steady state the "
    "sheath runs above the fluid by q/h. Heater makers publish allowable surface loads per fluid (low for "
    "viscous oils and heat-sensitive products, high for clean water) and sheath temperature limits; those "
    "tables differ between makers and are not reproduced here, so the allowable load is an input.",
)


def _formula(v, ctx):
    area = v["element_count"] * math.pi * (v["element_diameter"] / 1000.0) * v["heated_length"]
    load = v["power"] * 1000.0 / area
    out = {"surface_load": load, "heated_area": area}
    allowable = v["allowable_surface_load"]
    if allowable is not None:
        out["load_ratio"] = load / allowable
        out["required_heated_length"] = v["heated_length"] * load / allowable
        if load > allowable * (1.0 + 1.0e-9):
            ctx.warn(
                "surface_load_too_high",
                f"The surface load {load / 1000:.1f} kW/m² is above the allowable {allowable / 1000:.1f} kW/m².",
            )
    h, fluid = v["film_coefficient"], v["fluid_temperature"]
    if (h is None) != (fluid is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the sheath temperature needs the film coefficient and the fluid temperature together.",
            hint="Give both, or leave both out.",
        )
    if h is not None:
        rise = load / h
        sheath = fluid + rise
        out["sheath_temperature_rise"] = rise
        out["sheath_temperature"] = sheath
        limit = v["sheath_temperature_limit"]
        if limit is not None and sheath > limit + 1.0e-9:
            ctx.warn(
                "sheath_too_hot",
                f"The sheath reaches {sheath:.0f} °C, above the limit of {limit:.0f} °C.",
            )
    return out


def _positive(name: str, text: str, unit: str, symbol: str, **kw) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Electric immersion heater surface load and sheath temperature",
        version="1.0.0",
        summary=(
            "Surface load (watt density) of electric heating elements from power and heated sheath area, the "
            "heated length needed for an allowable load, and the sheath temperature from the film coefficient."
        ),
        keywords=(
            "electric heater",
            "watt density",
            "surface load",
            "immersion heater",
            "sheath temperature",
            "电加热器",
            "表面负荷",
            "电热管",
        ),
        inputs=(
            _positive("power", "Heater power.", "kW", "P"),
            Param(
                "element_count", "Number of element legs in the fluid.", unit="1", symbol="n", whole=True, hard_min=1.0
            ),
            _positive("element_diameter", "Sheath outside diameter.", "mm", "d"),
            _positive("heated_length", "Heated length of each leg.", "m", "L"),
            _positive(
                "allowable_surface_load",
                "Allowable surface load for the fluid, from the heater maker (optional).",
                "W/m**2",
                "q_a",
                required=False,
            ),
            _positive(
                "film_coefficient",
                "Heat transfer coefficient from sheath to fluid (optional).",
                "W/(m**2*K)",
                "h",
                required=False,
            ),
            Param("fluid_temperature", "Bulk fluid temperature (optional).", unit="degC", symbol="T_f", required=False),
            Param(
                "sheath_temperature_limit",
                "Highest sheath or film temperature allowed (optional).",
                unit="degC",
                symbol="T_lim",
                required=False,
            ),
        ),
        outputs=(
            Output("surface_load", "Surface load of the sheath.", "W/m**2", "q"),
            Output("sheath_temperature", "Sheath surface temperature.", "degC", "T_s"),
            Output("load_ratio", "Surface load over the allowable.", "1", "q/q_a"),
            Output("required_heated_length", "Heated length per leg for the allowable load.", "m", "L_req"),
            Output("heated_area", "Heated sheath area.", "m**2", "A"),
            Output("sheath_temperature_rise", "Sheath above the fluid.", "delta_degC", "ΔT_s"),
        ),
        formulas=(
            "A = n·π·d·L, q = P/A",
            "L_req = L·q/q_a",
            "T_s = T_f + q/h",
        ),
        assumptions=(
            "The whole heated length is immersed and the load is uniform over the sheath.",
            "Steady state; the film coefficient is that of the fluid at the sheath (V-9016 for natural "
            "convection, V-9203 for crossflow).",
        ),
        limitations=(
            "Allowable loads and sheath limits are maker and fluid specific; coking, scaling and boiling at the "
            "sheath set them, not this heat balance.",
            "Radiation and the internal temperature of the element are not calculated.",
        ),
        sources=(BASIS,),
        related=("mechanical/V-9016", "mechanical/V-9203", "mechanical/V-9602"),
        formula=_formula,
    )
)
