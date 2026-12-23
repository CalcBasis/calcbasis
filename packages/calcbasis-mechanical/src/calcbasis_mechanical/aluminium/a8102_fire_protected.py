"""mechanical/A-8102 — temperature of insulated aluminium members in fire (EN 1999-1-2)."""

from __future__ import annotations

from math import exp

from calcbasis import Calculation, Output, Source, register

from ._en1999_fire import (
    CRITICAL,
    CURVE,
    DENSITY,
    DURATION,
    EN_FIRE_NOTE,
    START,
    en1999_fire,
    heat_up,
    load,
    positive,
    specific_heat,
)

CALC_ID = "mechanical/A-8102"


def _formula(v, ctx):
    factor, depth, conductivity = v["section_factor"], v["protection_thickness"] / 1.0e3, v["protection_conductivity"]
    stored = v["protection_specific_heat"] * v["protection_density"] * depth * factor / DENSITY

    def rise(gas, later, metal, step):
        heat = specific_heat(metal)
        phi = stored / heat
        warm = conductivity * factor * (gas - metal) * step / (depth * heat * DENSITY * (1.0 + phi / 3.0))
        return max(0.0, warm - (exp(phi / 10.0) - 1.0) * (later - gas))

    metal, gas, reached, _peak = heat_up(CALC_ID, v, rise)
    out = {
        "metal_temperature": metal,
        "gas_temperature": gas,
        "heat_ratio": stored / specific_heat(v["initial_temperature"]),
    }
    if reached is None:
        ctx.warn("not_reached", f"The metal stays below {v['critical_temperature']:g} °C.")
    else:
        out["time_to_critical"] = reached
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature of insulated aluminium members in fire (EN 1999-1-2)",
        version="1.0.0",
        summary=(
            "How hot an aluminium member behind fire protection gets in a fire, step by step by Eurocode 9 part 1-2, "
            "and the time at which it reaches a critical temperature."
        ),
        keywords=(
            "fire protection aluminium member temperature",
            "insulated aluminum beam fire",
            "aluminium fire board thickness heating",
            "有保护 铝合金构件 升温",
            "铝合金 防火保护层 温度",
        ),
        inputs=(
            CURVE,
            positive("section_factor", "Protected surface over volume of the member (A-8103).", "1/m", "A_p/V"),
            DURATION,
            positive("protection_thickness", "Thickness of the protection.", "mm", "d_p"),
            positive("protection_conductivity", "Thermal conductivity of the protection.", "W/(m*K)", "λ_p"),
            load("protection_specific_heat", "Specific heat of the protection.", "J/(kg*K)", "c_p"),
            load("protection_density", "Density of the protection.", "kg/m**3", "ρ_p"),
            CRITICAL,
            START,
            positive(
                "time_step",
                "Time step.",
                "s",
                "Δt",
                hard_max=30.0,
                default=30.0,
                default_reason="Largest step allowed by 4.2.3.2(2).",
            ),
        ),
        outputs=(
            Output("metal_temperature", "Temperature of the metal at the end.", "degC", "θ_al"),
            Output("time_to_critical", "Time to the critical temperature.", "min", "t_cr"),
            Output("gas_temperature", "Gas temperature at the end.", "degC", "θ_g"),
            Output("heat_ratio", "Heat stored in the protection over that in the metal.", "1", "φ", intermediate=True),
        ),
        formulas=(
            "Δθ_w = (λ_p/d_p)·(A_p/V)·(θ_g − θ_al)·Δt/(c_al·ρ_al·(1 + φ/3))",
            "Δθ_al = Δθ_w − (e^(φ/10) − 1)·Δθ_g ≥ 0, Δt ≤ 30 s",
            "φ = c_p·ρ_p·d_p·(A_p/V)/(c_al·ρ_al)",
            "c_al = 0.41·θ_al + 903, ρ_al = 2700 kg/m³",
        ),
        assumptions=(
            "Gas and metal temperature and the specific heat are those at the start of each step. The time to the "
            "critical temperature is interpolated inside the step.",
            "The protection stays in place for the whole time. Its data come from fire tests and do not change with "
            "the temperature.",
        ),
        limitations=(
            EN_FIRE_NOTE,
            "The material data end at 500 °C. Beyond that no result is returned; the message gives the time.",
            "Moist protection holds the temperature at 100 °C for a while. That delay is not counted.",
            "There is no European test standard for protection on aluminium. Check that the product stays on aluminium, "
            "which expands twice as much as steel.",
        ),
        sources=(
            en1999_fire("4.2.3.2, equations (4.13) and (4.14); 3.2.2; 3.3.1.2; 3.3.2", "Insulated members."),
            Source(
                title="EN 1991-1-2:2002, Eurocode 1: Actions on structures exposed to fire",
                publisher="CEN",
                license_status="method_cited",
                section="3.2",
                note="Nominal fire curves, as in mechanical/G-8401. Text not reproduced.",
            ),
        ),
        related=("mechanical/A-8103", "mechanical/A-8101", "mechanical/A-8001", "mechanical/G-8404"),
        formula=_formula,
    )
)
