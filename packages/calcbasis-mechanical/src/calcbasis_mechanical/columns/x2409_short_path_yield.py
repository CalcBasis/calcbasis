"""mechanical/X-2409 — yield of a wiped film short path still."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import R_GAS, ZERO, bisect, inner_fraction, one_of, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-2409"


FILM = own(
    "Free evaporation from a film that runs down a wall",
    "Balance of each substance along the film with the rate of evaporation after Langmuir; it can be solved in closed form.",
)


def _formula(v, ctx):
    given = one_of(CALC_ID, v, "area", "wanted_yield")
    kelvin = v["film_temperature"] + ZERO
    if kelvin <= 0.0:
        raise value_error(CALC_ID, "the temperature is absolute zero.", "Check the temperature.")
    rest = 1.0 - v["light_fraction"] - v["heavy_fraction"]
    if rest < -1e-9:
        raise value_error(CALC_ID, "the mass fractions add up to more than 1.", "Check w_1 and w_2.")
    if rest > 1e-9 and v["residue_mass"] is None:
        raise value_error(
            CALC_ID, "the molar mass of the rest is missing.", "Give M_3, or let w_1 and w_2 add up to 1."
        )

    def constant(pressure, mass):
        """mol/(m²·s)"""
        return v["evaporation_share"] * pressure / math.sqrt(2.0 * math.pi * R_GAS * kelvin * mass / 1000.0)

    feed = v["feed"] / 3.6  # g/s
    light, heavy = feed * v["light_fraction"] / v["light_mass"], feed * v["heavy_fraction"] / v["heavy_mass"]
    idle = feed * rest / v["residue_mass"] if rest > 1e-9 else 0.0
    k1, k2 = constant(v["light_pressure"], v["light_mass"]), constant(v["heavy_pressure"], v["heavy_mass"])
    if k1 <= k2:
        raise value_error(CALC_ID, "the first substance is not the one that leaves faster.", "Exchange the two.")

    def area(s):
        return -light * math.expm1(-k1 * s) / k1 - heavy * math.expm1(-k2 * s) / k2 + idle * s

    if given == "wanted_yield":
        s = -math.log1p(-v["wanted_yield"]) / k1
    else:
        high = 700.0 / k2
        if area(high) <= v["area"] * (1.0 + 1e-12):
            raise scope_error(
                CALC_ID, "all that can evaporate leaves before the end of the film.", "Take a smaller area."
            )
        s = bisect(lambda z: area(z) - v["area"], 0.0, high)
    y1, y2 = -math.expm1(-k1 * s), -math.expm1(-k2 * s)
    first, second = v["feed"] * v["light_fraction"] * y1, v["feed"] * v["heavy_fraction"] * y2
    whole, film = first + second, area(s)
    moles = light + heavy + idle
    out = {
        "film_area": film,
        "distillate": whole,
        "residue": v["feed"] - whole,
        "light_yield": 100.0 * y1,
        "heavy_yield": 100.0 * y2,
        "distillate_purity": first / whole,
        "residue_content": (v["feed"] * v["light_fraction"] - first) / (v["feed"] - whole),
        "separation_factor": k1 / k2,
        "first_flux": 3.6 * (k1 * light * v["light_mass"] + k2 * heavy * v["heavy_mass"]) / moles,
        "mean_flux": whole / film,
    }
    if whole > 0.9 * v["feed"]:
        ctx.warn("dry_wall", "More than nine tenths of the feed evaporates: the film may break and the wall run dry.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Short path distillation: distillate and purity along the wiped film",
        version="1.0.0",
        summary=(
            "What leaves a thin wiped film at a constant temperature in a high vacuum: distillate, yield and "
            "purity for a given area, or the area for a given yield, with the film growing poorer on its way "
            "down."
        ),
        keywords=(
            "short path distillation yield",
            "wiped film evaporator molecular distillation",
            "film evaporator area light component",
            "thin film distillation purity",
            "短程蒸馏 收率",
            "刮膜蒸发 短程",
            "分子蒸馏 面积",
            "刮膜式分子蒸馏 收率",
            "短程蒸馏 纯度",
        ),
        inputs=(
            positive("feed", "Feed of the still.", "kg/h", "m_F"),
            inner_fraction("light_fraction", "Mass fraction of the lighter substance in the feed.", "w_1"),
            inner_fraction(
                "heavy_fraction",
                "Mass fraction of the heavier substance that also evaporates. The rest does not evaporate.",
                "w_2",
            ),
            temperature("film_temperature", "Temperature of the film.", "t_f"),
            positive("light_pressure", "Vapour pressure of the lighter substance at this temperature.", "Pa", "p_1"),
            positive("heavy_pressure", "Vapour pressure of the heavier substance at this temperature.", "Pa", "p_2"),
            positive("light_mass", "Molar mass of the lighter substance.", "g/mol", "M_1"),
            positive("heavy_mass", "Molar mass of the heavier substance.", "g/mol", "M_2"),
            positive("residue_mass", "Molar mass of the rest that does not evaporate.", "g/mol", "M_3", required=False),
            Param(
                "evaporation_share",
                "Share of the largest rate of evaporation that is reached.",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=1.0,
                default_reason="no molecule returns to the film",
            ),
            positive("area", "Area of the film.", "m**2", "A", required=False),
            inner_fraction(
                "wanted_yield",
                "Share of the lighter substance that shall go into the distillate.",
                "Y_w",
                required=False,
            ),
        ),
        outputs=(
            Output("film_area", "Area of the film.", "m**2", "A_f"),
            Output("distillate", "Distillate.", "kg/h", "m_D"),
            Output("residue", "What runs off the wall.", "kg/h", "m_R"),
            Output("light_yield", "Share of the lighter substance in the distillate.", "%", "Y_1"),
            Output("heavy_yield", "Share of the heavier substance in the distillate.", "%", "Y_2"),
            Output("distillate_purity", "Mass fraction of the lighter substance in the distillate.", "1", "w_D"),
            Output("residue_content", "Mass fraction of the lighter substance in the residue.", "1", "w_R"),
            Output("separation_factor", "Ratio of the evaporation constants.", "1", "β"),
            Output("first_flux", "Mass that evaporates per area at the top of the film.", "kg/(m**2*h)", "j_0"),
            Output("mean_flux", "Mean over the film.", "kg/(m**2*h)", "j_m"),
        ),
        formulas=(
            "K_i = E·p_i/√(2π·R·T·M_i), T = t_f + 273.15 K",
            "dn_i/dA = −K_i·n_i/Σ n",
            "n_i = n_i0·exp(−K_i·s), dA = Σ n·ds",
            "A_f = Σ n_i0·[1 − exp(−K_i·s)]/K_i + n_3·s",
            "Y_i = 100·[1 − exp(−K_i·s)], β = K_1/K_2",
            "m_D = m_F·(w_1·Y_1 + w_2·Y_2)/100, m_R = m_F − m_D",
            "w_D = m_F·w_1·Y_1/(100·m_D), w_R = m_F·w_1·(100 − Y_1)/(100·m_R)",
        ),
        assumptions=(
            (
                "The wiper mixes the film: temperature and composition are the same through its thickness. The film "
                "keeps its temperature down the wall."
            ),
            (
                "Ideal liquid, and free evaporation after Langmuir: the condenser is close and cold, and the gas is "
                "thin enough. See mechanical/X-2407."
            ),
        ),
        limitations=(
            (
                "The film cools where much evaporates, and a thick or viscous film grows poor at its surface. "
                "Measured yields are lower: fit E to one test."
            ),
            "For a real mixture enter the vapour pressure times the activity coefficient.",
            "For a second pass start again with the residue as feed.",
        ),
        sources=(FILM,),
        related=(
            "mechanical/X-2407",
            "mechanical/X-2408",
            "mechanical/X-2201",
            "mechanical/X-1001",
        ),
        formula=_formula,
    )
)
