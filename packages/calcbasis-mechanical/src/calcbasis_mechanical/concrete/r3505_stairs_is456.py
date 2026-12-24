"""mechanical/R-3505 — Stair slab (IS 456)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    CUBE_STRENGTH,
    SCOPE_IS,
    block,
    check_range,
    is456,
)
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-3505"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("is456", f, fy, CALC_ID)
    going, thick, d = v["going"], v["waist"], v["effective_depth"]
    if d >= thick:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below waist.",
            hint="Take off the cover and half a bar.",
        )
    parts = [v["end_1"], v["end_2"]]
    if v["support"] == "landings_across":
        parts = [min(part / 2.0, 1.0) for part in parts]
    span = going + sum(parts)
    step = math.hypot(v["tread"], v["riser"]) / v["tread"]
    weight = v["unit_weight"]
    flight = v["load_factor"] * (weight * (thick * step + v["riser"] / 2.0) / 1e3 + v["finish_load"] + v["live_load"])
    share = 0.5 if v["open_well"] == "yes" else 1.0
    landing = share * v["load_factor"] * (weight * thick / 1e3 + v["finish_load"] + v["live_load"])
    factor = 1.0
    if v["built_in"] == "yes":
        breadth = v["flight_width"]
        if breadth is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a flight that is built into the wall needs flight_width.",
                hint="Give the width of the flight.",
            )
        if breadth <= 0.15:
            raise CalcError("invalid_value", f"{CALC_ID}: flight_width must be above 150 mm.", hint="Enter it in m.")
        factor = (breadth - 0.15) / (breadth + 0.075)
    a, b = parts
    whole = landing * (a + b) + flight * going
    first = (landing * a * (span - a / 2.0) + flight * going * (b + going / 2.0) + landing * b**2 / 2.0) / span
    if first <= landing * a:
        at = first / landing
        moment = first * at - landing * at**2 / 2.0
    elif first <= landing * a + flight * going:
        at = a + (first - landing * a) / flight
        moment = first * at - landing * a * (at - a / 2.0) - flight * (at - a) ** 2 / 2.0
    else:
        at = span - (whole - first) / landing
        moment = (whole - first) ** 2 / (2.0 * landing)
    moment *= factor
    rules = block("is456", f, fy)
    if moment * 1e6 > rules.moment(rules.limit * d, 1000.0, d):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the waist is too thin for its bending moment.",
            hint="Make it thicker, or use stronger concrete.",
        )
    arm = d - rules.centre * rules.solve(moment * 1e6, 1000.0, d)
    needed = moment * 1e6 / (rules.steel * arm)
    least = (0.0015 if fy <= 250.0 * (1.0 + 1e-9) else 0.0012) * thick * 1000.0
    return {
        "effective_span": span,
        "flight_load": flight,
        "landing_load": landing,
        "moment": moment,
        "moment_place": at,
        "steel": max(needed, least),
        "needed_steel": needed,
        "least_steel": least,
        "reaction_1": first * factor,
        "reaction_2": (whole - first) * factor,
        "span_to_depth": 1e3 * span / d,
        "load_share": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stair slab (IS 456)",
        version="1.0.0",
        summary="Effective span, load, moment and bars of a stair slab that spans along the flight, on beams, on landings that span across, or together with its landings, to IS 456:2000, clause 33.",
        keywords=(
            "staircase",
            "waist slab",
            "effective span of stairs",
            "landing",
            "going",
            "open well",
            "IS 456",
            "Indian standard",
            "印度规范",
            "楼梯",
            "梯段板",
            "有效跨度",
        ),
        inputs=(
            Param(
                "support",
                "beams: beams across at the top and bottom risers. landings_across: the flight rests on landings that span across, parallel to the risers. with_landings: flight and landings form one slab from support to support.",
                kind="choice",
                choices=("beams", "landings_across", "with_landings"),
            ),
            positive("going", "Length of the flight in plan, from the first to the last riser.", "m", "G"),
            zero(
                "end_1",
                "At one end. beams and with_landings: distance in plan from the last riser to the centre of the support. landings_across: whole width of the landing.",
                "m",
                "e_1",
                "the support is at the riser",
            ),
            zero("end_2", "The same at the other end.", "m", "e_2", "the support is at the riser"),
            positive("waist", "Thickness of the slab, at right angles to its lower face.", "mm", "t"),
            positive("effective_depth", "Effective depth of this slab.", "mm", "d"),
            positive("tread", "Length of one step in plan.", "mm", "T"),
            positive("riser", "Height of one step.", "mm", "R"),
            not_negative("live_load", "Live load in plan.", "kPa", "w_l"),
            zero("finish_load", "Load of the finishes in plan.", "kPa", "w_f", "no finishes"),
            Param(
                "unit_weight",
                "Unit weight of the concrete.",
                unit="kN/m**3",
                symbol="γ",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_factor",
                "Load factor on dead and live load.",
                unit="1",
                symbol="γ_f",
                default=1.5,
                default_reason="IS 456, Table 18",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "open_well",
                "yes: the landings are shared by two flights that meet at right angles, so half of the load goes each way.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="no shared landings",
            ),
            Param(
                "built_in",
                "yes: the side of the flight is built into the wall by at least 110 mm.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="not built in",
            ),
            positive("flight_width", "Width of the flight, for built_in.", "m", "B", False),
            CUBE_STRENGTH,
            Param(
                "yield_strength",
                "Characteristic yield strength of the bars.",
                unit="MPa",
                symbol="f_y",
                default=500.0,
                default_reason="Fe 500",
                hard_min=250.0,
                hard_max=500.0,
            ),
        ),
        outputs=(
            Output("effective_span", "Effective span in plan.", "m", "l"),
            Output("moment", "Largest design moment.", "kN*m/m", "M"),
            Output("steel", "Bars along the flight.", "mm**2/m", "A_s"),
            Output("needed_steel", "Bars that the moment needs.", "mm**2/m", "A_1"),
            Output("least_steel", "Least bars, also for the bars across.", "mm**2/m", "A_min"),
            Output("flight_load", "Design load of the flight in plan.", "kPa", "w_1"),
            Output("landing_load", "Design load of the landings.", "kPa", "w_2"),
            Output("moment_place", "Distance from the first support to the largest moment.", "m", "x_m"),
            Output("reaction_1", "Force on the first support.", "kN/m", "R_1"),
            Output("reaction_2", "Force on the second support.", "kN/m", "R_2"),
            Output("span_to_depth", "Span over effective depth.", "1", "l_d"),
            Output("load_share", "Factor on load and moment for a flight that is built in.", "1", "k_b"),
        ),
        formulas=(
            "beams, with_landings: l = G + e_1 + e_2",
            "landings_across: l = G + min(e_1/2, 1 m) + min(e_2/2, 1 m)",
            "w_1 = γ_f·[γ·(t·√(T² + R²)/T + R/2) + w_f + w_l]",
            "w_2 = γ_f·(γ·t + w_f + w_l), half of it with an open well",
            "M from the loads w_1 over G and w_2 over both ends, on two supports",
            "k_b = (B − 0.15 m)/(B + 0.075 m) if built in, else 1",
            "M = 0.36·f_ck·b·x·(d − 0.42·x), A_1 = M/[0.87·f_y·(d − 0.42·x)], A_min = 0.0012·t, or 0.0015·t for Fe 250",
        ),
        assumptions=(
            "The slab is free to turn at both supports.",
            "All loads act over the whole plan of the flight and the landings.",
        ),
        limitations=(
            SCOPE_IS,
            "If the slab runs on over its supports, moments at the top appear there. Put top bars there even if they are not calculated.",
            "Check span over depth against IS 456, 23.2: 20 for a slab on two supports, times the factor for the bars.",
            "Where a flight meets a landing, let the bottom bars cross and end near the top face. See mechanical/R-3503.",
            "The values for half the load and for 150 mm and 75 mm are the ones of 33.2.",
        ),
        sources=(
            is456("33.1 to 33.3, Figures 17 to 19", "Stairs."),
            is456("26.5.2.1", "Least bars of slabs."),
            is456("Annex G", "Bending strength."),
            statics,
        ),
        related=(
            "mechanical/R-3501",
            "mechanical/R-3503",
            "mechanical/R-2701",
            "mechanical/R-3003",
        ),
        formula=_formula,
    )
)
