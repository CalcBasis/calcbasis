"""mechanical/N-1110 — wet bulb globe temperature."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import COMFORT_CODE, scope_error

CALC_ID = "mechanical/N-1110"


def _formula(v, ctx):
    values, weights = [], []
    for i, row in enumerate(v["readings"], start=1):
        if row["natural_wet_bulb"] > row["globe"] + 1e-9:
            raise scope_error(
                CALC_ID, f"in reading {i} the wet bulb is warmer than the globe.", "The two may be exchanged."
            )
        value = 0.7 * row["natural_wet_bulb"]
        if v["sun"] == "yes":
            value += 0.2 * row["globe"] + 0.1 * row["air"]
        else:
            value += 0.3 * row["globe"]
        values.append(value)
        weights.append(row["weight"])
    mean = sum(a * b for a, b in zip(values, weights, strict=True)) / sum(weights)
    out = {"wbgt": mean, "highest": max(values)}
    if v["limit"] is not None:
        out["margin"] = v["limit"] - mean
        if out["margin"] < 0.0:
            ctx.warn("limit_exceeded", "The mean is above the limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wet bulb globe temperature (WBGT)",
        version="1.0.0",
        summary=(
            "Heat stress index for work in the heat from the natural wet bulb, the black globe and the air "
            "temperature, with or without sun, as a mean over several places or periods, and the margin to a "
            "limit."
        ),
        keywords=(
            "wet bulb globe temperature",
            "WBGT",
            "heat stress index",
            "work in hot places",
            "natural wet bulb temperature",
            "outdoor heat stress",
            "湿球黑球温度",
            "高温作业",
            "热应激",
            "WBGT指数",
        ),
        inputs=(
            Param(
                "readings",
                "Readings at one or more places or in one or more periods.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    Param(
                        "natural_wet_bulb",
                        "Wet bulb that is not shielded and not blown at.",
                        unit="degC",
                        symbol="t_nw",
                        hard_min=-10.0,
                        hard_max=60.0,
                    ),
                    Param("globe", "Black globe.", unit="degC", symbol="t_g", hard_min=-10.0, hard_max=120.0),
                    Param(
                        "air",
                        "Air temperature, shielded from radiation. It counts only with sun.",
                        unit="degC",
                        symbol="t_a",
                        hard_min=-10.0,
                        hard_max=80.0,
                    ),
                    Param(
                        "weight",
                        "Weight in the mean, for example minutes.",
                        unit="1",
                        symbol="w_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        default=1.0,
                        default_reason="all readings count the same",
                    ),
                ),
            ),
            Param(
                "sun",
                "Does the sun shine on the place?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="indoors or in the shade",
            ),
            Param(
                "limit",
                "Highest allowed WBGT for the work, from your rule.",
                unit="degC",
                symbol="t_lim",
                required=False,
            ),
        ),
        outputs=(
            Output("wbgt", "Wet bulb globe temperature, weighted mean of the readings.", "degC", "WBGT"),
            Output("highest", "Highest single value.", "degC", "WBGT_m"),
            Output("margin", "Limit minus the mean.", "delta_degC", "Δt_l"),
        ),
        formulas=(
            "WBGT_i = 0.7·t_nw + 0.3·t_g (no sun)",
            "WBGT_i = 0.7·t_nw + 0.2·t_g + 0.1·t_a (sun)",
            "WBGT = Σ w_i·WBGT_i/Σ w_i",
            "Δt_l = t_lim − WBGT",
        ),
        assumptions=("The globe has the usual 150 mm and is matt black.",),
        limitations=(
            "The natural wet bulb is not the one of a psychrometer: in still air and sun it is warmer.",
            (
                "The limit depends on the work rate, the clothing and on whether people are used to the heat. Take it "
                "from the rule that applies."
            ),
        ),
        sources=(COMFORT_CODE,),
        related=(
            "mechanical/N-1102",
            "mechanical/N-1111",
        ),
        formula=_formula,
    )
)
