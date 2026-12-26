"""mechanical/N-2305 — heat a swimming pool loses and needs."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CJJ_122_HEAT

CALC_ID = "mechanical/N-2305"


def _formula(v, ctx):
    difference = v["saturation_pressure"] - v["vapour_pressure"]
    if difference <= 0.0:
        ctx.warn(
            "air_saturated",
            "The vapour pressure of the air reaches the saturation pressure of the water, so nothing "
            "evaporates by this formula.",
        )
    litres = (0.0174 * v["air_velocity"] + 0.0229) * difference * v["surface_area"] * v["pressure_ratio"] / 133.32
    mass = v["water_density"] * litres
    evaporation = mass * v["latent_heat"] / 3.6
    other = v["other_share"] * evaporation
    out = {
        "evaporation_loss": evaporation,
        "other_loss": other,
        "surface_rate": evaporation / v["surface_area"],
        "evaporation_rate": mass,
    }
    total = evaporation + other
    if v["make_up_volume"] is not None:
        make_up = (
            1000.0
            * v["water_density"]
            * v["make_up_volume"]
            * v["water_heat"]
            * (v["pool_temperature"] - v["supply_temperature"])
            / (v["heating_hours"] * 3.6)
        )
        out["make_up_load"] = make_up
        total += make_up
        if v["pool_temperature"] <= v["supply_temperature"]:
            ctx.warn(
                "make_up_warm_enough",
                "The make-up water arrives no colder than the pool, so it needs no heat.",
            )
    out["total_load"] = total
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Heat a swimming pool loses by evaporation and needs for its make-up water (CJJ 122 clauses 7.2.1 to 7.2.4)"
        ),
        version="1.0.0",
        summary=(
            "Heat a swimming pool has to be given, after clauses 7.2.1 to 7.2.4 of CJJ 122: the evaporation from "
            "the water surface, which is the largest part by far, another fifth of it for the shell of the pool, "
            "the pipes and the plant, and the heat that warms the make-up water from the mains temperature to the "
            "temperature of the pool."
        ),
        keywords=(
            "swimming pool heating load",
            "evaporation loss of a pool",
            "make-up water heating",
            "pool water heater sizing",
            "pool heat loss",
            "游泳池耗热量",
            "池水表面蒸发损失",
            "补充水加热",
            "池水加热负荷",
            "泳池热负荷",
        ),
        inputs=(
            Param(
                "surface_area",
                "Area of the water surface of the pool.",
                unit="m**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100000.0,
            ),
            Param(
                "saturation_pressure",
                "Saturation pressure of the water vapour at the temperature of the pool water.",
                unit="Pa",
                symbol="P_b",
                hard_min=0.0,
                hard_max=20000.0,
            ),
            Param(
                "vapour_pressure",
                "Partial pressure of the water vapour in the air over the pool.",
                unit="Pa",
                symbol="P_q",
                hard_min=0.0,
                hard_max=20000.0,
            ),
            Param(
                "air_velocity",
                "Velocity of the air over the water surface. Clause 7.2.2 takes 0.2 m/s to 0.5 m/s for an indoor pool and 2 m/s to 3 m/s for one in the open.",
                unit="m/s",
                symbol="v_w",
                hard_min=0.0,
                hard_max=10.0,
                default=0.3,
                default_reason="an indoor pool",
            ),
            Param(
                "water_density",
                "Density of the pool water, which clause 7.2.2 writes in kg for each litre.",
                unit="kg/L",
                symbol="ρ",
                hard_min=0.9,
                hard_max=1.1,
                default=1.0,
                default_reason="fresh water",
            ),
            Param(
                "latent_heat",
                "Latent heat of the water at the temperature of the pool.",
                unit="kJ/kg",
                symbol="γ",
                hard_min=2200.0,
                hard_max=2600.0,
                default=2430.0,
                default_reason="water at about 28 °C",
            ),
            Param(
                "pressure_ratio",
                "Standard atmospheric pressure divided by the pressure of the place, the B over B prime of the clause.",
                unit="1",
                symbol="B_r",
                hard_min=0.5,
                hard_max=3.0,
                default=1.0,
                default_reason="a place at sea level",
            ),
            Param(
                "other_share",
                "Share of the evaporation loss that clause 7.2.3 adds for the shell of the pool, the pipes and the plant. The clause puts it at 20 %.",
                unit="1",
                symbol="k",
                hard_min=0.0,
                hard_max=1.0,
                default=0.2,
                default_reason="the 20 % of clause 7.2.3",
            ),
            Param(
                "make_up_volume",
                "Make-up water of the period below. Leave it out not to count the make-up water.",
                unit="m**3",
                symbol="V_b",
                hard_min=0.0,
                hard_max=100000.0,
                required=False,
            ),
            Param(
                "pool_temperature",
                "Temperature the pool water is kept at.",
                unit="degC",
                symbol="T_d",
                hard_min=10.0,
                hard_max=45.0,
                default=28.0,
                default_reason="a usual pool",
            ),
            Param(
                "supply_temperature",
                "Temperature of the make-up water as it arrives.",
                unit="degC",
                symbol="T_f",
                hard_min=0.0,
                hard_max=40.0,
                default=10.0,
                default_reason="mains water in a mild month",
            ),
            Param(
                "heating_hours",
                "Hours the make-up water is warmed over.",
                unit="h",
                symbol="t_h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=720.0,
                default=24.0,
                default_reason="a whole day",
            ),
            Param(
                "water_heat",
                "Specific heat of the water.",
                unit="kJ/(kg*K)",
                symbol="C",
                hard_min=3.5,
                hard_max=4.5,
                default=4.187,
                default_reason="fresh water",
            ),
        ),
        outputs=(
            Output("evaporation_loss", "Heat the evaporation from the surface takes.", "W", "Q_s"),
            Output("other_loss", "Heat of the shell, the pipes and the plant.", "W", "Q_t"),
            Output("make_up_load", "Heat that warms the make-up water.", "W", "Q_b"),
            Output("total_load", "All of it together.", "W", "Q"),
            Output("surface_rate", "Evaporation loss for each m² of water surface.", "W/m**2", "q_s"),
            Output("evaporation_rate", "Water that leaves the surface.", "kg/h", "m_s"),
        ),
        formulas=(
            "m_s = ρ·(0.0174·v_w + 0.0229)·(P_b − P_q)·A_s·B_r/133.32",
            "Q_s = m_s·γ, which the clause gives in kJ/h",
            "Q_t = k·Q_s",
            "Q_b = ρ·V_b·C·(T_d − T_f)/t_h",
            "Q = Q_s + Q_t + Q_b",
        ),
        assumptions=(
            "The pool is kept at a steady temperature and the air over it at a steady state.",
            (
                "The 133.32 Pa of the clause turns the pressure difference into mmHg, which is the unit the "
                "coefficient beside it is written for, and that coefficient gives litres an hour for each m²."
            ),
            "The make-up water is warmed evenly over the hours given.",
        ),
        limitations=(
            (
                "Clause 7.2.2 is for a pool whose surface is still. A pool with waves, slides or fountains loses much "
                "more."
            ),
            (
                "The heat the pool loses through its walls and its floor to the ground is inside the 20 % of clause "
                "7.2.3, not worked out on its own."
            ),
            (
                "The saturation pressure at the water temperature and the partial pressure of the air have to be "
                "worked out from the state of the air first, for which thermal/D-1001 can be used."
            ),
            (
                "The evaporation this gives is about two to three times what the formulas of ASHRAE give for the same "
                "water and air, so it is on the safe side for the plant."
            ),
            (
                "Where the pool is covered at night, the evaporation of those hours falls far below this, which the "
                "clause does not cover."
            ),
        ),
        sources=(CJJ_122_HEAT,),
        related=(
            "mechanical/N-2304",
            "mechanical/N-2306",
            "mechanical/N-2303",
            "mechanical/N-5004",
        ),
        formula=_formula,
    )
)
