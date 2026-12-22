"""Shared sources, inputs and life arithmetic of linear guides and ball splines (M-35xx)."""

from __future__ import annotations

from calcbasis import Param, Source

from ._drive import positive
from ._strength import need, optional

THK_LIFE = Source(
    title="THK General Catalog, Point of Selection: Calculating the Nominal Life",
    publisher="THK Co., Ltd.",
    license_status="method_cited",
    section="B0-10, formulas 1 to 4, tables 1 and 2",
    url="https://tech.thk.com/en/products/pdf/en_b00_010.pdf",
    note="Read for the life formulas of ball and roller guides and for the four factors. The charts of the hardness and temperature factors are "
    "not reproduced.",
)


def _share(name: str, text: str, symbol: str, reason: str) -> Param:
    return Param(
        name,
        text,
        symbol=symbol,
        default=1.0,
        default_reason=reason,
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=1.0,
        range_reason="this factor only lowers the load rating",
    )


CONTACT = _share(
    "contact_factor",
    "Factor for carriages or nuts pushed close together. The source gives 0.81 for two, 0.72 for three and 0.66 for four.",
    "f_C",
    "one carriage alone",
)
TEMPERATURE = _share("temperature_factor", "Factor for more than 100 °C, from the maker.", "f_T", "below 100 °C")
LOAD = Param(
    "load_factor",
    "Factor for vibration and shocks. The source gives 1 to 1.2 up to 0.25 m/s, 1.2 to 1.5 up to 1 m/s, 1.5 to 2 up to 2 m/s and 2 to 3.5 above.",
    symbol="f_W",
    default=1.0,
    default_reason="slow and without vibration",
    hard_min=1.0,
)
FACTORS = (
    _share(
        "hardness_factor",
        "Factor for raceways softer than 58 HRC, from the maker.",
        "f_H",
        "raceways with 58 to 64 HRC",
    ),
    TEMPERATURE,
    CONTACT,
    LOAD,
)
STROKES = (
    optional("stroke", "Length of one stroke.", "mm", "s"),
    optional("cycles_per_minute", "Double strokes (there and back) per minute.", "1/min", "n"),
    positive(
        "carriage_length", "Length of the carriage or nut, to check for short strokes.", "mm", "l_c", required=False
    ),
)


def hours(calc_id: str, v, life: float) -> dict:
    """Mean speed in m/min and life in hours, where the strokes are given."""
    if v["stroke"] is None and v["cycles_per_minute"] is None:
        return {}
    need(calc_id, v, "the life in hours", "stroke", "cycles_per_minute")
    speed = 2.0 * v["stroke"] / 1e3 * v["cycles_per_minute"]
    return {"mean_speed": speed, "life_hours": life * 1e3 / (60.0 * speed)}


def short_stroke(ctx, v) -> None:
    if v["stroke"] is not None and v["carriage_length"] is not None and v["stroke"] <= 2.0 * v["carriage_length"]:
        ctx.warn("short_stroke", "The stroke is not longer than twice the carriage; the life formula may not apply.")
