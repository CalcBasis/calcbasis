"""mechanical/C-9604 — Needle beam below a wall: forces and bearing of the masonry."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import jgj123, not_negative, positive, statics

CALC_ID = "mechanical/C-9604"
SCOPE = "Statics of one simply supported beam. Design the beam itself to the concrete or steel code."


def _formula(v, ctx):
    q, s, wall = v["wall_load"], v["beam_spacing"], v["wall_thickness"] / 1000.0
    left, right, wide = v["left_distance"], v["right_distance"], v["beam_width"] / 1000.0
    if min(left, right) < wall / 2.0 * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a support stands inside the wall.",
            hint="The distances count from the middle of the wall in m, its thickness is in mm.",
        )
    if s <= wide:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the beams touch each other.",
            hint="beam_spacing counts from centre to centre in m, beam_width in mm.",
        )
    span, load = left + right, q * s
    own = v["beam_weight"]
    a, b = load * right / span, load * left / span
    # largest moment inside the wall, where the shear passes zero
    even = load / wall
    start = left - wall / 2.0

    def moment(x):
        return (a + own * span / 2.0) * x - own * x**2 / 2.0 - even * max(x - start, 0.0) ** 2 / 2.0

    x = min(max((a + own * span / 2.0 + even * start) / (own + even), start), start + wall)
    if own > 0.0:
        early = a / own + span / 2.0
        x = early if early < start else x
        late = span / 2.0 - b / own
        x = late if late > start + wall else x
        past = late > start + wall
    else:
        past = False
    top = (b + own * span / 2.0) * (span - x) - own * (span - x) ** 2 / 2.0 if past else moment(x)
    pressure = 1000.0 * load / (wall * wide) / 1e6
    result = {
        "moment": top,
        "moment_place": x,
        "left_force": a + own * span / 2.0,
        "right_force": b + own * span / 2.0,
        "shear": max(a, b) + own * span / 2.0,
        "beam_load": load,
        "masonry_pressure": pressure,
        "clear_wall_span": s - wide,
    }
    if v["masonry_strength"] is not None:
        result["utilization"] = 100.0 * pressure / v["masonry_strength"]
        if pressure > v["masonry_strength"] * (1.0 + 1e-9):
            ctx.warn(
                "masonry_overloaded",
                f"The masonry above the beam gets {pressure:.4g} MPa. Make the beam wider, move the beams closer or put a steel plate or a concrete band between them.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Needle beam below a wall: forces and bearing of the masonry",
        version="1.0.0",
        summary="Bending moment, shear and support forces of a beam that passes through a wall and carries it to new supports on both sides, with the pressure on the masonry above the beam and the free span of the wall between two beams, from statics with JGJ 123-2012, 9.2.7.",
        keywords=(
            "托住墙的梁",
            "挖墙脚下面",
            "beam holds up a wall while digging below it",
            "needle beam",
            "underpinning",
            "wall support",
            "existing building",
            "masonry",
            "local bearing",
            "strengthening",
            "抬墙梁",
            "托换",
            "墙体托换",
            "既有建筑",
            "局部承压",
            "托换梁",
            "JGJ 123",
        ),
        inputs=(
            positive("wall_load", "Load of the wall at the level of the beams, for each metre.", "kN/m", "q"),
            positive("beam_spacing", "Spacing of the beams along the wall.", "m", "s"),
            positive("wall_thickness", "Thickness of the wall.", "mm", "t"),
            positive("beam_width", "Width of the beam below the wall.", "mm", "b_b"),
            positive("left_distance", "Distance from the middle of the wall to the left support.", "m", "a"),
            positive("right_distance", "Distance from the middle of the wall to the right support.", "m", "b"),
            not_negative("beam_weight", "Weight of the beam for each metre. Zero leaves it out.", "kN/m", "g_b"),
            positive(
                "masonry_strength",
                "Design strength of the masonry in local bearing, with its factors.",
                "MPa",
                "f_l",
                False,
            ),
        ),
        outputs=(
            Output("moment", "Largest bending moment.", "kN*m", "M"),
            Output("moment_place", "Its distance from the left support.", "m", "x_M"),
            Output("shear", "Largest shear force.", "kN", "V"),
            Output("left_force", "Force on the left support.", "kN", "R_1"),
            Output("right_force", "Force on the right support.", "kN", "R_2"),
            Output("beam_load", "Load of the wall on one beam.", "kN", "P"),
            Output("masonry_pressure", "Pressure between beam and masonry.", "MPa", "σ_c"),
            Output("utilization", "That pressure over the strength of the masonry.", "percent", "η"),
            Output("clear_wall_span", "Free span of the wall between two beams.", "m", "l_n"),
        ),
        formulas=(
            "P = q·s, L = a + b",
            "R_1 = P·b/L + g_b·L/2, R_2 = P·a/L + g_b·L/2",
            "M = R_1·x_M − g_b·x_M²/2 − P/t·⟨x_M − a + t/2⟩²/2, V = 0 at x_M",
            "V = max(R_1, R_2)",
            "σ_c = P/(t·b_b), η = σ_c/f_l",
            "l_n = s − b_b",
        ),
        assumptions=(
            "The wall presses evenly on the beam over its whole thickness.",
            "The supports let the beam turn freely.",
            "The wall carries its load as an arch or as a deep beam between two beams.",
        ),
        limitations=(
            SCOPE,
            "Use design loads for the strength of the beam and of the masonry.",
            "Check the wall between the beams for its free span. Do not place a beam below a door or window without strengthening there (9.2.7).",
            "The supports need their own footings or piles. They settle, while the old footing has come to rest.",
            "Load factors of the old and new state differ. Check each stage of the work.",
        ),
        sources=(
            jgj123("9.2.7", "Design of needle beams and local bearing of the wall."),
            statics,
        ),
        related=(
            "mechanical/C-9603",
            "mechanical/C-9601",
            "mechanical/C-1405",
        ),
        formula=_formula,
    )
)
