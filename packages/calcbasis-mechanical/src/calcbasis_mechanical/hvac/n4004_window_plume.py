"""mechanical/N-4004 — smoke plume from a window."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_51251, scope_error
from ._smoke import AMBIENT, CONVECTIVE, EXHAUST, FIRE, layer

CALC_ID = "mechanical/N-4004"


def _formula(v, ctx):
    area, high = v["window_area"], v["window_height"]
    correction = 2.4 * area**0.4 * high**0.2 - 2.1 * high
    rise = v["height"] + correction
    if rise <= 0.0:
        raise scope_error(
            CALC_ID,
            "the opening is too tall and narrow for a layer this low.",
            "The equation needs a height above 2.1·H_w − 2.4·A_w^0.4·H_w^0.2.",
        )
    size = area * math.sqrt(high)
    convective = v["convective_fraction"] * v["heat_release"]
    mass = 0.68 * size ** (1 / 3) * rise ** (5 / 3) + 1.59 * size
    return {
        "mass_flow": mass,
        "height_correction": correction,
        "convective": convective,
        **layer(CALC_ID, ctx, mass, convective, v["exhaust"], v["ambient_temperature"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Smoke from a window or door into an atrium: mass, temperature and volume (GB 51251)",
        version="1.0.0",
        summary=(
            "Smoke of a room in full fire that comes out of its only window or door and rises into a larger "
            "space: mass flow, temperature and volume after clauses 4.6.11 to 4.6.13 of GB 51251."
        ),
        keywords=(
            "window plume",
            "ventilation controlled fire",
            "smoke from window opening",
            "atrium window plume",
            "窗口型烟羽流",
            "通风控制型火灾",
            "窗口溢流烟气",
            "烟羽流质量流量 窗口",
        ),
        inputs=(
            Param(
                "window_area", "Area of the opening.", unit="m**2", symbol="A_w", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "window_height", "Height of the opening.", unit="m", symbol="H_w", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "height",
                "Height from the top of the opening to the bottom of the smoke layer.",
                unit="m",
                symbol="Z_w",
                hard_min=0.0,
            ),
            FIRE,
            CONVECTIVE,
            EXHAUST,
            AMBIENT,
        ),
        outputs=(
            Output("mass_flow", "Smoke that enters the layer.", "kg/s", "M"),
            Output("height_correction", "Correction of the height.", "m", "α_w"),
            Output("convective", "Heat that rises with the smoke.", "kW", "Q_c"),
            Output("temperature_rise", "Smoke layer above the air around it.", "delta_degC", "Δt_s"),
            Output("smoke_temperature", "Mean temperature of the smoke layer.", "degC", "t_s"),
            Output("volume_flow", "Smoke to be drawn off.", "m**3/h", "V"),
        ),
        formulas=(
            "α_w = 2.4·A_w^(2/5)·H_w^(1/5) − 2.1·H_w",
            "M = 0.68·(A_w·√H_w)^(1/3)·(Z_w + α_w)^(5/3) + 1.59·A_w·√H_w",
            "Q_c = χ_c·Q",
            "Δt_s = K·Q_c/(M·c_p), K = 1 (fans) or 0.5 (vents), c_p = 1.01 kJ/(kg·K)",
            "t_s = t_0 + Δt_s",
            "V = 3600·M·(t_s + 273.15)/(ρ_0·(t_0 + 273.15)), ρ_0·(t_0 + 273.15) = 1.2·293.15",
        ),
        assumptions=(
            "The fire gets its air through this opening alone, so the opening sets how much burns.",
            "The room has a single opening and flames burn outside it.",
            (
                "The equations come from NFPA 92 and hold for the design of ordinary buildings, not for a performance "
                "based study."
            ),
        ),
        limitations=(
            ("Not for fires that are small for the room. Use mechanical/N-4003 if a balcony lies above the opening."),
            "The heat release only sets the temperature and the volume, not the mass.",
            "The fan needs at least 1.2 times this flow: see mechanical/N-4108.",
        ),
        sources=(GB_51251,),
        related=(
            "mechanical/N-4002",
            "mechanical/N-4003",
            "mechanical/N-4102",
        ),
        formula=_formula,
    )
)
