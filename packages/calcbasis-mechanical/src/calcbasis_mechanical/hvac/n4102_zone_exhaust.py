"""mechanical/N-4102 — smoke exhaust of a zone."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_51251, missing
from ._smoke import AMBIENT, CONVECTIVE, EXHAUST, axisymmetric, layer

CALC_ID = "mechanical/N-4102"


def _formula(v, ctx):
    space, area, high = v["space"], v["floor_area"], v["clear_height"]
    fire, rise = v["heat_release"], v["plume_height"]
    natural, out, least, speed = v["exhaust"] == "natural", {}, 0.0, None
    if space in ("room", "corridor_and_rooms") and area is None:
        raise missing(CALC_ID, "the floor area is missing.", "Give floor_area of the smoke zone.")
    if space == "room":
        if high is None:
            raise missing(CALC_ID, "the clear height is missing.", "Give clear_height: up to 6 m the area decides.")
        if high <= 6.0:
            least = max(60.0 * area, 15000.0)
        else:
            speed = v["vent_speed"]
            if fire is None or rise is None:
                raise missing(CALC_ID, "a room above 6 m needs the fire.", "Give heat_release and plume_height.")
            if v["table_flow"] is None:
                ctx.warn(
                    "table_missing",
                    "Compare the flow with table 4.6.3 of the standard, which gives the least "
                    "value for this height and use, and enter it as table_flow.",
                )
            else:
                least = v["table_flow"]
    elif space == "corridor_and_rooms":
        least = max(60.0 * area, 13000.0)
    elif space == "corridor_only":
        least = 13000.0
    elif space == "atrium":
        if v["largest_neighbour"] is None:
            raise missing(CALC_ID, "the flow of the zones around the atrium is missing.", "Give largest_neighbour.")
        least, speed = max(2.0 * v["largest_neighbour"], 107000.0), 0.5
    else:
        least, speed = 40000.0, 0.4
    flow = least
    if (fire is None) != (rise is None):
        raise missing(CALC_ID, "the plume needs heat release and height.", "Give both or neither.")
    if fire is not None and not (space == "room" and high <= 6.0) and not space.startswith("corridor"):
        convective = v["convective_fraction"] * fire
        mass, _ = axisymmetric(convective, rise)
        smoke = layer(CALC_ID, ctx, mass, convective, v["exhaust"], v["ambient_temperature"])
        plume = smoke["volume_flow"]
        flow = max(least, plume)
        out = {"mass_flow": mass, "plume_flow": plume, "temperature_rise": smoke["temperature_rise"]}
    if least > 0.0:
        out["minimum_flow"] = least
    if natural:
        if space == "corridor_only":
            out["vent_area"] = 4.0
        elif speed is not None:
            out["vent_area"] = flow / 3600.0 / speed
        elif space == "room" and high > 6.0:
            ctx.warn(
                "vent_speed_missing",
                "Give vent_speed of table 4.6.3 for the area of the vents, or use mechanical/N-4105.",
            )
        else:
            out["vent_area"] = 0.02 * area
    return {"exhaust_flow": flow, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Smoke exhaust of a smoke zone, corridor or atrium (GB 51251)",
        version="1.0.1",
        summary=(
            "Smoke to be drawn off from one smoke zone after clauses 4.6.3 to 4.6.13 of GB 51251: rooms up to 6 m "
            "by area, higher rooms by the plume of the fire, corridors, and atria by the rooms around them, with "
            "the area of vents."
        ),
        keywords=(
            "smoke exhaust rate",
            "smoke zone",
            "atrium smoke exhaust",
            "corridor smoke exhaust",
            "60 m3/h per m2",
            "防烟分区排烟量",
            "排烟量计算",
            "中庭排烟量",
            "走道排烟量",
            "自然排烟窗面积",
        ),
        inputs=(
            Param(
                "space",
                "What the smoke is drawn from: room; corridor_only if only the corridor or gallery needs exhaust; corridor_and_rooms if the rooms have it as well; atrium with exhaust in the spaces around it; atrium_gallery if only its gallery has exhaust.",
                kind="choice",
                choices=("room", "corridor_only", "corridor_and_rooms", "atrium", "atrium_gallery"),
                default="room",
                default_reason="ordinary smoke zone",
            ),
            Param(
                "floor_area",
                "Floor area of the smoke zone.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "clear_height",
                "Clear height of the space; decides for a room between area and plume.",
                unit="m",
                symbol="H_n",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "heat_release",
                "Heat release rate of the design fire, for rooms above 6 m and atria.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            CONVECTIVE,
            Param(
                "plume_height",
                "Height from the burning surface to the bottom of the smoke layer.",
                unit="m",
                symbol="Z",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "table_flow",
                "Least flow of table 4.6.3 of the standard for this height and use.",
                unit="m**3/h",
                symbol="V_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "largest_neighbour",
                "Largest exhaust flow of one smoke zone around the atrium.",
                unit="m**3/h",
                symbol="V_n",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "vent_speed",
                "Speed in the vents, table 4.6.3, for rooms above 6 m with natural exhaust.",
                unit="m/s",
                symbol="v_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            EXHAUST,
            AMBIENT,
        ),
        outputs=(
            Output("exhaust_flow", "Exhaust flow of the zone.", "m**3/h", "V"),
            Output("minimum_flow", "Least flow of the standard.", "m**3/h", "V_m"),
            Output("plume_flow", "Flow from the plume of the fire.", "m**3/h", "V_p"),
            Output("mass_flow", "Smoke in the plume.", "kg/s", "M"),
            Output("temperature_rise", "Smoke layer above the air around it.", "delta_degC", "Δt_s"),
            Output("vent_area", "Effective area of vents instead of fans.", "m**2", "A_v"),
        ),
        formulas=(
            "V = max(V_m, V_p)",
            (
                "V_m = max(60·A_f, 15000) for rooms up to 6 m; max(60·A_f, 13000) for corridors beside rooms with "
                "exhaust; 13000 for corridors alone; max(2·V_n, 107000) for atria; 40000 for atria with a gallery; "
                "V_t for rooms above 6 m"
            ),
            "V_p = 3600·M·(T_0 + Δt_s)/(ρ_0·T_0)",
            ("M = 0.071·Q_c^(1/3)·Z^(5/3) + 0.0018·Q_c, or 0.032·Q_c^(3/5)·Z below the tip of the flames, Q_c = χ_c·Q"),
            "Δt_s = K·Q_c/(1.01·M)",
            (
                "A_v = 0.02·A_f up to 6 m; V/(3600·v) with v = v_w, 0.5 m/s in atria or 0.4 m/s with a gallery; 2 m² "
                "at each end of a corridor alone"
            ),
        ),
        assumptions=(
            (
                "The plume rises freely from a fire away from the walls. For other plumes use mechanical/N-4003 or "
                "N-4004 and compare with the least flow."
            ),
        ),
        limitations=(
            "Without the value of table 4.6.3 the result for a room above 6 m is not complete.",
            (
                "The effective area of a vent is smaller than its frame and depends on the angle of opening (clause "
                "4.3.5)."
            ),
            "The fan needs at least 1.2 times this flow: see mechanical/N-4108.",
            "Garages follow GB 50067, not this calculation.",
            "The flow of the plume counts only for rooms above 6 m and for atria. For lower rooms and corridors it is not worked out.",
        ),
        sources=(GB_51251,),
        related=(
            "mechanical/N-4001",
            "mechanical/N-4002",
            "mechanical/N-4101",
            "mechanical/N-4104",
            "mechanical/N-4108",
        ),
        formula=_formula,
    )
)
