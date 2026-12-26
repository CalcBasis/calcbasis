"""mechanical/N-4002 — smoke plume above a free-standing fire."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_51251
from ._smoke import AMBIENT, CONVECTIVE, EXHAUST, FIRE, axisymmetric, layer

CALC_ID = "mechanical/N-4002"


def _formula(v, ctx):
    convective = v["convective_fraction"] * v["heat_release"]
    mass, limit = axisymmetric(convective, v["height"])
    if v["height"] <= limit:
        ctx.warn("flames_in_layer", "The flames reach the smoke layer. Raise its bottom if the building allows it.")
    return {
        "mass_flow": mass,
        "flame_limit": limit,
        "convective": convective,
        **layer(CALC_ID, ctx, mass, convective, v["exhaust"], v["ambient_temperature"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Smoke plume above a fire away from walls: mass, temperature and volume (GB 51251)",
        version="1.0.0",
        summary=(
            "Smoke that a fire in the middle of a room carries into the smoke layer, with the height of the "
            "flames, the temperature of the layer and the volume to be drawn off, after clauses 4.6.11 to 4.6.13 "
            "of GB 51251."
        ),
        keywords=(
            "axisymmetric plume",
            "smoke production rate",
            "plume mass flow",
            "smoke layer temperature",
            "NFPA 92 plume",
            "轴对称型烟羽流",
            "烟羽流质量流量",
            "火焰极限高度",
            "烟层平均温度",
            "排烟量计算",
        ),
        inputs=(
            FIRE,
            CONVECTIVE,
            Param(
                "height",
                "Height from the burning surface to the bottom of the smoke layer.",
                unit="m",
                symbol="Z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EXHAUST,
            AMBIENT,
        ),
        outputs=(
            Output("mass_flow", "Smoke that enters the layer.", "kg/s", "M"),
            Output("flame_limit", "Height up to which the flames reach.", "m", "Z_1"),
            Output("convective", "Heat that rises with the smoke.", "kW", "Q_c"),
            Output("temperature_rise", "Smoke layer above the air around it.", "delta_degC", "Δt_s"),
            Output("smoke_temperature", "Mean temperature of the smoke layer.", "degC", "t_s"),
            Output("volume_flow", "Smoke to be drawn off.", "m**3/h", "V"),
        ),
        formulas=(
            "Q_c = χ_c·Q",
            "Z_1 = 0.166·Q_c^(2/5)",
            "M = 0.071·Q_c^(1/3)·Z^(5/3) + 0.0018·Q_c for Z > Z_1; M = 0.032·Q_c^(3/5)·Z for Z ≤ Z_1",
            "Δt_s = K·Q_c/(M·c_p), K = 1 (fans) or 0.5 (vents), c_p = 1.01 kJ/(kg·K)",
            "t_s = t_0 + Δt_s",
            "V = 3600·M·(t_s + 273.15)/(ρ_0·(t_0 + 273.15)), ρ_0·(t_0 + 273.15) = 1.2·293.15",
        ),
        assumptions=(
            "The air reaches the plume freely from all sides.",
            "The layer is mixed and has one temperature.",
            (
                "The equations come from NFPA 92 and hold for the design of ordinary buildings, not for a performance "
                "based study."
            ),
        ),
        limitations=(
            ("The bottom of the smoke layer must stay above the clear height that people need: see mechanical/N-4101."),
            "At a wall or in a corner the plume takes in less air and the smoke is hotter.",
            "The fan needs at least 1.2 times this flow: see mechanical/N-4108.",
        ),
        sources=(GB_51251,),
        related=(
            "mechanical/N-4001",
            "mechanical/N-4101",
            "mechanical/N-4102",
            "mechanical/N-4104",
        ),
        formula=_formula,
    )
)
