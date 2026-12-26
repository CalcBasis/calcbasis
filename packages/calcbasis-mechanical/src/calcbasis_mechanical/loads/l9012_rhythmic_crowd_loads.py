"""mechanical/L-9012 — dynamic load of rhythmic crowds, Structural Commentaries to the NBC of Canada 2020, D."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-9012"
# weight of participants in kPa, dynamic coefficients of the harmonics, factor K, range of the step frequency in Hz
ACTIVITIES = {
    "dancing": (0.6, (0.5, 0.05), 1.7, (1.5, 2.7)),
    "concert_or_sports_seated": (1.5, (0.25, 0.05), 1.7, (1.5, 2.7)),
    "concert_without_seats": (1.5, (0.40, 0.15), 1.7, (1.5, 2.7)),
    "aerobics": (0.2, (1.5, 0.6, 0.1), 2.0, (2.0, 2.75)),
}


def _formula(v, ctx):
    people, alphas, k, (low, high) = ACTIVITIES[v["activity"]]
    if v["participant_weight"] is not None:
        people = v["participant_weight"]
    step, own, beta = v["step_frequency"], v["floor_frequency"], v["damping"]
    if not low <= step <= high:
        ctx.warn("step_frequency", f"The coefficients are for step frequencies of {low:g} to {high:g} Hz.")
    total = v["floor_weight"] + people
    accelerations, static, needed = [], 0.0, 0.0
    for i, alpha in enumerate(alphas, start=1):
        ratio = own / (i * step)
        accelerations.append(1.3 * alpha * people / total / sqrt((ratio**2 - 1.0) ** 2 + (2.0 * beta * ratio) ** 2))
        inverse = 1.0 / ratio
        static += alpha * people / sqrt((1.0 - inverse**2) ** 2 + (2.0 * beta * inverse) ** 2)
        needed = max(needed, i * step * sqrt(1.0 + k / v["acceleration_limit"] * alpha * people / total))
        if abs(ratio - 1.0) < 0.1:
            ctx.warn("resonance", f"Harmonic {i} at {i * step:.3g} Hz is close to the frequency of the floor.")
    largest = sum(a**1.5 for a in accelerations) ** (2.0 / 3.0)
    if largest > v["acceleration_limit"]:
        ctx.warn("acceleration_too_large", f"{largest:.3g} g is above the limit of {v['acceleration_limit']:g} g.")
    out = {
        "peak_acceleration": largest,
        "equivalent_static_load": static,
        "total_load": total + static,
        "least_floor_frequency": needed,
        "participant_weight": people,
        "acceleration_1": accelerations[0],
        "acceleration_2": accelerations[1],
    }
    if len(accelerations) > 2:
        out["acceleration_3"] = accelerations[2]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rhythmic crowd loads on floors and stands",
        version="1.0.0",
        summary="Dynamic load of dancing, concerts, sports crowds and aerobics on a floor: acceleration of each harmonic, equivalent static load and the floor frequency that keeps the acceleration below a limit, to the Canadian structural commentaries.",
        keywords=(
            "rhythmic activities",
            "crowd dynamic load",
            "jumping load",
            "dancing floor vibration load",
            "grandstand concert load",
            "aerobics dynamic coefficient",
            "equivalent static load crowd",
            "人群节奏荷载",
            "人群跳跃荷载",
            "看台动力荷载",
            "舞厅 楼盖 振动 荷载",
            "健身房 动力荷载",
        ),
        inputs=(
            Param(
                "activity",
                "Activity on the floor: dancing, concert or sports event with fixed seats, concert without seats, or aerobics (jumping).",
                kind="choice",
                choices=tuple(ACTIVITIES),
            ),
            Param(
                "floor_weight",
                "Weight of the floor with all it carries, without the participants.",
                unit="kPa",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_frequency",
                "Lowest natural frequency of the floor with its supports.",
                unit="Hz",
                symbol="f_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "step_frequency",
                "Step or jump frequency. Try the whole range: the worst is where a harmonic meets the floor.",
                unit="Hz",
                symbol="f_s",
                hard_min=1.0,
                hard_max=4.0,
            ),
            Param(
                "damping",
                "Damping ratio: 0.06 for concrete or composite floors full of people, 0.12 for light frames, half with few people.",
                symbol="β",
                default=0.06,
                default_reason="A concrete floor, or steel with a concrete deck, with many people.",
                hard_min=0.005,
                hard_max=0.3,
            ),
            Param(
                "acceleration_limit",
                "Acceptable acceleration in g: 0.004 to 0.007 offices and homes, 0.015 to 0.025 dining, 0.04 to 0.07 for the activity itself, 0.10 to 0.18 in a stadium.",
                symbol="a_0",
                default=0.05,
                default_reason="Within the range for a rhythmic area in an office or residential building.",
                hard_min=0.001,
                hard_max=1.0,
            ),
            Param(
                "participant_weight",
                "Weight of the participants spread over the span, when it differs from the table, such as dancing on part of the span.",
                unit="kPa",
                symbol="w_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("peak_acceleration", "Largest acceleration of all harmonics together, in g.", "1", "a_max"),
            Output("equivalent_static_load", "Static load with the effect of the dynamic load.", "kPa", "p_e"),
            Output("total_load", "Weight and equivalent static load, to compare with the design load.", "kPa", "p_t"),
            Output("least_floor_frequency", "Floor frequency needed for the acceleration limit.", "Hz", "f_min"),
            Output("participant_weight", "Weight of the participants used.", "kPa", "w_p", True),
            Output("acceleration_1", "Acceleration of the first harmonic, in g.", "1", "a_1", True),
            Output("acceleration_2", "Acceleration of the second harmonic, in g.", "1", "a_2", True),
            Output("acceleration_3", "Acceleration of the third harmonic, in g.", "1", "a_3", True),
        ),
        formulas=(
            "a_i = 1.3 α_i (w_p/w_t) / √[((f_n/(i f_s))² − 1)² + (2 β f_n/(i f_s))²], w_t = w_0 + w_p",
            "a_max = (Σ a_i^1.5)^(2/3)",
            "p_e = Σ α_i w_p / √[(1 − (i f_s/f_n)²)² + (2 β i f_s/f_n)²]",
            "f_min = max over i of i f_s √(1 + (K/a_0) α_i w_p/w_t), K = 2.0 for aerobics, else 1.7",
        ),
        assumptions=("At least 20 people act together.", "The floor answers in its lowest mode."),
        limitations=(
            "Walking, footbridges that sway sideways and single jumps are not covered.",
            "Fatigue from many cycles needs its own check.",
        ),
        sources=(
            Source(
                title="Structural Commentaries (User's Guide, NBC 2020: Part 4 of Division B), Commentary D",
                publisher="National Research Council of Canada",
                license_status="method_cited",
                section="Paragraphs 9 to 21, Tables D-2 to D-4, equations (1), (4), (5), (6)",
                note="Loading functions, acceleration, limits and equivalent static load. Read from the full text on Government of Canada Publications (publications.gc.ca).",
            ),
        ),
        related=("mechanical/G-8106", "mechanical/L-9002", "mechanical/L-9005"),
        formula=_formula,
    )
)
