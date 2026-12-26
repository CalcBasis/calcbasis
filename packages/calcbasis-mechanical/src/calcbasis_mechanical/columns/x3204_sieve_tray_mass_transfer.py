"""mechanical/X-3204 — mass transfer on a sieve tray (Chan and Fair)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import inner_fraction, positive, scope_error, value_error
from ._froth import BENNETT_NOTE, froth_density, handbook

CALC_ID = "mechanical/X-3204"


CHAN_FAIR = handbook(
    "Equations 15.3 to 15.13 with their units: coefficients of H. Chan and J. R. Fair (1984). " + BENNETT_NOTE
)


def _formula(v, ctx):
    if v["liquid_density"] <= v["vapor_density"]:
        raise value_error(CALC_ID, "the liquid must be denser than the vapour.", "Check the densities.")
    speed, near = v["vapor_velocity"], v["flooding_approach"]
    density = froth_density(speed, v["vapor_density"], v["liquid_density"])[1]
    if density < 0.01:
        raise scope_error(CALC_ID, "at this vapour velocity no froth stays on the tray.", "Take more active area.")
    height, ratio = v["clear_liquid"] / 1000.0, v["slope_ratio"]
    vapor_time = (1.0 - density) * height / (density * speed)
    liquid_time = v["active_area"] * height / (v["liquid_flow"] / 3600.0)
    vapor = 1030.0 * math.sqrt(v["vapor_diffusivity"]) * (near - 0.842 * near**2) / math.sqrt(100.0 * height)
    liquid = 78.8 * math.sqrt(v["liquid_diffusivity"]) * (speed * math.sqrt(v["vapor_density"]) + 0.425)
    up, down = vapor * vapor_time, liquid * liquid_time
    units = 1.0 / (1.0 / up + ratio / down)
    point = -math.expm1(-units)
    # The logarithms fade out together as the lines become parallel
    same = abs(ratio - 1.0) < 1e-9
    if near > 0.95 or near < 0.3:
        ctx.warn(
            "unusual_load",
            "Trays usually run at 30 to 95 % of flooding; weeping and entrainment lower the efficiency outside.",
        )
    return {
        "point_efficiency": 100.0 * point,
        "mixed_efficiency": 100.0 * (point if same else math.log1p(point * (ratio - 1.0)) / math.log(ratio)),
        "overall_units": units,
        "vapor_units": up,
        "liquid_units": down,
        "vapor_coefficient": vapor,
        "liquid_coefficient": liquid,
        "vapor_time": vapor_time,
        "liquid_time": liquid_time,
        "liquid_resistance": 100.0 * ratio / down * units,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mass transfer on a sieve tray: transfer units and point efficiency (Chan and Fair)",
        version="1.0.0",
        summary=(
            "Volumetric mass transfer coefficients of vapour and liquid on a sieve tray, their transfer units and "
            "the point efficiency, from the flows, the diffusivities and the approach to flooding."
        ),
        keywords=(
            "Chan Fair correlation",
            "sieve tray mass transfer coefficient",
            "point efficiency prediction",
            "transfer units on a tray",
            "tray efficiency from diffusivity",
            "筛板 传质系数",
            "Chan-Fair 关联",
            "点效率 预测",
            "塔板 传质单元数",
            "塔板效率 扩散系数",
        ),
        inputs=(
            positive("vapor_velocity", "Vapour velocity in the active area.", "m/s", "u_a"),
            inner_fraction("flooding_approach", "Vapour velocity over the flooding velocity.", "f_s"),
            positive("vapor_density", "Density of the vapour on the tray.", "kg/m**3", "ρ_v"),
            positive("liquid_density", "Density of the liquid on the tray.", "kg/m**3", "ρ_l"),
            positive("liquid_flow", "Liquid flow over the tray.", "m**3/h", "Q_l"),
            positive("active_area", "Active area of the tray.", "m**2", "A_a"),
            positive(
                "clear_liquid",
                "Height of clear liquid on the tray, for example from mechanical/X-3103.",
                "mm",
                "h_L",
                hard_max=1000.0,
            ),
            positive("vapor_diffusivity", "Diffusivity in the vapour.", "cm**2/s", "D_v", hard_max=100.0),
            positive("liquid_diffusivity", "Diffusivity in the liquid.", "cm**2/s", "D_l", hard_max=1.0),
            positive("slope_ratio", "Slope of the equilibrium line over that of the operating line, m·V/L.", "1", "λ"),
        ),
        outputs=(
            Output("point_efficiency", "Point efficiency of the vapour.", "%", "E_p"),
            Output("mixed_efficiency", "Overall efficiency of a column of such trays with mixed liquid.", "%", "E_o"),
            Output("overall_units", "Transfer units, both phases together.", "1", "N_OG"),
            Output("vapor_units", "Transfer units of the vapour.", "1", "N_G"),
            Output("liquid_units", "Transfer units of the liquid.", "1", "N_L"),
            Output("vapor_coefficient", "Volumetric coefficient of the vapour.", "1/s", "k_G"),
            Output("liquid_coefficient", "Volumetric coefficient of the liquid.", "1/s", "k_L"),
            Output("vapor_time", "Time of the vapour in the froth.", "s", "t_V"),
            Output("liquid_time", "Time of the liquid on the tray.", "s", "t_L"),
            Output("liquid_resistance", "Share of the liquid in the resistance.", "%", "r_L"),
        ),
        formulas=(
            "φ_e = exp[−4.257·K_s^0.91], K_s = u_a·√[ρ_v/(ρ_l − ρ_v)] in ft/s",
            "t_V = (1 − φ_e)·h_L/(φ_e·u_a), t_L = A_a·h_L/Q_l",
            "k_G = 1030·√D_v·(f_s − 0.842·f_s²)/√h_L, h_L in cm",
            "k_L = 78.8·√D_l·(F_s + 0.425), F_s = u_a·√ρ_v",
            "N_G = k_G·t_V, N_L = k_L·t_L, 1/N_OG = 1/N_G + λ/N_L",
            "E_p = 100·[1 − exp(−N_OG)]",
            "E_o = 100·ln[1 + E_p/100·(λ − 1)]/ln λ",
            "r_L = 100·λ/N_L·N_OG",
        ),
        assumptions=(
            (
                "Sieve tray in the froth regime; both coefficients hold for the volume of froth and of liquid as in "
                "the source."
            ),
            "With mixed liquid the efficiency of the tray equals the point efficiency.",
        ),
        limitations=(
            (
                "On wide trays the liquid is not mixed and the tray does better than the point efficiency: continue "
                "with mechanical/X-3203."
            ),
            "The source gives no scatter. Efficiencies measured on the same mixture go first.",
        ),
        sources=(CHAN_FAIR,),
        related=(
            "mechanical/X-3203",
            "mechanical/X-3103",
            "mechanical/S-4010",
            "mechanical/X-3208",
        ),
        formula=_formula,
    )
)
