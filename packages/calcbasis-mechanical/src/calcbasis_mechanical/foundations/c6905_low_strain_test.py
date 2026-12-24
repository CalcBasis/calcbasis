"""mechanical/C-6905 — Low strain pile test: wave speed and depth of a defect (JGJ 106)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj106, positive

CALC_ID = "mechanical/C-6905"
SCOPE = "Follows JGJ 106-2014, 8.4."


def _formula(v, ctx):
    rows, speed = v["piles"] or [], v["wave_speed"]
    if not rows and speed is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the wave speed is missing.",
            hint="Give piles with known length and clear echo, or wave_speed.",
        )
    result, mean = {}, speed
    if rows:
        each = [2000.0 * r["length"] / r["echo_time"] for r in rows]
        mean = sum(each) / len(each)
        far = 100.0 * max(abs(c - mean) for c in each) / mean
        result |= {"mean_speed": mean, "largest_deviation": far, "lowest_speed": min(each), "highest_speed": max(each)}
        if len(rows) < 5:
            ctx.warn("few_piles", f"The standard asks for at least 5 sound piles; {len(rows)} are given.")
        if far > 5.0 * (1.0 + 1e-9):
            ctx.warn(
                "scatter",
                f"One pile lies {far:.3g} % off the mean. Up to 5 % is accepted: check its length and its echo.",
            )
        if speed is not None:
            mean = speed
    result["used_speed"] = mean
    time, gap = v["defect_time"], v["defect_frequency_step"]
    if time is not None and gap is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give the echo of the defect once, as a time or as a frequency.",
            hint="Leave out defect_time or defect_frequency_step.",
        )
    if time is not None or gap is not None:
        depth = mean * time / 2000.0 if time is not None else mean / (2.0 * gap)
        error = depth * v["speed_error"] / 100.0
        result |= {"defect_depth": depth, "depth_error": error}
        length = v["pile_length"]
        if length is not None:
            result["depth_share"] = 100.0 * depth / length
            if depth > length * (1.0 + 1e-9):
                ctx.warn(
                    "below_tip",
                    f"The echo comes from {depth:.4g} m, below the tip at {length:.4g} m. Check the wave speed and the length of the pile.",
                )
    if v["pile_length"] is not None:
        result |= {
            "expected_time": 2000.0 * v["pile_length"] / mean,
            "expected_frequency_step": mean / (2.0 * v["pile_length"]),
        }
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Low strain pile test: wave speed and depth of a defect (JGJ 106)",
        version="1.0.0",
        summary="Mean wave speed in the concrete from the echoes of sound piles, and the depth of a defect from its echo in time or from the peaks in frequency, with the error from the wave speed, to JGJ 106-2014, 8.4.",
        keywords=(
            "桩的缺陷位置",
            "桩的缺陷在多深",
            "how deep is a crack in a pile",
            "low strain test",
            "pile integrity test",
            "PIT",
            "sonic echo",
            "wave speed",
            "defect depth",
            "pile length",
            "reflection",
            "低应变法",
            "低应变检测",
            "桩身完整性",
            "桩身波速",
            "缺陷位置",
            "反射波法",
            "桩底反射",
            "幅频曲线",
            "JGJ 106",
        ),
        inputs=(
            Param(
                "piles",
                "Sound piles of the same kind with a clear echo from the tip, to find the wave speed.",
                kind="table",
                min_rows=1,
                max_rows=50,
                required=False,
                fields=(
                    Param(
                        "length",
                        "Length of the pile below the sensor.",
                        unit="m",
                        symbol="L_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "echo_time",
                        "Time from the first peak to the peak of the echo from the tip.",
                        unit="ms",
                        symbol="ΔT_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            positive(
                "wave_speed",
                "Wave speed of the pile with the defect, if it is known. Without it the mean of the table is used.",
                "m/s",
                "c_x",
                False,
            ),
            positive(
                "defect_time", "Time from the first peak to the peak of the echo from the defect.", "ms", "Δt_x", False
            ),
            positive(
                "defect_frequency_step",
                "Distance of neighbouring peaks in the frequency curve that belong to the defect.",
                "Hz",
                "Δf'",
                False,
            ),
            Param(
                "speed_error",
                "Possible error of the wave speed.",
                unit="percent",
                symbol="e_c",
                hard_min=0.0,
                hard_max=50.0,
                required=False,
                default=5.0,
                default_reason="scatter that the standard accepts",
            ),
            positive("pile_length", "Length of the tested pile below the sensor.", "m", "L", False),
        ),
        outputs=(
            Output("defect_depth", "Depth of the defect below the sensor.", "m", "x"),
            Output("depth_error", "Error of that depth from the wave speed.", "m", "Δx"),
            Output("mean_speed", "Mean wave speed of the table.", "m/s", "c_m"),
            Output("largest_deviation", "Largest deviation from the mean.", "percent", "e_m"),
            Output("lowest_speed", "Lowest wave speed.", "m/s", "c_min"),
            Output("highest_speed", "Highest wave speed.", "m/s", "c_max"),
            Output("used_speed", "Wave speed used for the depth.", "m/s", "c"),
            Output("depth_share", "Depth of the defect over the length of the pile.", "percent", "r_x"),
            Output("expected_time", "Time at which the echo of the tip should come.", "ms", "ΔT"),
            Output("expected_frequency_step", "Distance of the peaks for the tip.", "Hz", "Δf"),
        ),
        formulas=(
            "c_i = 2·L_i/ΔT_i, c_m = Σ c_i/n",
            "c = c_x, or c_m without it",
            "x = c·Δt_x/2, or x = c/(2·Δf')",
            "Δx = x·e_c",
            "ΔT = 2·L/c, Δf = c/(2·L)",
        ),
        assumptions=(
            "The wave runs with one speed along the whole pile.",
            "Time and frequency belong to the same echo; the first peaks are read at the top of the peaks.",
        ),
        limitations=(
            SCOPE,
            "The test does not tell the size of the defect. The class of the pile follows from Table 8.4.3 with the whole signal.",
            "Reading errors of time and frequency add to the error shown.",
            "Not for piles with several changes of section, or so long that no echo of the tip comes back.",
            "From a frequency curve take the wave speed as 2·L·Δf; enter echo_time as 1000/Δf.",
        ),
        sources=(jgj106("8.4.1 and 8.4.2, with the explanation", "Wave speed, depth of the defect and its error."),),
        related=(
            "mechanical/C-6903",
            "mechanical/C-6901",
            "mechanical/C-6904",
        ),
        formula=_formula,
    )
)
