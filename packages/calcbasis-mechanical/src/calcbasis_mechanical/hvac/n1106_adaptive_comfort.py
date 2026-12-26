"""mechanical/N-1106 — adaptive comfort temperature."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import COMFORT_CODE, NPTEL_COMFORT, scope_error

CALC_ID = "mechanical/N-1106"


RELATIONS = {"ashrae_55": (0.31, 17.8, 33.5), "en_16798": (0.33, 18.8, 30.0), "humphreys": (0.534, 12.9, None)}
BANDS = {
    "ashrae_55": (("narrow", 2.5, 2.5), ("medium", 3.5, 3.5)),
    "en_16798": (("narrow", 3.0, 2.0), ("medium", 4.0, 3.0), ("wide", 5.0, 4.0)),
    "humphreys": (),
}


def _formula(v, ctx):
    method, days = v["method"], v["daily_means"]
    if (v["running_mean"] is None) == (not days):
        raise CalcError(
            "missing_input" if not days else "invalid_value",
            f"{CALC_ID}: give either running_mean or daily_means.",
            hint="One of the two describes the weather of the last days.",
        )
    if days:
        weights = [v["decay"] ** i for i in range(len(days))]
        mean = sum(a * day["temperature"] for a, day in zip(weights, days, strict=True)) / sum(weights)
    else:
        mean = v["running_mean"]
    slope, start, top = RELATIONS[method]
    if top is not None and not 10.0 <= mean <= top:
        raise scope_error(
            CALC_ID,
            f"the running mean of {mean:.4g} °C is outside 10 to {top:g} °C.",
            "Outside this range the rooms are heated or cooled: use mechanical/N-1101.",
        )
    comfort = slope * mean + start
    out = {"comfort_temperature": comfort, "running_mean_result": mean}
    to, velocity = v["operative_temperature"], v["air_velocity"]
    rise = 0.0
    if to is not None and to >= 25.0:
        rise = next((r for limit, r in ((1.2, 2.2), (0.9, 1.8), (0.6, 1.2)) if velocity >= limit), 0.0)
    if method != "humphreys":
        out["cooling_effect"] = rise
    for name, below, above in BANDS[method]:
        out["lower_" + name], out["upper_" + name] = comfort - below, comfort + above + rise
    if to is not None:
        out["deviation"] = to - comfort
        if BANDS[method]:
            _, below, above = BANDS[method][-1]
            if not comfort - below <= to <= comfort + above + rise:
                ctx.warn("outside_limits", "The operative temperature is outside the widest limits of the method.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Comfort temperature of buildings without cooling (adaptive)",
        version="1.0.0",
        summary=(
            "Indoor temperature that people accept in naturally ventilated buildings from the running mean of the "
            "outdoor temperature, with the limits of ASHRAE 55 or EN 16798-1, or the relation of Humphreys."
        ),
        keywords=(
            "adaptive thermal comfort",
            "running mean outdoor temperature",
            "naturally ventilated building comfort",
            "ASHRAE 55 adaptive model",
            "EN 16798-1 categories",
            "free running building",
            "overheating limit",
            "适应性热舒适",
            "自然通风建筑舒适温度",
            "室外滑动平均温度",
            "过热判断",
        ),
        inputs=(
            Param(
                "method",
                "Relation between outdoors and indoors.",
                kind="choice",
                choices=("ashrae_55", "en_16798", "humphreys"),
                default="ashrae_55",
                default_reason="covers the widest range outdoors",
            ),
            Param(
                "running_mean",
                "Running mean of the outdoor temperature; for humphreys the outdoor temperature. Give this or the daily means.",
                unit="degC",
                symbol="t_rm",
                required=False,
            ),
            Param(
                "daily_means",
                "Mean outdoor temperature of the last days, yesterday first.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=31,
                fields=(Param("temperature", "Mean of the day.", unit="degC", symbol="t_di"),),
            ),
            Param(
                "decay",
                "Weight of each day against the day after it.",
                unit="1",
                symbol="α_r",
                hard_min=0.0,
                hard_max=1.0,
                hard_min_exclusive=True,
                default=0.8,
                default_reason="usual value of EN 16798-1",
            ),
            Param(
                "operative_temperature",
                "Operative temperature of the room, to compare with the limits.",
                unit="degC",
                symbol="t_o",
                hard_min=0.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "air_velocity",
                "Velocity of the air at the person: from 0.6 m/s it raises the upper limits.",
                unit="m/s",
                symbol="v_a",
                hard_min=0.0,
                hard_max=2.0,
                default=0.1,
                default_reason="still air",
            ),
        ),
        outputs=(
            Output("comfort_temperature", "Operative temperature at which people feel comfortable.", "degC", "t_n"),
            Output("running_mean_result", "Running mean outdoors that was used.", "degC", "t_m"),
            Output(
                "lower_narrow",
                "Lower limit of the narrow band: 90 % acceptance (ASHRAE), category I (EN).",
                "degC",
                "t_L1",
            ),
            Output("upper_narrow", "Upper limit of the narrow band.", "degC", "t_U1"),
            Output(
                "lower_medium",
                "Lower limit of the next band: 80 % acceptance (ASHRAE), category II (EN).",
                "degC",
                "t_L2",
            ),
            Output("upper_medium", "Upper limit of the next band.", "degC", "t_U2"),
            Output("lower_wide", "Lower limit of category III (EN).", "degC", "t_L3"),
            Output("upper_wide", "Upper limit of category III (EN).", "degC", "t_U3"),
            Output("cooling_effect", "Rise of the upper limits by moving air.", "delta_degC", "Δt_v"),
            Output("deviation", "Operative temperature minus the comfort temperature.", "delta_degC", "Δt_n"),
        ),
        formulas=(
            "t_m = Σ α_r^(i−1)·t_di/Σ α_r^(i−1), or t_m = t_rm",
            "t_n = 0.31·t_m + 17.8 (ASHRAE 55), 0.33·t_m + 18.8 (EN 16798-1), 0.534·t_m + 12.9 (Humphreys)",
            "t_L = t_n − 2.5, t_n − 3.5 (ASHRAE 55); t_n − 3, t_n − 4, t_n − 5 (EN 16798-1)",
            (
                "t_U = t_n + 2.5 + Δt_v, t_n + 3.5 + Δt_v (ASHRAE 55); t_n + 2 + Δt_v, t_n + 3 + Δt_v, t_n + 4 + Δt_v "
                "(EN 16798-1)"
            ),
            "Δt_v = 1.2 (0.6 m/s), 1.8 (0.9 m/s), 2.2 K (1.2 m/s), for t_o ≥ 25 °C",
            "Δt_n = t_o − t_n",
        ),
        assumptions=(
            (
                "People can open windows and choose their clothing, sit or do light work, and the building is not "
                "cooled."
            ),
        ),
        limitations=(
            (
                "ASHRAE 55 covers running means from 10 to 33.5 °C, EN 16798-1 from 10 to 30 °C; outside no result is "
                "given."
            ),
            "The relation of Humphreys comes from hot countries and has no limits of its own.",
            "The constants of the two standards were read in an open source library, not in the standards.",
            "For cooled or heated rooms use mechanical/N-1101.",
        ),
        sources=(
            COMFORT_CODE,
            NPTEL_COMFORT,
        ),
        related=(
            "mechanical/N-1101",
            "mechanical/N-1104",
        ),
        formula=_formula,
    )
)
