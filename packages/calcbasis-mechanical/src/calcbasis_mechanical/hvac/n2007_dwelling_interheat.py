"""mechanical/N-2007 — load of a dwelling with its own meter."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_142_LOADS

CALC_ID = "mechanical/N-2007"


def _formula(v, ctx):
    loss, factor = v["room_loss"], v["intermittent_factor"]
    interheat = v["interheat_flux"] * v["floor_area"]
    design = factor * loss + interheat
    if factor > 1.5:
        ctx.warn(
            "large_factor",
            "The factor for intermittent heating is above the 1.5 that table 3 of the explanation reaches.",
        )
    return {
        "design_load": design,
        "riser_load": 1.1 * loss,
        "interheat": interheat,
        "intermittent_addition": (factor - 1.0) * loss,
        "load_per_area": design / v["floor_area"],
        "addition_share": design / loss,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat load of a dwelling with its own meter: intermittent running and heat between dwellings",
        version="1.0.0",
        summary=(
            "Design heat load of a room in a dwelling that is metered on its own or heated by its own boiler, "
            "after the explanation of clause 3.3.7 of JGJ 142: the heat loss raised by the factor for "
            "intermittent heating plus the heat that flows to the dwellings around it, and the load that the "
            "risers and the whole building are sized for, which leaves that heat out."
        ),
        keywords=(
            "heat between dwellings",
            "intermittent heating factor",
            "dwelling heat metering",
            "load of a radiant floor dwelling",
            "riser load of a building",
            "户间传热",
            "间歇供暖修正系数",
            "分户热计量",
            "辐射供暖热负荷附加",
            "立干管热负荷",
        ),
        inputs=(
            Param(
                "room_loss",
                "Heat loss of the room, worked out as for a radiant heated room.",
                unit="W",
                symbol="Q_j",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_area",
                "Usable floor area of the room, for the heat between dwellings.",
                unit="m**2",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "intermittent_factor",
                "Factor for intermittent heating. Table 3 of the explanation gives, for central hot water: 1.1 with a concrete filled floor, 1.2 to 1.3 with a grooved insulation board or a heating panel; for a boiler of the dwelling itself: 1.3 and 1.4 to 1.5; for a heating cable: 1.3 and 1.4 to 1.5.",
                unit="1",
                symbol="α",
                hard_min=1.0,
                hard_max=2.0,
                default=1.1,
                default_reason="central hot water with a concrete filled floor",
            ),
            Param(
                "interheat_flux",
                "Mean heat that leaves the room through the walls and floors it shares with the dwellings around it, per m² of its floor.",
                unit="W/m**2",
                symbol="q_h",
                hard_min=0.0,
                hard_max=30.0,
                default=7.0,
                default_reason="the value the explanation gives",
            ),
        ),
        outputs=(
            Output("design_load", "Load the room is sized for: the heat loss with both additions.", "W", "Q"),
            Output(
                "riser_load",
                "Load of the risers and of the whole building, which leaves the heat between dwellings out.",
                "W",
                "Q_s",
            ),
            Output("interheat", "Heat that goes to the dwellings around the room.", "W", "Q_h"),
            Output("intermittent_addition", "Heat added for intermittent running.", "W", "Q_a"),
            Output("load_per_area", "Design load per m² of floor.", "W/m**2", "q"),
            Output("addition_share", "How much larger the design load is than the heat loss.", "1", "k"),
        ),
        formulas=(
            "Q = α·Q_j + q_h·M",
            "Q_s = α·Q_j, with α = 1.1 for the risers and the building",
        ),
        assumptions=(
            (
                "The heat loss is the one of a radiant heated room: the floor and the walls that carry the pipes lose "
                "nothing outwards, as clause 3.3.5 says."
            ),
            "The heat between dwellings is a mean over the room, not worked out wall by wall.",
        ),
        limitations=(
            (
                "The factor for intermittent heating depends on the heat source, on how the heat is charged for and "
                "on the mass of the floor. Table 3 of the explanation is a guide; a measured value of the same kind "
                "of building is better."
            ),
            (
                "The 7 W/m² are for dwellings where the rooms around are heated to the same temperature but may be "
                "switched off. A room over an unheated space loses more, and that loss belongs in the heat loss "
                "itself."
            ),
            "The riser load uses 1.1, as the explanation says, whatever factor the rooms were worked out with.",
            "The clause is an explanation, not a rule of the code.",
        ),
        sources=(JGJ_142_LOADS,),
        related=(
            "mechanical/N-2008",
            "mechanical/N-2001",
            "mechanical/N-7001",
            "mechanical/N-7010",
        ),
        formula=_formula,
    )
)
