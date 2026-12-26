"""mechanical/X-1404 — flash of a hot liquid mixture when its pressure falls."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._antoine import ANTOINE, BASIS, constants
from ._common import bisect, fraction, own, positive, scope_error, temperature
from ._flash import boiling_range, bubble_pressure, components, split

CALC_ID = "mechanical/X-1404"


FLASH = own(
    "Equilibrium flash",
    "Derived from the balance of each component and equal partial pressures over both phases (the equation is known "
    "as that of Rachford and Rice) and from the balance of enthalpy over the valve.",
)


def _formula(v, ctx):
    parts, hot, pressure = components(CALC_ID, v), v["feed_temperature"], v["pressure"]
    capacity = sum(z * row["heat_capacity"] for (z, _, _), row in zip(parts, v["components"], strict=True)) / 1000.0
    latent = [row["heat_of_vaporization"] for row in v["components"]]

    def surplus(t):
        share, _, vapor = split(parts, t, pressure)
        return share * sum(y * h for y, h in zip(vapor, latent, strict=True)) - capacity * (hot - t)

    ahead = bubble_pressure(parts, hot)
    bubble, dew = boiling_range(parts, pressure)
    if hot <= bubble:
        ctx.warn("no_vapor", "The feed is colder than its bubble point at this pressure: nothing evaporates.")
        t = hot
    else:
        if surplus(min(hot, dew - 1e-9 * abs(dew))) < 0.0:
            raise scope_error(CALC_ID, "all of the liquid evaporates.", "Check the feed temperature and the pressure.")
        t = bisect(surplus, bubble, min(hot, dew), 80)
    share, liquid, vapor = split(parts, t, pressure)
    out = {"temperature": t, "vapor_share": share, "cooling": hot - t, "feed_pressure": ahead}
    if v["feed"] is not None:
        out.update(vapor_flow=share * v["feed"], liquid_flow=(1.0 - share) * v["feed"])
    out.update({f"liquid_{i}": x for i, x in enumerate(liquid, 1)})
    if share > 0.0:
        out.update({f"vapor_{i}": y for i, y in enumerate(vapor, 1)})
    if ahead > 1000.0:
        ctx.warn("high_pressure", "Above about 10 bar the vapour is no ideal gas: use an equation of state.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flash of a hot liquid mixture into a lower pressure without heat",
        version="1.0.0",
        summary=(
            "Temperature behind a valve and the share that turns to vapour when a hot liquid mixture is let down "
            "to a lower pressure, with the composition of vapour and liquid."
        ),
        keywords=(
            "adiabatic flash calculation",
            "flash across a valve mixture",
            "pressure let-down of a hot liquid",
            "temperature after flashing",
            "flash evaporation of solvent mixture",
            "isenthalpic flash",
            "绝热闪蒸",
            "减压闪蒸",
            "节流闪蒸",
            "闪蒸温度",
            "闪蒸后气化率",
            "等焓闪蒸",
        ),
        inputs=(
            Param(
                "components",
                "The components of the mixture.",
                kind="table",
                min_rows=2,
                max_rows=8,
                fields=(
                    fraction("fraction", "Mole fraction in the feed.", "z_i"),
                    *constants(),
                    positive(
                        "activity_coefficient",
                        "Activity coefficient in the liquid.",
                        "1",
                        "γ_i",
                        default=1.0,
                        default_reason="ideal liquid (Raoult)",
                    ),
                    positive(
                        "heat_of_vaporization",
                        "Molar heat of vaporization near the final temperature.",
                        "kJ/mol",
                        "H_i",
                    ),
                    positive("heat_capacity", "Molar heat capacity of the liquid.", "J/(mol*K)", "c_i"),
                ),
            ),
            *BASIS,
            temperature("feed_temperature", "Temperature of the liquid ahead of the valve.", "t_F"),
            positive("pressure", "Absolute pressure behind the valve.", "kPa", "P"),
            positive("feed", "Flow of the mixture.", "kmol/h", "F", required=False),
        ),
        outputs=(
            Output("temperature", "Temperature of both phases behind the valve.", "degC", "t"),
            Output("vapor_share", "Share of the moles that turns to vapour.", "1", "ψ"),
            Output("cooling", "Fall of the temperature.", "K", "Δt"),
            Output("feed_pressure", "Pressure above which the feed stays liquid ahead of the valve.", "kPa", "P_F"),
            Output("vapor_flow", "Flow of vapour.", "kmol/h", "V"),
            Output("liquid_flow", "Flow of liquid.", "kmol/h", "L"),
            *(
                Output(f"vapor_{i}", f"Mole fraction of component {i} in the vapour.", "1", f"y_{i}")
                for i in range(1, 9)
            ),
            *(
                Output(f"liquid_{i}", f"Mole fraction of component {i} in the liquid.", "1", f"x_{i}")
                for i in range(1, 9)
            ),
        ),
        formulas=(
            "log p_i = A_i − B_i/(T + C_i), K_i = γ_i·p_i/P",
            "Σ z_i·(K_i − 1)/[1 + ψ·(K_i − 1)] = 0",
            "x_i = z_i/[1 + ψ·(K_i − 1)], y_i = K_i·x_i",
            "Σ z_i·c_i·(t_F − t) = ψ·Σ y_i·H_i, solved for t",
            "Δt = t_F − t, P_F = Σ z_i·γ_i·p_i(t_F)",
            "V = ψ·F, L = F − V",
        ),
        assumptions=(
            "No heat is lost and no work done; the liquid cools to t first and part of it then evaporates at t.",
            "Heats of vaporization and heat capacities are constants, and mixing gives no heat.",
            "The vapour is an ideal gas, both phases leave in equilibrium.",
        ),
        limitations=(
            "The feed has to be liquid ahead of the valve: compare its pressure with P_F.",
            "For water alone take mechanical/P-415.",
            "A gas above its critical temperature has no vapour pressure; the equation then only extrapolates.",
        ),
        sources=(
            FLASH,
            ANTOINE,
        ),
        related=(
            "mechanical/X-1403",
            "mechanical/X-1401",
            "mechanical/S-2303",
            "mechanical/P-415",
        ),
        formula=_formula,
    )
)
