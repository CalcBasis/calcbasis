"""mechanical/N-6105 — return grille."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FLOW_ELEMENTS, GB_50736_AIR, scope_error

CALC_ID = "mechanical/N-6105"


LIMIT = {"upper": 4.0, "low_away": 3.0, "low_near": 1.5, "door": 1.5}  # m/s, table 7.4.13


def _formula(v, ctx):
    limit, flow = LIMIT[v["place"]], v["flow"] / 3600.0
    needed = flow / limit
    area = needed if v["grille_area"] is None else v["grille_area"]
    face = flow / area
    if face > 60.0:
        raise scope_error(CALC_ID, f"the grille would draw at {face:.0f} m/s.", "Check the flow and the area.")
    out = {"needed_area": needed, "limit": limit, "face_velocity": face}
    if face > limit * (1.0 + 1e-9):
        ctx.warn("too_fast", f"The velocity is above the {limit:g} m/s recommended for this place.")
    if v["distance"] is not None:
        out["velocity"] = flow / (area + 2.0 * math.pi * v["distance"] ** 2)
    out["calm_distance"] = math.sqrt(max(0.0, flow / 0.25 - area) / (2.0 * math.pi))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Return grille: size and air velocity in front of it (GB 50736)",
        version="1.0.0",
        summary=(
            "Area of a return grille for the suction velocity of clause 7.4.13 of GB 50736, the velocity of a "
            "given grille, and how fast the air is at a distance in front of the opening."
        ),
        keywords=(
            "return air grille",
            "suction velocity",
            "return inlet",
            "exhaust opening",
            "velocity in front of an opening",
            "grille area",
            "回风口",
            "吸风速度",
            "回风口面积",
            "回风口风速",
            "排风口吸入速度",
        ),
        inputs=(
            Param(
                "place",
                "Place of the grille: above the occupied zone, low and away from people, low and near people, or in a door or wall towards a corridor.",
                kind="choice",
                choices=("upper", "low_away", "low_near", "door"),
                default="upper",
                default_reason="return at the ceiling",
            ),
            Param(
                "flow", "Return air of the grille.", unit="m**3/h", symbol="V", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "grille_area",
                "Face area of the grille; the needed area if left out.",
                unit="m**2",
                symbol="A_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "distance",
                "Distance in front of the grille.",
                unit="m",
                symbol="x",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("needed_area", "Least face area for the recommended velocity.", "m**2", "A_n"),
            Output("limit", "Highest velocity recommended for this place.", "m/s", "v_max"),
            Output("face_velocity", "Velocity in the face of the grille.", "m/s", "v_g"),
            Output("velocity", "Velocity at the distance in front.", "m/s", "v_x"),
            Output("calm_distance", "Distance beyond which the air is slower than 0.25 m/s.", "m", "x_c"),
        ),
        formulas=(
            "v_max from clause 7.4.13",
            "A_n = V/(3600·v_max)",
            "v_g = V/(3600·A_g)",
            "v_x = V/(3600·(A_g + 2·π·x²))",
            "x_c = √((V/(3600·0.25) − A_g)/(2·π))",
        ),
        assumptions=(
            "The opening lies in a flat wall and draws air from the half space in front of it.",
            "The air has one temperature. When the grille area is left out, the needed area is used.",
        ),
        limitations=(
            (
                "Highest velocities: 4.0 m/s above, 3.0 m/s low and away from people, 1.5 m/s low and near people and "
                "in doors."
            ),
            (
                "The velocity counts for the whole face. Blades take part of it: mind the pressure loss and noise of "
                "the maker."
            ),
            "A return grille has little effect on the air movement in the room, which the supply outlets rule.",
        ),
        sources=(
            GB_50736_AIR,
            FLOW_ELEMENTS,
        ),
        related=(
            "mechanical/N-6005",
            "mechanical/N-6201",
        ),
        formula=_formula,
    )
)
