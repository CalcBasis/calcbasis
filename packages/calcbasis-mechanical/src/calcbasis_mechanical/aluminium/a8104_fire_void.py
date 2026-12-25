"""mechanical/A-8104 — members behind heat screens (EN 1999-1-2)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..steel.g8401_en_fire_temperature_curves import check_steps, heat_flux
from ._en1999 import bad, load, outside, positive
from ._en1999_fire import CRITICAL, DENSITY, EN_FIRE_NOTE, LAST, START, en1999_fire, interpolate, specific_heat

CALC_ID = "mechanical/A-8104"


def _formula(v, ctx):
    history = [(row["time"] * 60.0, row["void_temperature"]) for row in v["history"]]
    if any(b[0] <= a[0] for a, b in zip(history, history[1:], strict=False)):
        raise bad("The times do not rise from row to row.", "Sort the rows by time and remove double times.")
    times, gases = [p[0] for p in history], [p[1] for p in history]

    def gas(now):
        return gases[0] if now <= times[0] else interpolate(now, times, gases)

    factor = max(10.0, v["section_factor"])
    metal, now, critical = v["initial_temperature"], 0.0, v["critical_temperature"]
    reached, peak, peak_time = (0.0 if metal >= critical else None), metal, 0.0
    check_steps(times[-1], v["time_step"])
    while now < times[-1] - 1.0e-9:
        step = min(v["time_step"], times[-1] - now)
        flux = sum(heat_flux(v["convection"], gas(now), metal, v["emissivity"], 1.0))
        later = metal + v["shadow_factor"] * factor / DENSITY / specific_heat(metal) * flux * step
        if later > LAST:
            raise outside(
                CALC_ID,
                f"The metal passes 500 °C after {now / 60.0:.1f} min, where the material data end.",
                "Use a better heat screen or a shorter time.",
            )
        if reached is None and later >= critical:
            reached = (now + step * (critical - metal) / (later - metal)) / 60.0
        metal, now = later, now + step
        if metal > peak:
            peak, peak_time = metal, now / 60.0
    out = {
        "peak_temperature": peak,
        "peak_time": peak_time,
        "metal_temperature": metal,
        "void_temperature_end": gases[-1],
    }
    if reached is None:
        ctx.warn("not_reached", f"The metal stays below {critical:g} °C.")
    else:
        out["time_to_critical"] = reached
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium members behind a ceiling or heat screen in fire (EN 1999-1-2)",
        version="1.0.1",
        summary=(
            "Temperature of an aluminium member in the void behind a heat screen, step by step from the "
            "measured temperature in the void, by Eurocode 9 part 1-2."
        ),
        keywords=(
            "aluminium member above suspended ceiling fire",
            "heat screen void temperature aluminum",
            "EN 1999-1-2 4.2.3.3 protected by heat screens",
            "铝合金 防火吊顶 空腔 升温",
            "EN 1999-1-2 隔热屏 构件温度",
        ),
        inputs=(
            Param(
                "history",
                (
                    "Temperature of the gas in the void over time, from a test of the screen. Before the first row "
                    "the first value holds."
                ),
                kind="table",
                symbol="i",
                min_rows=2,
                max_rows=60,
                fields=(
                    load("time", "Time from the start of the fire.", "min", "t_i"),
                    Param(
                        "void_temperature",
                        "Gas temperature in the void.",
                        unit="degC",
                        symbol="θ_v",
                        hard_min=-50.0,
                        hard_max=1300.0,
                    ),
                ),
            ),
            positive("section_factor", "Heated surface over volume of the member (A-8103).", "1/m", "A_m/V"),
            positive(
                "convection",
                "Coefficient of heat transfer by convection, from the test or EN 1991-1-2.",
                "W/(m**2*K)",
                "α_c",
                hard_max=100.0,
                default=25.0,
                default_reason=(
                    "Value of EN 1991-1-2 for the standard fire; the air in a void moves less, so this is safe."
                ),
            ),
            positive(
                "emissivity",
                ("Emissivity of the surface: 0.3 for clean bare metal, 0.7 if painted or covered with soot."),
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
                default_reason="No shadow effect, the safe choice.",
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
            Output("peak_temperature", "Highest temperature of the metal.", "degC", "θ_max"),
            Output("time_to_critical", "Time to the critical temperature.", "min", "t_cr"),
            Output("peak_time", "Time of the highest temperature.", "min", "t_max"),
            Output("metal_temperature", "Temperature of the metal at the end.", "degC", "θ_al"),
            Output("void_temperature_end", "Gas temperature in the void at the end.", "degC", "θ_e", intermediate=True),
        ),
        formulas=(
            "θ_v: straight lines between the rows of the table",
            "Δθ_al = k_sh·(A_m/V)·h_net·Δt/(c_al·ρ_al), A_m/V ≥ 10 per metre, Δt ≤ 5 s",
            "h_net = α_c·(θ_v − θ_al) + ε_m·σ·((θ_v + 273)⁴ − (θ_al + 273)⁴)",
            "c_al = 0.41·θ_al + 903 J/(kg·K), ρ_al = 2700 kg/m³",
        ),
        assumptions=(
            "The metal has the same temperature everywhere in the section.",
            "The gas and the surfaces in the void have the same temperature.",
        ),
        limitations=(
            EN_FIRE_NOTE,
            ("The screen must stay in place for the whole time. Its properties come from tests to EN 13381-1 or -2."),
            ("If the member is also insulated, use the void temperature with the method of mechanical/A-8102 instead."),
        ),
        sources=(en1999_fire("4.2.3.3 and 4.2.3.1", "Members in a void behind heat screens."),),
        related=(
            "mechanical/A-8101",
            "mechanical/A-8102",
            "mechanical/A-8103",
        ),
        formula=_formula,
    )
)
