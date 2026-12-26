"""mechanical/N-6006 — ceiling diffusers."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FLOW_ELEMENTS, NIELSEN_1999, NPTEL_JETS, scope_error

CALC_ID = "mechanical/N-6006"


MOST = {  # largest flow in L/(s·m²) and air changes at 3 m of height, table 39.3 of the lecture
    "grille": (6.0, 7.0),
    "slot_diffuser": (20.0, 12.0),
    "perforated_panel": (15.0, 18.0),
    "ceiling_diffuser": (25.0, 30.0),
}


def _formula(v, ctx):
    size, high = math.sqrt(v["outlet_area"]), v["room_height"] - v["zone_height"]
    if high <= 0.0:
        raise scope_error(CALC_ID, "the room is not higher than the occupied zone.", "Check the two heights.")
    speed = v["total_flow"] / (3600.0 * v["outlets"] * v["outlet_area"])
    if speed > 60.0:
        raise scope_error(CALC_ID, f"the diffusers would blow at {speed:.0f} m/s.", "Check the flow and the area.")
    path, reach = v["half_spacing"] + high, v["wall_jet_constant"] * size
    if reach >= path:
        raise scope_error(CALC_ID, "the way of the jet is shorter than its core.", "Use smaller diffusers.")
    end, allowed = speed * reach / path, v["allowed_velocity"]
    out = {
        "zone_velocity": end,
        "outlet_velocity": speed,
        "path": path,
        "throw": speed * reach / allowed,
        "least_number": max(1, math.ceil(v["outlets"] * end / allowed - 1e-9)),
    }
    if end > allowed * (1.0 + 1e-9):
        ctx.warn("draught", "The jet is faster than allowed where it reaches people: use more or other diffusers.")
    if out["throw"] < 0.5 * path:
        ctx.warn("short_throw", "The jet ends on the first half of its way; cold air may fall below the diffuser.")
    if v["floor_area"] is not None:
        out["specific_flow"] = v["total_flow"] / (3.6 * v["floor_area"])
        out["air_changes"] = v["total_flow"] / (v["floor_area"] * v["room_height"])
        most, changes = MOST[v["outlet"]]
        if out["specific_flow"] > most * (1.0 + 1e-9):
            ctx.warn(
                "too_much_air",
                f"This kind of outlet suits up to {most:g} L/(s·m²), about {changes:g} air changes in a 3 m high room.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ceiling diffusers: number, throw and velocity where the jet ends",
        version="1.0.0",
        summary=(
            "Velocity in ceiling diffusers, the velocity of their radial jets where they reach the occupied zone, "
            "the throw, the least number of diffusers for an allowed velocity, and a check of the air flow per "
            "floor area."
        ),
        keywords=(
            "ceiling diffuser",
            "square diffuser",
            "radial jet",
            "diffuser throw",
            "diffuser selection",
            "air flow per floor area",
            "number of diffusers",
            "散流器",
            "散流器选型",
            "散流器射程",
            "平送散流器",
            "单位面积送风量",
        ),
        inputs=(
            Param(
                "outlet",
                "Kind of outlet, for the check of the flow per floor area.",
                kind="choice",
                choices=("ceiling_diffuser", "perforated_panel", "slot_diffuser", "grille"),
                default="ceiling_diffuser",
                default_reason="most common",
            ),
            Param(
                "total_flow",
                "Supply air of the room.",
                unit="m**3/h",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("outlets", "Number of diffusers.", symbol="n", hard_min=1.0, hard_max=1000.0, whole=True),
            Param(
                "outlet_area",
                "Effective area of the outlet: its opening times the discharge coefficient (0.65 to 0.9).",
                unit="m**2",
                symbol="A_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_jet_constant",
                "Velocity constant of the jet along the ceiling, from the maker; 1 to 2 for radial jets in the source.",
                symbol="K_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
                soft_min=1.0,
                soft_max=2.0,
                range_reason="usual radial diffusers",
            ),
            Param(
                "half_spacing",
                "Distance from a diffuser to the wall, or half the distance to the next one.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("room_height", "Height of the room.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "zone_height",
                "Height of the occupied zone.",
                unit="m",
                symbol="h_z",
                hard_min=0.0,
                default=1.8,
                default_reason="standing persons",
            ),
            Param(
                "allowed_velocity",
                "Allowed velocity of the jet where it reaches the occupied zone.",
                unit="m/s",
                symbol="v_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=0.25,
                default_reason="usual end velocity",
            ),
            Param(
                "floor_area",
                "Floor area of the room.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("zone_velocity", "Velocity of the jet where it reaches the occupied zone.", "m/s", "v_z"),
            Output("outlet_velocity", "Velocity in the effective area.", "m/s", "v_0"),
            Output("path", "Way of the jet along the ceiling and down to the zone.", "m", "x_z"),
            Output("throw", "Distance at which the jet has the allowed velocity.", "m", "X"),
            Output("least_number", "Least number of these diffusers for the allowed velocity.", "1", "n_m"),
            Output("specific_flow", "Supply air per floor area.", "L/(s*m**2)", "q_f"),
            Output("air_changes", "Air changes per hour.", "1/h", "N"),
        ),
        formulas=(
            "v_0 = V/(3600·n·A_0)",
            "x_z = l + H − h_z",
            "v_z = K_r·v_0·√A_0/x_z",
            "X = K_r·v_0·√A_0/v_a",
            "n_m = K_r·V/(3600·√A_0·x_z·v_a), rounded up",
            "q_f = V/(3.6·A_f)",
            "N = V/(A_f·H)",
        ),
        assumptions=(
            "The jets spread all round along the ceiling and turn down where they meet the wall or the next jet.",
            "The least number keeps the distance to the wall as given; with more diffusers they stand closer.",
        ),
        limitations=(
            ("The jet can leave the ceiling early when the air is very cold or slow: check with mechanical/N-6004."),
            (
                "The lecture gives these flows in L/(s·m²): grilles 3 to 6, slot diffusers 4 to 20, perforated panels "
                "4.5 to 15, ceiling diffusers 4.5 to 25."
            ),
            "Real outlets differ: use the constants or the throw that the maker has measured.",
        ),
        sources=(
            NPTEL_JETS,
            FLOW_ELEMENTS,
            NIELSEN_1999,
        ),
        related=(
            "mechanical/N-6004",
            "mechanical/N-6005",
            "mechanical/N-6104",
        ),
        formula=_formula,
    )
)
