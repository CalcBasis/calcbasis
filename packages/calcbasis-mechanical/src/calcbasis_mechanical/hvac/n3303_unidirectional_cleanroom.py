"""mechanical/N-3303 — air of a unidirectional cleanroom."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error

CALC_ID = "mechanical/N-3303"


def _formula(v, ctx):
    flow = 3600.0 * v["clean_area"] * v["velocity"]
    out = {"supply_flow": flow, "flow_per_area": flow / v["clean_area"]}
    if not 0.2 <= v["velocity"] <= 0.6:
        ctx.warn("velocity_range", "The velocity lies outside the 0.2 to 0.6 m/s that unidirectional rooms are run at.")
    needed = flow / (3600.0 * v["filter_velocity"])
    out["mass_free_area"] = needed
    if v["filter_area"] is not None:
        count = math.ceil(needed / v["filter_area"] - 1e-9)
        out["filters"] = float(count)
        out["coverage"] = count * v["filter_area"] / v["clean_area"]
        if out["coverage"] < 0.6:
            ctx.warn(
                "coverage_low", "The filters cover less than 60 % of the area. The flow is no longer unidirectional."
            )
        if out["coverage"] > 1.0:
            ctx.warn(
                "coverage_over", "The filters do not fit on the clean area. Use larger units or a higher velocity."
            )
    if v["room_volume"] is not None:
        out["air_changes"] = flow / v["room_volume"]
    if v["fresh_air"] is not None:
        fresh = v["fresh_air"]
        if v["leakage"] is not None and v["leakage"] > fresh:
            ctx.warn("leak_large", "More air leaks out than comes in fresh. The room cannot stay above its neighbours.")
        if fresh > flow:
            raise scope_error(CALC_ID, "more fresh air is asked for than the room is supplied with.", "Check V_o.")
        out["fresh_share"] = fresh / flow
        out["recirculated"] = flow - fresh
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Unidirectional cleanroom: supply air, air changes and the filters it needs",
        version="1.0.0",
        summary=(
            "Air a cleanroom with a unidirectional flow needs at a given face velocity over its clean area, with "
            "the air changes this makes, the share of fresh air, and the number and the face velocity of the "
            "filters."
        ),
        keywords=(
            "unidirectional flow cleanroom",
            "laminar flow air volume",
            "cleanroom air changes",
            "filter coverage ratio",
            "fan filter unit count",
            "cleanroom supply air",
            "单向流洁净室",
            "层流送风量",
            "换气次数",
            "满布比",
            "风机过滤单元",
            "洁净室",
        ),
        inputs=(
            Param(
                "clean_area",
                "Area over which the air moves in one direction, measured across the flow.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "velocity",
                "Mean velocity over that area. GB 50073 asks for 0.3 to 0.5 m/s downward and 0.3 to 0.6 m/s across.",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
                default=0.35,
                default_reason="a usual downward velocity",
            ),
            Param(
                "room_volume",
                "Volume of the room, for the air changes.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "fresh_air",
                "Fresh air the room needs, for the people, the pressure and the make-up of the exhaust.",
                unit="m**3/h",
                symbol="V_o",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "filter_area",
                "Face area of one terminal filter or of one fan filter unit.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "filter_velocity",
                "Face velocity that the filters may be run at. 0.45 m/s is a usual value for a fan filter unit.",
                unit="m/s",
                symbol="v_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
                default=0.45,
                default_reason="a usual face velocity of a fan filter unit",
            ),
            Param(
                "leakage",
                "Air that leaks out through the gaps of the room to keep it above the rooms around it, which the fresh air has to make up.",
                unit="m**3/h",
                symbol="V_l",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("supply_flow", "Air the room is supplied with.", "m**3/h", "L"),
            Output("mass_free_area", "Area of the filters that the air needs at their face velocity.", "m**2", "A_n"),
            Output("filters", "Number of filters or fan filter units.", "1", "N"),
            Output("coverage", "Share of the clean area that the filters cover.", "1", "r"),
            Output("air_changes", "Air changes an hour.", "1/h", "n"),
            Output("fresh_share", "Share of the supply air that is fresh.", "1", "f"),
            Output("recirculated", "Air that is taken back and sent round again.", "m**3/h", "L_r"),
            Output("flow_per_area", "Air per m² of clean area.", "m**3/(h*m**2)", "q"),
        ),
        formulas=(
            "L = 3600·A·v",
            "A_n = L/(3600·v_f), N = A_n/A_f rounded up",
            "r = N·A_f/A",
            "n = L/V, f = V_o/L, L_r = L − V_o",
        ),
        assumptions=(
            "The air moves in one direction over the whole clean area at the mean velocity that was given.",
            (
                "The filters are spread over the clean area, so that the coverage is what decides whether the flow is "
                "really unidirectional."
            ),
            "The room is at steady state and the supply air equals the return air plus what leaks out.",
        ),
        limitations=(
            (
                "A unidirectional flow only holds where the filters cover nearly the whole ceiling or wall. Below "
                "about 60 % coverage the flow is no longer unidirectional, whatever the mean velocity says, and the "
                "room should be looked at as a turbulent one."
            ),
            (
                "The air changes are only reported here. In a unidirectional room the velocity decides the "
                "cleanliness, not the air changes."
            ),
            (
                "The cleanliness that follows from this air is not worked out. That needs the particles that the room "
                "and the people in it make."
            ),
            (
                "What the fans and the filters cost to run goes up steeply with the velocity. The lowest velocity "
                "that still works should be looked for."
            ),
        ),
        sources=(
            own(
                "Air of a unidirectional cleanroom",
                "The air is the clean area times the velocity across it, and the filters follow from their own face velocity. All of it follows from the definitions. No empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/N-3301",
            "mechanical/N-3302",
            "mechanical/N-3304",
            "mechanical/N-1209",
            "mechanical/N-3209",
        ),
        formula=_formula,
    )
)
