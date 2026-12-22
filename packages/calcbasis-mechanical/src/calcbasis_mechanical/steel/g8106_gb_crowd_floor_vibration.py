"""mechanical/G-8106 — floor acceleration from dancing, sport, concerts or a walking crowd, loads of GB/T 51228-2017."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._floor_response import (
    GBT_51228,
    HALF_PI,
    MODE_THEORY,
    MODES,
    PERSON,
    peak_of_sum,
    sweep,
    term_response,
    walking_terms,
)

CALC_ID = "mechanical/G-8106"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
# range of the load frequency in Hz and number of terms, tables 12.1.2 and 12.1.3
ACTIVITIES = {
    "concert_or_match": (1.50, 3.00, 3),
    "jumping_no_seats": (1.50, 3.50, 3),
    "jumping_fixed_seats": (1.50, 3.50, 2),
    "walking_crowd": (1.25, 2.30, 3),
}
# table 12.1.4, 50 people or more
COORDINATION = {"high": (0.80, 0.67, 0.50), "medium": (0.67, 0.50, 0.40), "low": (0.50, 0.40, 0.30)}


def _terms(activity: str, f: float, people: float, coordination: str) -> list[tuple[float, float]]:
    """(force amplitude N, phase) of each term of the load of the whole crowd."""
    if activity == "walking_crowd":
        return [(a * PERSON * people**0.5, p) for a, p in walking_terms(f, 3)]
    if activity == "concert_or_match":
        rows = [(0.5, 0.0), (0.25, HALF_PI), (0.15, HALF_PI)]
        factors = (1.0, 1.0, 1.0)
    else:
        rows = [(2.1 - 0.15 * f, 0.0), (1.9 - 0.17 * 2.0 * f, 0.0), (1.25 - 0.11 * 3.0 * f, 0.0)]
        factors = (1.0, 1.0, 1.0)
        if activity == "jumping_fixed_seats":
            rows = rows[:2]
        else:
            share = min(1.0, max(0.0, (people - 5.0) / 45.0))
            factors = tuple(1.0 + (c - 1.0) * share for c in COORDINATION[coordination])
    return [(a * PERSON * people * c, p) for (a, p), c in zip(rows, factors, strict=False)]


def _formula(v, ctx):
    activity = v["activity"]
    low, high, order = ACTIVITIES[activity]
    coordination = v["coordination"]
    if activity == "jumping_no_seats" and coordination is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the coordination of the crowd is needed for jumping without seats. No result is returned.",
            hint="Give coordination as high, medium or low. High is on the safe side.",
        )
    fn, damping = v["natural_frequency"], v["damping"] / 100.0
    mean, square = MODES[v["mode"]]
    mass = square * v["floor_mass"] * v["floor_area"]
    if v["load_frequency"] is None:
        tries = sweep(low, high, fn, order)
    else:
        f = v["load_frequency"]
        if not low * (1 - 1e-9) <= f <= high * (1 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the standard gives {low:g} to {high:g} Hz for this activity. No result is returned.",
                hint="Choose a load frequency in the range, or leave it out to search for the worst one.",
            )
        tries = [f]

    def respond(f):
        parts = []
        for i, (force, phase) in enumerate(_terms(activity, f, v["people"], coordination), start=1):
            a, lag = term_response(mean * force, mass, damping, i * f / fn)
            parts.append((a, phase + lag))
        return parts

    ranked = sorted(((sum(a for a, _ in respond(f)), f) for f in tries), reverse=True)
    best, worst = -1.0, tries[0]
    for bound, f in ranked:
        if bound <= best:
            break
        peak = peak_of_sum(respond(f))
        if peak > best:
            best, worst = peak, f
    parts = respond(worst)
    forces = _terms(activity, worst, v["people"], coordination)
    out = {
        "acceleration": best,
        "worst_frequency": worst,
        "modal_mass": mass,
        "largest_term": float(max(range(len(parts)), key=lambda k: parts[k][0]) + 1),
    }
    for i, ((a, _), (force, _)) in enumerate(zip(parts, forces, strict=True), start=1):
        out[f"acceleration_{i}"] = a
        out[f"force_{i}"] = force / 1e3
    if v["acceleration_limit"] is not None:
        out["ratio"] = best / v["acceleration_limit"]
        if out["ratio"] > 1.0 + 1e-9:
            ctx.warn("limit_exceeded", f"The peak acceleration is {out['ratio']:.2f} times your limit.")
    if order * high >= fn >= low:
        ctx.warn(
            "resonance", "A term of the load can reach the natural frequency, so the result depends on the damping."
        )
    if best > 9.81:
        ctx.warn(
            "above_gravity", "The result is above gravity. The floor is not suitable; the linear model no longer holds."
        )
    if activity in ("jumping_no_seats", "jumping_fixed_seats") and v["people"] / v["floor_area"] > 6.0:
        ctx.warn("crowd_density", "This is more than 6 people per square metre, the most in table 12.1.3.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Floor vibration from dancing, sport and crowds (GB/T 51228 loads)",
        version="1.0.0",
        summary=(
            "Peak acceleration of a floor under dancing, aerobics, a concert, a match or a walking crowd. The loads are "
            "those of GB/T 51228-2017; the floor is one damped mode, searched for the worst load frequency."
        ),
        keywords=(
            "rhythmic activity floor vibration",
            "dance floor vibration",
            "gym aerobics floor acceleration",
            "concert crowd jumping load",
            "stadium stand vibration",
            "walking crowd vibration",
            "跳舞 健身 楼盖振动",
            "有节奏运动 振动荷载",
            "人群荷载 楼板加速度",
        ),
        inputs=(
            Param(
                "activity",
                "Concert or match; dancing, aerobics or other jumping with or without fixed seats; or a walking crowd.",
                kind="choice",
                choices=tuple(ACTIVITIES),
            ),
            Param("people", "Number of people taking part, spread evenly over the floor.", symbol="N", hard_min=1.0),
            Param(
                "coordination",
                "How well the people keep time, for jumping without seats.",
                kind="choice",
                choices=tuple(COORDINATION),
                required=False,
            ),
            Param(
                "natural_frequency",
                "Vertical natural frequency of the floor with the people on it.",
                unit="Hz",
                symbol="f_n",
                hard_max=100.0,
                **_POS,
            ),
            Param("damping", "Damping ratio of the floor.", unit="percent", symbol="ζ", hard_max=30.0, **_POS),
            Param("floor_area", "Area of the floor panel that moves.", unit="m^2", symbol="A", **_POS),
            Param("floor_mass", "Mass of the floor with what stands on it.", unit="kg/m^2", symbol="m", **_POS),
            Param(
                "mode",
                "Shape of the movement: beam for a one-way floor, panel for a floor held on four sides.",
                kind="choice",
                choices=tuple(MODES),
                default="beam",
                default_reason="Beams between two supports are the usual steel floor.",
            ),
            Param(
                "load_frequency",
                "Load frequency. Leave out to search the whole range of the standard for the worst one.",
                unit="Hz",
                symbol="f",
                required=False,
                **_POS,
            ),
            Param(
                "acceleration_limit",
                "Your limit for the peak acceleration. The standard for the loads gives none.",
                unit="m/s**2",
                symbol="a_lim",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("acceleration", "Peak acceleration at the middle of the floor.", "m/s**2", "a_max"),
            Output("ratio", "Acceleration over your limit.", "1"),
            Output("worst_frequency", "Load frequency that gives this peak.", "Hz", "f"),
            Output("largest_term", "Number of the load term with the largest response.", "1", "i"),
            Output("modal_mass", "Mass of the mode.", "kg", "M", intermediate=True),
            Output("force_1", "Load amplitude of the first term.", "kN", "F_1", intermediate=True),
            Output("force_2", "Load amplitude of the second term.", "kN", "F_2", intermediate=True),
            Output("force_3", "Load amplitude of the third term.", "kN", "F_3", intermediate=True),
            Output("acceleration_1", "Acceleration from the first term.", "m/s**2", "a_1", intermediate=True),
            Output("acceleration_2", "Acceleration from the second term.", "m/s**2", "a_2", intermediate=True),
            Output("acceleration_3", "Acceleration from the third term.", "m/s**2", "a_3", intermediate=True),
        ),
        formulas=(
            "F_i = α_i·Q·N·C_i   (walking: α_i·Q·√N)",
            "a_i = (c_1·F_i/M)·r_i²/√((1 − r_i²)² + (2ζ·r_i)²)",
            "r_i = i·f/f_n",
            "M = c_2·m·A",
            "a_max = max |Σ a_i·sin(2π·i·f·t − φ_i − θ_i)|",
        ),
        assumptions=(
            "One person weighs 600 N.",
            "The floor moves in one sine-shaped mode: c_1 = 2/π, c_2 = 1/2 for a beam and 4/π², 1/4 for a panel.",
            "The activity lasts long enough for a steady state.",
            "Between 5 and 50 people the coordination factor is interpolated.",
        ),
        limitations=(
            "Higher modes, the change of the mode with the crowd, and neighbouring rooms are not covered.",
            "The people are not added to the mass; include them in floor_mass if they stay on the floor.",
            "People at rest or in motion add damping that is not counted, so a result at resonance is on the high side.",
            "Strength under the dynamic load must be checked apart.",
            "No comfort limit is given. JGJ 3 sends dance halls, gyms and concert halls to other standards.",
        ),
        sources=(GBT_51228, MODE_THEORY),
        related=("mechanical/G-8101", "mechanical/G-8102", "mechanical/G-8110"),
        formula=_formula,
    )
)
