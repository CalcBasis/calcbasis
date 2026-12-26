"""mechanical/X-1409 — bubble and dew point of oil with water."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._antoine import ANTOINE, BASIS, constants
from ._common import bisect, fraction, own, positive, scope_error
from ._flash import boiling_range, bubble_pressure, components
from ._water import VAPOR_PRESSURE, vapor_pressure

CALC_ID = "mechanical/X-1409"


IMMISCIBLE = own(
    "Partial pressures over two liquids that do not mix",
    "Each liquid exerts its own vapour pressure; in the vapour each dew point follows from the partial pressure.",
)


def _formula(v, ctx):
    parts, pressure = components(CALC_ID, v), v["pressure"]
    if not vapor_pressure(0.0) < pressure <= 10000.0:
        raise scope_error(CALC_ID, "the pressure must lie between 0.62 and 10,000 kPa.", "Check the pressure.")
    dry, last = boiling_range(parts, pressure)
    low = -50.0

    def total(t):
        return bubble_pressure(parts, t) + vapor_pressure(t) - pressure

    if dry <= low or total(low) >= 0.0:
        raise scope_error(CALC_ID, "the hydrocarbon boils below 0 °C, where water freezes.", "Raise the pressure.")
    wet = bisect(total, low, min(dry, 340.0), 100)
    if wet < 0.0:
        raise scope_error(CALC_ID, "the hydrocarbon boils below 0 °C, where water freezes.", "Raise the pressure.")
    out = {
        "boiling_temperature": wet,
        "dry_boiling_temperature": dry,
        "water_share_boiling": vapor_pressure(wet) / pressure,
    }
    share = v["water_fraction"]
    if share is not None:
        if not 0.0 < share < 1.0 or share * pressure <= vapor_pressure(0.0):
            raise scope_error(CALC_ID, "the water would condense as ice, or there is only one part.", "Check y_w.")
        water = bisect(lambda t: vapor_pressure(t) - share * pressure, 0.0, 340.0, 100)
        oil = boiling_range(parts, (1.0 - share) * pressure)[1]
        out.update(water_dew_point=water, hydrocarbon_dew_point=oil, first_drop_temperature=max(water, oil))
        if water > oil:
            ctx.warn("water_first", "Water condenses first: expect corrosion where the vapour starts to cool.")
    if pressure > 1000.0:
        ctx.warn("high_pressure", "Above about 10 bar the vapour is no ideal gas: use an equation of state.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydrocarbons with water: boiling point, dew points and free water",
        version="1.0.0",
        summary=(
            "Temperature at which a hydrocarbon liquid boils together with free water, and for the vapour the "
            "temperatures at which water and hydrocarbon condense, so that you see which liquid comes first."
        ),
        keywords=(
            "hydrocarbon water dew point",
            "free water condensation overhead",
            "immiscible water bubble point",
            "three phase boiling point",
            "water dew point column overhead",
            "含水烃 泡点",
            "水露点 塔顶",
            "游离水 判断",
            "油水 共沸点",
            "烃露点 水露点",
        ),
        inputs=(
            Param(
                "components",
                "The components of the mixture.",
                kind="table",
                min_rows=2,
                max_rows=8,
                fields=(
                    fraction("fraction", "Mole fraction in the hydrocarbon, water left out.", "z_i"),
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
            positive("pressure", "Absolute pressure.", "kPa", "P"),
            fraction("water_fraction", "Mole fraction of water in the whole vapour.", "y_w", required=False),
        ),
        outputs=(
            Output(
                "boiling_temperature",
                "Temperature at which the hydrocarbon boils with free water beside it.",
                "degC",
                "t_3",
            ),
            Output("dry_boiling_temperature", "Boiling temperature of the hydrocarbon without water.", "degC", "t_b"),
            Output("water_share_boiling", "Mole fraction of water in the vapour that forms there.", "1", "y_3"),
            Output("water_dew_point", "Temperature at which water would condense from the vapour.", "degC", "t_w"),
            Output(
                "hydrocarbon_dew_point",
                "Temperature at which hydrocarbon would condense from the vapour.",
                "degC",
                "t_h",
            ),
            Output("first_drop_temperature", "Temperature at which the first drop forms.", "degC", "t_d"),
        ),
        formulas=(
            "p_w: vapour pressure of water; p_i = u·exp{k·[A_i − B_i/(T + C_i)]}",
            "boiling with water: Σ z_i·γ_i·p_i(t_3) + p_w(t_3) = P, y_3 = p_w(t_3)/P",
            "boiling without water: Σ z_i·γ_i·p_i(t_b) = P",
            "p_w(t_w) = y_w·P",
            "Σ z_i/[γ_i·p_i(t_h)] = 1/[(1 − y_w)·P]",
            "t_d = max(t_w, t_h)",
        ),
        assumptions=(
            "Water and hydrocarbon do not dissolve in each other.",
            "The vapour is an ideal gas.",
        ),
        limitations=(
            "Not for alcohols, acids and other liquids that mix with water.",
            "Above about 10 bar use an equation of state.",
            "A cold wall can condense water well above the mean dew point.",
        ),
        sources=(
            IMMISCIBLE,
            ANTOINE,
            VAPOR_PRESSURE,
        ),
        related=(
            "mechanical/X-1401",
            "mechanical/X-2307",
            "mechanical/X-6201",
        ),
        formula=_formula,
    )
)
