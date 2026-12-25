"""mechanical/A-8101 — temperature of bare aluminium members in fire (EN 1999-1-2)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Source, register

from ..steel.g8401_en_fire_temperature_curves import ALPHA_C, heat_flux
from ._en1999_fire import (
    CRITICAL,
    CURVE,
    DENSITY,
    DURATION,
    EN_FIRE_NOTE,
    START,
    en1999_fire,
    heat_up,
    positive,
    specific_heat,
)

CALC_ID = "mechanical/A-8101"


def _formula(v, ctx):
    factor = v["section_factor"]
    if factor < 10.0:
        ctx.warn("section_factor_floor", "The section factor is below 10 per metre. The code uses 10.")
        factor = 10.0
    share = v["shadow_factor"] * factor / DENSITY

    def rise(gas, _later, metal, step):
        flux = sum(heat_flux(ALPHA_C[v["curve"]], gas, metal, v["emissivity"], v["configuration_factor"]))
        return share / specific_heat(metal) * flux * step

    metal, gas, reached, peak = heat_up(CALC_ID, v, rise)
    out = {"metal_temperature": metal, "gas_temperature": gas, "peak_temperature": peak}
    if reached is None:
        ctx.warn("not_reached", f"The metal stays below {v['critical_temperature']:g} °C.")
    else:
        out["time_to_critical"] = reached
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature of bare aluminium members in fire (EN 1999-1-2)",
        version="1.0.1",
        summary=(
            "How hot an unprotected aluminium member gets in a fire, step by step by Eurocode 9 part 1-2, and the time "
            "at which it reaches a critical temperature."
        ),
        keywords=(
            "unprotected aluminium member fire temperature",
            "aluminum heating in fire ISO 834",
            "aluminium fire resistance time without protection",
            "无保护 铝合金构件 升温",
            "铝合金 火灾 温度 步进法",
        ),
        inputs=(
            CURVE,
            positive("section_factor", "Heated surface over volume of the member (A-8103).", "1/m", "A_m/V"),
            DURATION,
            positive(
                "emissivity",
                "Emissivity of the surface: 0.3 for clean bare metal, 0.7 if painted or covered with soot.",
                "1",
                "ε_m",
                hard_max=1.0,
                default=0.7,
                default_reason="Painted or sooty surface, EN 1999-1-2, 2.2. The safe choice.",
            ),
            positive(
                "shadow_factor",
                "Factor for the shadow effect (A-8103).",
                "1",
                "k_sh",
                hard_max=1.0,
                default=1.0,
                default_reason="No shadow effect, the safe choice of 4.2.3.1.",
            ),
            positive(
                "configuration_factor",
                "Share of the radiation that reaches the member.",
                "1",
                "Φ",
                hard_max=1.0,
                default=1.0,
                default_reason="EN 1991-1-2, 3.1: 1.0 without specific data.",
            ),
            CRITICAL,
            START,
            positive(
                "time_step",
                "Time step.",
                "s",
                "Δt",
                hard_max=5.0,
                default=5.0,
                default_reason="Largest step allowed by 4.2.3.1(4).",
            ),
        ),
        outputs=(
            Output("metal_temperature", "Temperature of the metal at the end.", "degC", "θ_al"),
            Output("time_to_critical", "Time to the critical temperature.", "min", "t_cr"),
            Output("gas_temperature", "Gas temperature at the end.", "degC", "θ_g"),
            Output("peak_temperature", "Highest temperature of the metal.", "degC", "θ_max", intermediate=True),
        ),
        formulas=(
            "Δθ_al = k_sh·(A_m/V)·h_net·Δt/(c_al·ρ_al), A_m/V ≥ 10 per metre, Δt ≤ 5 s",
            "h_net = α_c·(θ_g − θ_al) + Φ·ε_m·σ_SB·((θ_g + 273)⁴ − (θ_al + 273)⁴)",
            "c_al = 0.41·θ_al + 903, ρ_al = 2700 kg/m³, σ_SB = 5.67·10⁻⁸ W/(m²·K⁴)",
            "α_c = 25 W/(m²·K), 50 for the hydrocarbon curve",
        ),
        assumptions=(
            "The metal has one temperature over the whole section.",
            "Gas temperature, heat flux and specific heat are those at the start of each step. The time to the critical "
            "temperature is interpolated inside the step.",
            "The emissivity of the fire is 1.0.",
        ),
        limitations=(
            EN_FIRE_NOTE,
            "The material data end at 500 °C. Beyond that no result is returned; the message gives the time.",
            "Members inside the fire compartment only. External members and members behind heat screens need other "
            "rules.",
        ),
        sources=(
            en1999_fire("4.2.3.1, equation (4.10); 2.2(2); 3.2.2; 3.3.1.2; 4.2.1(5)", "Step-by-step heating."),
            Source(
                title="EN 1991-1-2:2002, Eurocode 1: Actions on structures exposed to fire",
                publisher="CEN",
                license_status="method_cited",
                section="3.1 and 3.2",
                note="Net heat flux and nominal fire curves, as in mechanical/G-8401. Text not reproduced.",
            ),
        ),
        related=("mechanical/A-8103", "mechanical/A-8102", "mechanical/A-8001", "mechanical/G-8403"),
        formula=_formula,
    )
)
