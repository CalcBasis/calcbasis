"""mechanical/N-4003 — smoke plume that spills under a balcony."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_51251, scope_error
from ._smoke import AMBIENT, CONVECTIVE, EXHAUST, FIRE, layer

CALC_ID = "mechanical/N-4003"


def _formula(v, ctx):
    if v["height"] >= 15.0:
        raise scope_error(
            CALC_ID,
            "the smoke layer lies 15 m or more above the balcony.",
            "The equation of the standard ends at 15 m; the standard points to NFPA 92 for more.",
        )
    convective = v["convective_fraction"] * v["heat_release"]
    width = v["opening_width"] + v["balcony_depth"]
    mass = 0.36 * (v["heat_release"] * width**2) ** (1 / 3) * (v["height"] + 0.25 * v["balcony_height"])
    return {
        "mass_flow": mass,
        "plume_width": width,
        "convective": convective,
        **layer(CALC_ID, ctx, mass, convective, v["exhaust"], v["ambient_temperature"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Smoke that spills under a balcony into an atrium: mass, temperature and volume (GB 51251)",
        version="1.0.0",
        summary=(
            "Smoke from a room that flows out under a balcony or gallery and rises along its edge into an atrium: "
            "width, mass flow, temperature and volume after clauses 4.6.11 to 4.6.13 of GB 51251."
        ),
        keywords=(
            "balcony spill plume",
            "atrium smoke",
            "spill plume mass flow",
            "gallery smoke",
            "阳台溢出型烟羽流",
            "中庭烟羽流",
            "回廊溢流",
            "烟羽流扩散宽度",
        ),
        inputs=(
            FIRE,
            CONVECTIVE,
            Param(
                "opening_width",
                "Width of the opening from the room to the balcony.",
                unit="m",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "balcony_depth",
                "Distance from the opening to the edge of the balcony.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "balcony_height",
                "Height of the balcony above the burning surface.",
                unit="m",
                symbol="H_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height from the lower edge of the balcony to the bottom of the smoke layer.",
                unit="m",
                symbol="Z_b",
                hard_min=0.0,
            ),
            EXHAUST,
            AMBIENT,
        ),
        outputs=(
            Output("mass_flow", "Smoke that enters the layer.", "kg/s", "M"),
            Output("plume_width", "Width of the plume.", "m", "W"),
            Output("convective", "Heat that rises with the smoke.", "kW", "Q_c"),
            Output("temperature_rise", "Smoke layer above the air around it.", "delta_degC", "Δt_s"),
            Output("smoke_temperature", "Mean temperature of the smoke layer.", "degC", "t_s"),
            Output("volume_flow", "Smoke to be drawn off.", "m**3/h", "V"),
        ),
        formulas=(
            "W = w + b",
            "M = 0.36·(Q·W²)^(1/3)·(Z_b + 0.25·H_1)",
            "Q_c = χ_c·Q",
            "Δt_s = K·Q_c/(M·c_p), K = 1 (fans) or 0.5 (vents), c_p = 1.01 kJ/(kg·K)",
            "t_s = t_0 + Δt_s",
            "V = 3600·M·(t_s + 273.15)/(ρ_0·(t_0 + 273.15)), ρ_0·(t_0 + 273.15) = 1.2·293.15",
        ),
        assumptions=(
            "Smoke spreads under the balcony by its depth, without screens that hold it together.",
            (
                "The equations come from NFPA 92 and hold for the design of ordinary buildings, not for a performance "
                "based study."
            ),
        ),
        limitations=(
            (
                "The standard gives this equation for a layer less than 15 m above the balcony and for a balcony with "
                "some depth."
            ),
            (
                "Screens under the balcony make the plume narrower: enter the distance between them less the depth as "
                "width of the opening."
            ),
            "The fan needs at least 1.2 times this flow: see mechanical/N-4108.",
        ),
        sources=(GB_51251,),
        related=(
            "mechanical/N-4002",
            "mechanical/N-4004",
            "mechanical/N-4102",
        ),
        formula=_formula,
    )
)
