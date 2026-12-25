"""mechanical/H-2206 — freezing and thawing index."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, temperature
from ._ground import UFC_COLD

CALC_ID = "mechanical/H-2206"


SUM = own(
    "Sum of degree-days",
    "The definition of the index as the integral of the temperature below or above freezing, worked out for a table and "
    "for a sine wave.",
)
YEAR = 365.0


def _formula(v, ctx):
    rows, mean, swing, zero = v["periods"], v["annual_mean"], v["amplitude"], v["freezing_point"]
    wave = mean is not None and swing is not None
    if bool(rows) == wave or (rows and (mean is not None or swing is not None)):
        raise CalcError(
            "missing_input", f"{CALC_ID}: give either periods, or annual_mean with amplitude.", hint="Not both."
        )
    if rows:
        frost = sum(r["days"] * max(zero - r["mean_temperature"], 0.0) for r in rows)
        thaw = sum(r["days"] * max(r["mean_temperature"] - zero, 0.0) for r in rows)
        season = sum(r["days"] for r in rows if r["mean_temperature"] < zero)
        warm = sum(r["days"] for r in rows if r["mean_temperature"] > zero)
        mean = sum(r["days"] * r["mean_temperature"] for r in rows) / sum(r["days"] for r in rows)
    else:
        above = mean - zero
        if abs(above) >= swing:
            phase = 0.0 if above >= 0.0 else math.pi
        else:
            phase = math.acos(above / swing)
        frost = max(YEAR / math.pi * (swing * math.sin(phase) - above * phase), 0.0)
        thaw, season = max(frost + YEAR * above, 0.0), YEAR * phase / math.pi
        warm = YEAR - season
    out = {
        "freezing_index": frost,
        "thawing_index": thaw,
        "freezing_season": season,
        "thawing_season": warm,
        "mean_temperature": mean,
    }
    if v["freezing_factor"] is not None:
        out["surface_freezing_index"] = v["freezing_factor"] * frost
    if v["thawing_factor"] is not None:
        out["surface_thawing_index"] = v["thawing_factor"] * thaw
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Freezing and thawing index from mean temperatures",
        version="1.0.0",
        summary=(
            "Sum of degrees below and above 0 °C over a year or a season from monthly or daily means, or from the "
            "yearly mean and amplitude, the length of both seasons, and the index of a snow, pavement or soil "
            "surface."
        ),
        keywords=(
            "freezing index degree days",
            "thawing index",
            "freezing degree-days",
            "surface n-factor",
            "air freezing index monthly temperatures",
            "冻结指数",
            "融化指数",
            "负积温",
            "冻结度日",
            "地表修正系数",
            "n系数",
        ),
        inputs=(
            Param(
                "periods",
                "Periods in their order, such as months, with their mean air temperature.",
                kind="table",
                fields=(
                    positive("days", "Length of the period.", "day", "τ_j"),
                    temperature("mean_temperature", "Mean air temperature of the period.", "t_j"),
                ),
                min_rows=1,
                max_rows=366,
                required=False,
            ),
            temperature(
                "annual_mean", "Mean air temperature of the year, instead of the table.", "t_m", required=False
            ),
            Param(
                "amplitude",
                "Half the swing of the yearly sine wave of daily means.",
                unit="delta_degC",
                symbol="A",
                hard_min=0.0,
                required=False,
            ),
            temperature(
                "freezing_point",
                "Temperature at which the ground freezes.",
                "t_0",
                default=0.0,
                default_reason="fresh water",
            ),
            Param(
                "freezing_factor",
                "Freezing index of the surface over that of the air (n-factor).",
                unit="1",
                symbol="n_f",
                hard_min=0.0,
                hard_max=5.0,
                required=False,
            ),
            Param(
                "thawing_factor",
                "Thawing index of the surface over that of the air (n-factor).",
                unit="1",
                symbol="n_t",
                hard_min=0.0,
                hard_max=5.0,
                required=False,
            ),
        ),
        outputs=(
            Output("freezing_index", "Freezing index of the air.", "K*day", "I_f"),
            Output("thawing_index", "Thawing index of the air.", "K*day", "I_t"),
            Output("freezing_season", "Length of the freezing season.", "day", "τ_f"),
            Output("thawing_season", "Length of the thawing season.", "day", "τ_t"),
            Output("mean_temperature", "Mean air temperature over the whole time.", "degC", "t_y"),
            Output("surface_freezing_index", "Freezing index of the surface.", "K*day", "I_sf"),
            Output("surface_thawing_index", "Thawing index of the surface.", "K*day", "I_st"),
        ),
        formulas=(
            "table: I_f = Σ τ_j·max(t_0 − t_j, 0), I_t = Σ τ_j·max(t_j − t_0, 0)",
            "table: τ_f = Σ τ_j with t_j < t_0, τ_t = Σ τ_j with t_j > t_0, t_y = Σ τ_j·t_j/Σ τ_j",
            "sine: φ = arccos((t_m − t_0)/A) (0 to π), τ_f = 365 days·φ/π, τ_t = 365 days − τ_f, t_y = t_m",
            "sine: I_f = 365 days/π·(A·sin φ − (t_m − t_0)·φ), I_t = I_f + 365 days·(t_m − t_0)",
            "I_sf = n_f·I_f, I_st = n_t·I_t",
        ),
        assumptions=(
            (
                "Inside each period the temperature does not cross the freezing point, or crosses it so little that "
                "the mean will do."
            ),
            "The sine wave stands for the daily means of a year of 365 days.",
        ),
        limitations=(
            "Months in which frost and thaw alternate give too low an index: use daily means there.",
            (
                "For design take cold winters, such as the coldest in ten or the mean of the three coldest in thirty, "
                "as the code asks."
            ),
            (
                "The factor of the surface depends on snow, sun, wind and cover and has to come from local records or "
                "a code."
            ),
        ),
        sources=(
            SUM,
            UFC_COLD,
        ),
        related=(
            "mechanical/H-2204",
            "mechanical/H-2205",
            "mechanical/H-2203",
        ),
        formula=_formula,
    )
)
