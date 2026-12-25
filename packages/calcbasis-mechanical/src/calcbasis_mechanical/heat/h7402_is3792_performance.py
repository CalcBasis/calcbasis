"""mechanical/H-7402 — thermal performance index and shade factor to IS 3792."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, positive, scope_error, temperature
from ._is3792 import PART, ZONE, is3792, limits, sp41

CALC_ID = "mechanical/H-7402"


IS_INDEX = is3792(
    "Clauses 4.1, 4.3 and 8.1.1, tables 1, 2, 6 and 7",
    "Read for the index, its correction, its limits and the limits for windows.",
)
SP41_GAIN = sp41(
    "Clauses 4.2, 8.3 to 8.5, examples 12 and 14",
    "Read for the peak surface temperature, the peak heat gain, the heat gain of windows and the limit of the shade "
    "factor with air conditioning; the examples are used as verification cases.",
)


def _formula(v, ctx):
    if (v["index"] is None) == (v["peak_temperature"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: index or peak_temperature is needed, one of them.", hint="Give one."
        )
    index = v["index"] if v["index"] is not None else 12.5 * (v["peak_temperature"] - 30.0)
    corrected = (index - 50.0) * v["correction"] + 50.0
    if corrected < 0.0:
        raise scope_error(
            CALC_ID, "the inside surface stays below 30 °C, where the index has no meaning.", "No check is needed."
        )
    limit = limits(v["part"], v["zone"])["index"]
    if corrected > limit * (1.0 + 1e-9):
        ctx.warn("index_high", "The index is above the limit of table 2.")
    out = {
        "corrected_index": corrected,
        "largest_index": limit,
        "inside_surface": 30.0 + 0.08 * corrected,
        "peak_flux": 0.46 * corrected,
    }
    if v["area"] is not None:
        out["peak_heat"] = out["peak_flux"] * v["area"]
    shade, u = v["shade_factor"], v["window_transmittance"]
    if shade is not None and shade > (0.3 if v["cooling"] == "air_conditioned" else 0.5) + 1e-9:
        ctx.warn("shade_factor_high", "The shade factor of the window is above the limit.")
    if u is not None and u > 6.51 + 1e-9:
        ctx.warn("window_transmittance_high", "The transmittance of the window is above 6.51 W/(m²·K).")
    gain = (v["solar_gain"], v["temperature_difference"])
    if any(x is not None for x in gain):
        if None in (shade, u, *gain):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the gain of the window needs shade_factor, window_transmittance, solar_gain and temperature_difference.",
                hint="Give all four.",
            )
        out["window_gain"] = shade * gain[0] + u * gain[1]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal performance index and window shading to IS 3792 and SP 41",
        version="1.0.0",
        summary=(
            "Thermal performance index of a wall or roof in India from its highest inside temperature or its "
            "value in the tables, corrected for zone, direction and colour, with the peak heat gain, and the "
            "check of a window by its shade factor."
        ),
        keywords=(
            "thermal performance index TPI",
            "IS 3792 TPI",
            "shade factor window India",
            "SP 41 peak heat gain",
            "corrected TPI orientation",
            "roof heat gain India",
            "热工性能指数",
            "印度标准 IS 3792 遮阳",
            "窗遮阳系数 印度",
            "屋面内表面温度 指数",
            "SP 41",
        ),
        inputs=(
            PART,
            ZONE,
            positive(
                "index",
                "Index of the wall or roof from tables 3 to 5 of the guide; leave out if the temperature is given.",
                "%",
                "TPI",
                required=False,
            ),
            temperature(
                "peak_temperature",
                "Highest temperature of the inside surface; leave out if the index is given.",
                "t_is",
                required=False,
            ),
            Param(
                "correction",
                "Factor of table 6 of the guide for zone, direction, surface and shading.",
                unit="1",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=1.0,
                default_reason="dark roof, or dark wall facing west, in the hot and dry zone",
            ),
            Param(
                "cooling",
                "Air conditioning of the building, for the limit of the shade factor.",
                kind="choice",
                choices=("none", "air_conditioned"),
                default="none",
                default_reason="scope of IS 3792",
            ),
            positive("area", "Area of the wall or roof, for the heat gain.", "m**2", "A", required=False),
            Param(
                "shade_factor",
                "Shade factor of a window with its shading, table 7 of the guide.",
                unit="1",
                symbol="S",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
            coefficient("window_transmittance", "Transmittance of the window.", "U_w", required=False),
            Param(
                "solar_gain",
                "Solar heat gain through 3 mm plain glass at that hour.",
                unit="W/m**2",
                symbol="q_s",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "temperature_difference",
                "Air temperature outside less inside at that hour.",
                unit="K",
                symbol="Δt",
                required=False,
            ),
        ),
        outputs=(
            Output("corrected_index", "Corrected thermal performance index.", "%", "TPI_c"),
            Output("largest_index", "Largest index allowed.", "%", "TPI_m"),
            Output("inside_surface", "Highest temperature of the inside surface.", "degC", "t_c"),
            Output("peak_flux", "Peak heat gain per area.", "W/m**2", "q_p"),
            Output("peak_heat", "Peak heat gain of the wall or roof.", "W", "Q_p"),
            Output("window_gain", "Heat gain per area of the window.", "W/m**2", "q_w"),
        ),
        formulas=(
            "TPI = 12.5·(t_is − 30)",
            "TPI_c = (TPI − 50)·C + 50",
            "TPI_c ≤ TPI_m (table 2)",
            "t_c = 30 + 0.08·TPI_c",
            "q_p = 0.46·TPI_c, Q_p = q_p·A",
            "q_w = S·q_s + U_w·Δt",
            "S ≤ 0.5 (0.3 with air conditioning), U_w ≤ 6.51 W/(m²·K)",
        ),
        assumptions=(
            (
                "The index of the tables holds for a typical summer day and a surface that takes up 70 % of the "
                "sunlight."
            ),
        ),
        limitations=(
            "Table 6 is not copied here; its factor has to be read from the guide, which is free to read.",
            (
                "With air conditioning the index of walls and roofs has another definition and other tables; here "
                "only the limit for the shade factor changes."
            ),
            "The heat gain from the index is a rough value from the handbook.",
        ),
        sources=(
            IS_INDEX,
            SP41_GAIN,
        ),
        related=(
            "mechanical/H-7203",
            "mechanical/H-7205",
            "mechanical/H-7401",
        ),
        formula=_formula,
    )
)
