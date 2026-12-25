"""mechanical/Q-4006 — pulsation dampener by the constant of the pump."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DAMPENER, KELVIN, circle

CALC_ID = "mechanical/Q-4006"


CONSTANTS = {"simplex": 1.5, "duplex": 2.0, "triplex": 7.0}


def _pair(v, low, high, offset):
    """Ratio of the larger to the smaller value of a pair, 1 when neither is given."""
    if v[low] is None and v[high] is None:
        return 1.0
    if v[low] is None or v[high] is None:
        raise CalcError("missing_input", f"{CALC_ID}: give {low} and {high} together.", hint="Or leave both out.")
    if v[high] < v[low]:
        raise CalcError("invalid_value", f"{CALC_ID}: {high} is below {low}.", hint="Swap them.")
    return (v[high] + offset) / (v[low] + offset)


def _formula(v, ctx):
    stroke = circle(v["bore"]) * v["stroke"] * 1000.0  # mL
    constant = CONSTANTS[v["pump_type"]]
    base = stroke / 1000.0 / (v["precharge_ratio"] * v["residual_pulsation"] * constant)
    factor = _pair(v, "least_pressure", "largest_pressure", 0.0) * _pair(
        v, "lowest_temperature", "highest_temperature", KELVIN
    )
    if factor > 4.0:
        ctx.warn(
            "wide_range", "Pressure and temperature change a lot: two dampeners with different precharge work better."
        )
    out = {
        "gas_volume": factor * base,
        "base_volume": base,
        "stroke_volume": stroke,
        "pump_constant": constant,
        "correction": factor,
    }
    if v["least_pressure"] is not None:
        out["precharge_pressure"] = v["precharge_ratio"] * v["least_pressure"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pulsation dampener by the constant of the pump",
        version="1.0.0",
        summary="Gas volume of a pulsation dampener for a reciprocating pump with one, two or three cylinders from the stroke volume, the precharge and the pulsation that may remain, with a correction for changing temperature and pressure.",
        keywords=(
            "pulsation dampener",
            "pulsation damper",
            "pump constant",
            "triplex",
            "metering pump",
            "precharge",
            "脉动阻尼器",
            "缓冲罐",
            "预充压力",
            "泵型常数",
            "三缸泵",
        ),
        inputs=(
            Param("bore", "Plunger or piston diameter.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param("stroke", "Stroke.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param("pump_type", "Number of cylinders.", kind="choice", choices=("simplex", "duplex", "triplex")),
            Param(
                "residual_pulsation",
                "Pulsation from peak to peak that may remain, over the mean pressure.",
                symbol="δ",
                hard_min=0.001,
                hard_max=0.5,
            ),
            Param(
                "precharge_ratio",
                "Precharge pressure over the least operating pressure, both absolute.",
                symbol="r",
                required=False,
                default=0.8,
                default_reason="as in the example of the source",
                hard_min=0.1,
                hard_max=0.95,
            ),
            Param(
                "largest_pressure",
                "Largest operating pressure, absolute.",
                unit="kPa",
                symbol="p_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "least_pressure",
                "Least operating pressure, absolute.",
                unit="kPa",
                symbol="p_min",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "highest_temperature",
                "Highest temperature of the gas.",
                unit="degC",
                symbol="t_max",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "lowest_temperature",
                "Lowest temperature of the gas.",
                unit="degC",
                symbol="t_min",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("gas_volume", "Gas volume of the dampener.", "L", "V"),
            Output("base_volume", "Gas volume without the correction.", "L", "V_o"),
            Output("stroke_volume", "Volume of one stroke.", "mL", "V_s"),
            Output("pump_constant", "Constant of the pump.", "1", "C"),
            Output("correction", "Factor for temperature and pressure.", "1", "k"),
            Output("precharge_pressure", "Precharge pressure at the lowest temperature, absolute.", "kPa", "p_o"),
        ),
        formulas=(
            "V_s = π/4·d²·s",
            "V_o = V_s/(r·δ·C), C = 1.5, 2 or 7",
            "k = T_max/T_min·p_max/p_min, V = k·V_o",
        ),
        assumptions=(
            "The cylinders are evenly spaced over the turn.",
            "The constants of the source hold: 1.5 for one, 2 for two and 7 for three cylinders.",
        ),
        limitations=(
            "The source does not say if its constant for two cylinders means single or double acting ones: ask the maker for such a pump.",
            "A liquid that compresses under a high pressure needs a larger dampener.",
            "The dampener only works downstream of its place: put it close to the pump.",
            "Resonance of the pipe and pulsation on the suction side need their own checks.",
        ),
        sources=(DAMPENER,),
        related=(
            "mechanical/F-6108",
            "mechanical/Q-4003",
            "mechanical/Q-4005",
        ),
        formula=_formula,
    )
)
