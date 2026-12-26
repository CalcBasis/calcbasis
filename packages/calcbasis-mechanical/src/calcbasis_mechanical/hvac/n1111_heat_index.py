"""mechanical/N-1111 — heat index."""

from __future__ import annotations

from calcbasis import Calculation, Output, Source, register

from ._common import COMFORT_CODE, degrees, share

CALC_ID = "mechanical/N-1111"


METPY = Source(
    title="MetPy 1.7.1, function heat_index",
    publisher="Unidata (open source, BSD licence)",
    license_status="open_license",
    section="metpy.calc.heat_index",
    url="https://pypi.org/project/MetPy/1.7.1/",
    note="Read for the regression of Rothfusz (1990), the simple formula below 79 °F and the two corrections of the "
    "National Weather Service, whose own page was not read. Its documented examples are verification cases.",
)
LEVELS = (27.0, 32.0, 41.0, 54.0)


def _index(f: float, r: float) -> float:
    if f <= 40.0:
        return f
    simple = 1.1 * f - 10.3 + 0.047 * r
    if simple < 79.0:
        return simple
    hi = (
        -42.379
        + 2.04901523 * f
        + 10.14333127 * r
        - 0.22475541 * f * r
        - 6.83783e-3 * f**2
        - 5.481717e-2 * r**2
        + 1.22874e-3 * f**2 * r
        + 8.5282e-4 * f * r**2
        - 1.99e-6 * f**2 * r**2
    )
    if r <= 13.0 and 80.0 <= f <= 112.0:
        hi -= (13.0 - r) / 4.0 * ((17.0 - abs(f - 95.0)) / 17.0) ** 0.5
    elif r > 85.0 and 80.0 <= f <= 87.0:
        hi += 0.02 * (r - 85.0) * (87.0 - f)
    return hi


def _formula(v, ctx):
    ta = v["air_temperature"]
    hi = (_index(1.8 * ta + 32.0, 100.0 * v["relative_humidity"]) - 32.0) / 1.8
    if hi > 60.0:
        ctx.warn("beyond_the_data", "Such a high value lies outside the data behind the regression.")
    return {"heat_index": hi, "excess": hi - ta, "level": float(sum(hi >= x for x in LEVELS))}


register(
    Calculation(
        id=CALC_ID,
        name="Heat index: how hot humid air feels",
        version="1.0.0",
        summary=(
            "Apparent temperature in the shade from the air temperature and the relative humidity, by the "
            "regression of Rothfusz with the corrections of the United States weather service."
        ),
        keywords=(
            "heat index",
            "apparent temperature",
            "feels like temperature",
            "Rothfusz regression",
            "humid heat danger",
            "体感温度",
            "热指数",
            "闷热指数",
        ),
        inputs=(
            degrees(
                "air_temperature",
                "Temperature of the air in the shade.",
                "t_a",
                0.0,
                60.0,
                soft_max=50.0,
                range_reason="the regression rests on values up to about 50 °C",
            ),
            share("relative_humidity", "Relative humidity of the air.", "RH"),
        ),
        outputs=(
            Output("heat_index", "Apparent temperature.", "degC", "t_HI"),
            Output("excess", "Apparent temperature minus air temperature.", "delta_degC", "Δt_a"),
            Output(
                "level",
                (
                    "Danger: 0 none, 1 caution (27 °C), 2 extreme caution (32 °C), 3 danger (41 °C), 4 extreme danger (54 "
                    "°C)."
                ),
                "1",
                "n_H",
            ),
        ),
        formulas=(
            "F = 1.8·t_a + 32, R = 100·RH",
            "HI = 1.1·F − 10.3 + 0.047·R (when this is below 79)",
            (
                "HI = −42.379 + 2.04901523·F + 10.14333127·R − 0.22475541·F·R − 6.83783·10⁻³·F² − 5.481717·10⁻²·R² + "
                "1.22874·10⁻³·F²·R + 8.5282·10⁻⁴·F·R² − 1.99·10⁻⁶·F²·R²"
            ),
            "HI − (13 − R)/4·√[(17 − |F − 95|)/17] (R ≤ 13, 80 ≤ F ≤ 112)",
            "HI + 0.02·(R − 85)·(87 − F) (R > 85, 80 ≤ F ≤ 87)",
            "t_HI = (HI − 32)/1.8",
        ),
        assumptions=("A person who walks slowly in the shade in light clothing with a light wind.",),
        limitations=(
            "Sun, strong wind and hard work are not part of it: use mechanical/N-1110 for work.",
            ("Extreme heat with high humidity lies outside the values behind the regression, which then runs away."),
        ),
        sources=(
            METPY,
            COMFORT_CODE,
        ),
        related=(
            "mechanical/N-1110",
            "mechanical/N-1101",
        ),
        formula=_formula,
    )
)
