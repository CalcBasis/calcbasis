"""mechanical/X-1405 — flash with a given vapour share or heat."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._antoine import ANTOINE, BASIS, constants
from ._common import bisect, fraction, inner_fraction, one_of, own, positive, scope_error, temperature
from ._flash import boiling_range, components, split

CALC_ID = "mechanical/X-1405"


FLASH = own(
    "Equilibrium flash with heat",
    "Balance of each component with equal partial pressures (equation of Rachford and Rice), and balance of enthalpy.",
)


def _formula(v, ctx):
    parts, pressure = components(CALC_ID, v), v["pressure"]
    capacity = (
        sum(z * row["liquid_heat_capacity"] for (z, _, _), row in zip(parts, v["components"], strict=True)) / 1000.0
    )
    latent = [row["heat_of_vaporization"] for row in v["components"]]
    bubble, dew = boiling_range(parts, pressure)
    cold = v["feed_temperature"]
    if cold > bubble:
        raise scope_error(
            CALC_ID,
            f"the feed is above its bubble point of {bubble:.4g} °C at this pressure.",
            "Take mechanical/X-1404 for a feed that flashes by itself.",
        )
    if dew - bubble < 1e-6:
        raise scope_error(
            CALC_ID, "the mixture boils at one temperature.", "A pure substance has no flash of this kind."
        )

    def need(t):
        share, _, vapor = split(parts, t, pressure)
        return capacity * (t - cold) + share * sum(y * h for y, h in zip(vapor, latent, strict=True))

    if one_of(CALC_ID, v, "vapor_share", "heat") == "vapor_share":
        t = bisect(lambda s: split(parts, s, pressure)[0] - v["vapor_share"], bubble, dew, 80)
    else:
        first, last = (
            capacity * (bubble - cold),
            capacity * (dew - cold) + sum(z * h for (z, _, _), h in zip(parts, latent, strict=True)),
        )
        if not first < v["heat"] < last:
            raise scope_error(
                CALC_ID,
                f"this heat does not end between liquid and vapour; that takes {first:.4g} to {last:.4g} kJ/mol.",
                "Below it the feed stays liquid, above it everything evaporates.",
            )
        t = bisect(lambda s: need(s) - v["heat"], bubble, dew, 80)
    share, liquid, vapor = split(parts, t, pressure)
    heat = need(t)
    out = {
        "temperature": t,
        "used_share": share,
        "used_heat": heat,
        "bubble_temperature": bubble,
        "dew_temperature": dew,
    }
    if v["feed"] is not None:
        out["duty"] = v["feed"] * heat / 3.6
    out.update({f"liquid_{i}": x for i, x in enumerate(liquid, 1)})
    out.update({f"vapor_{i}": y for i, y in enumerate(vapor, 1)})
    if pressure > 1000.0:
        ctx.warn("high_pressure", "Above about 10 bar the vapour is no ideal gas: use an equation of state.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flash of a mixture for a given vapour share or a given heat",
        version="1.0.0",
        summary=(
            "Temperature, vapour share and both compositions of a liquid mixture that is heated until a part of "
            "it evaporates, when either the share to be evaporated or the heat is given."
        ),
        keywords=(
            "flash with specified vapour fraction",
            "flash with heat duty",
            "partial evaporation of a mixture",
            "feed preheater flash",
            "partially vaporized feed",
            "给定汽化率 闪蒸",
            "给定热负荷 闪蒸",
            "部分汽化",
            "进料预热 汽化率",
            "非绝热闪蒸",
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
                    positive("liquid_heat_capacity", "Heat capacity of the liquid.", "J/(mol*K)", "c_Li"),
                    positive(
                        "heat_of_vaporization", "Heat of vaporization near the final temperature.", "kJ/mol", "h_i"
                    ),
                ),
            ),
            *BASIS,
            temperature("feed_temperature", "Temperature of the liquid feed.", "t_F"),
            positive("pressure", "Pressure of the flash.", "kPa", "P"),
            inner_fraction("vapor_share", "Share of the feed to be evaporated, in moles.", "ψ", required=False),
            positive("heat", "Heat added for each mole of feed.", "kJ/mol", "q", required=False),
            positive("feed", "Flow of the feed.", "kmol/h", "F", required=False),
        ),
        outputs=(
            Output("temperature", "Temperature of the flash.", "degC", "t"),
            Output("used_share", "Share of the feed that is vapour, in moles.", "1", "ψ_u"),
            Output("used_heat", "Heat for each mole of feed.", "kJ/mol", "q_u"),
            Output("duty", "Heat for the whole feed.", "kW", "Q"),
            Output("bubble_temperature", "Bubble point.", "degC", "t_b"),
            Output("dew_temperature", "Dew point.", "degC", "t_d"),
            Output("liquid_1", "Mole fraction of component 1 in the liquid.", "1", "x_1"),
            Output("liquid_2", "Mole fraction of component 2 in the liquid.", "1", "x_2"),
            Output("liquid_3", "Mole fraction of component 3 in the liquid.", "1", "x_3"),
            Output("liquid_4", "Mole fraction of component 4 in the liquid.", "1", "x_4"),
            Output("liquid_5", "Mole fraction of component 5 in the liquid.", "1", "x_5"),
            Output("liquid_6", "Mole fraction of component 6 in the liquid.", "1", "x_6"),
            Output("liquid_7", "Mole fraction of component 7 in the liquid.", "1", "x_7"),
            Output("liquid_8", "Mole fraction of component 8 in the liquid.", "1", "x_8"),
            Output("vapor_1", "Mole fraction of component 1 in the vapour.", "1", "y_1"),
            Output("vapor_2", "Mole fraction of component 2 in the vapour.", "1", "y_2"),
            Output("vapor_3", "Mole fraction of component 3 in the vapour.", "1", "y_3"),
            Output("vapor_4", "Mole fraction of component 4 in the vapour.", "1", "y_4"),
            Output("vapor_5", "Mole fraction of component 5 in the vapour.", "1", "y_5"),
            Output("vapor_6", "Mole fraction of component 6 in the vapour.", "1", "y_6"),
            Output("vapor_7", "Mole fraction of component 7 in the vapour.", "1", "y_7"),
            Output("vapor_8", "Mole fraction of component 8 in the vapour.", "1", "y_8"),
        ),
        formulas=(
            "K_i = γ_i·p_i(t)/P",
            "Σ z_i·(K_i − 1)/[1 + ψ·(K_i − 1)] = 0",
            "x_i = z_i/[1 + ψ·(K_i − 1)], y_i = K_i·x_i",
            "q = Σ z_i·c_Li·(t − t_F) + ψ·Σ y_i·h_i",
            "Q = F·q",
        ),
        assumptions=(
            "Liquid and vapour leave in equilibrium; the vapour is an ideal gas.",
            "The feed is a liquid; it is heated to the final temperature and then a part evaporates there.",
        ),
        limitations=(
            "For a flash without heat take mechanical/X-1404, at a known temperature mechanical/X-1403.",
            ("Heats of vaporization should belong to about the final temperature, mechanical/X-1005 converts them."),
        ),
        sources=(
            ANTOINE,
            FLASH,
        ),
        related=(
            "mechanical/X-1403",
            "mechanical/X-1404",
            "mechanical/X-1109",
            "mechanical/X-1401",
        ),
        formula=_formula,
    )
)
