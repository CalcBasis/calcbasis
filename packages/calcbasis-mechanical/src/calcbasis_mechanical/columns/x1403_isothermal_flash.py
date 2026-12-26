"""mechanical/X-1403 — flash of a mixture at a pressure and temperature."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._antoine import ANTOINE, BASIS, constants
from ._common import fraction, own, positive, temperature
from ._flash import boiling_range, components, split

CALC_ID = "mechanical/X-1403"


FLASH = own(
    "Equilibrium flash",
    "Derived from the balance of each component and equal partial pressures over both phases (the equation is known "
    "as that of Rachford and Rice).",
)


def _formula(v, ctx):
    parts = components(CALC_ID, v)
    share, liquid, vapor = split(parts, v["temperature"], v["pressure"])
    bubble, dew = boiling_range(parts, v["pressure"])
    out = {"vapor_share": share, "bubble_temperature": bubble, "dew_temperature": dew}
    if v["feed"] is not None:
        out.update(vapor_flow=share * v["feed"], liquid_flow=(1.0 - share) * v["feed"])
    if share < 1.0:
        out.update({f"liquid_{i}": x for i, x in enumerate(liquid, 1)})
    if share > 0.0:
        out.update({f"vapor_{i}": y for i, y in enumerate(vapor, 1)})
    if share in (0.0, 1.0):
        ctx.warn("one_phase", f"The mixture is all {'vapour' if share else 'liquid'} at this temperature.")
    if v["pressure"] > 1000.0:
        ctx.warn("high_pressure", "Above about 10 bar the vapour is no ideal gas: use an equation of state.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flash of a mixture at a given temperature and pressure: vapour share and both phases",
        version="1.0.0",
        summary=(
            "Share of a mixture of up to eight components that is vapour at a temperature and pressure, with the "
            "composition of vapour and liquid in equilibrium and the two flows."
        ),
        keywords=(
            "Rachford-Rice equation",
            "isothermal flash calculation",
            "vapour fraction of a mixture",
            "two phase equilibrium separator",
            "partial condensation of a vapour mixture",
            "flash drum composition",
            "partial vaporization",
            "等温闪蒸",
            "闪蒸计算",
            "气化率",
            "平衡闪蒸",
            "部分冷凝",
            "汽液两相组成",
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
                ),
            ),
            *BASIS,
            temperature("temperature", "Temperature of both phases.", "t"),
            positive("pressure", "Absolute pressure of both phases.", "kPa", "P"),
            positive("feed", "Flow of the mixture.", "kmol/h", "F", required=False),
        ),
        outputs=(
            Output("vapor_share", "Share of the moles that is vapour.", "1", "ψ"),
            Output("bubble_temperature", "Bubble point of the mixture at this pressure.", "degC", "t_b"),
            Output("dew_temperature", "Dew point of the mixture at this pressure.", "degC", "t_d"),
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
            "V = ψ·F, L = F − V",
            "bubble point: Σ z_i·K_i(t_b) = 1; dew point: Σ z_i/K_i(t_d) = 1",
        ),
        assumptions=(
            "Vapour and liquid leave in equilibrium: enough time and mixing, no droplets carried over.",
            "The vapour is an ideal gas: pressures up to a few bar.",
            "The activity coefficients are constants that you give; without them the liquid is ideal.",
        ),
        limitations=(
            "A gas above its critical temperature has no vapour pressure; the equation then only extrapolates.",
            "Two liquid phases, such as water and oil, are not covered.",
            (
                "The heat to reach this temperature is not calculated; for a pressure let down without heat take "
                "mechanical/X-1404."
            ),
        ),
        sources=(
            FLASH,
            ANTOINE,
        ),
        related=(
            "mechanical/X-1401",
            "mechanical/X-1404",
            "mechanical/X-1410",
            "mechanical/S-2303",
        ),
        formula=_formula,
    )
)
