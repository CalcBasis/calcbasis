"""mechanical/M-8212 — gas leakage through a labyrinth seal."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import bisect

CALC_ID = "mechanical/M-8212"
EGLI = Source(
    title="NASA TM X-1958: leakage of a labyrinth seal at very low pressure differences",
    publisher="NASA, 1970",
    license_status="public_domain",
    section="Calculation procedure, equations 1 and 3",
    url="https://ntrs.nasa.gov/api/citations/19700010019/downloads/19700010019.pdf",
    note="Egli's equation with the flow coefficient and the carry-over factor: W·√T/P_u = α·γ·A·√{(g/R)·[1 − (P_d/P_u)²]/[n + ln(P_u/P_d)]}. "
    "Read with the short form for small pressure differences.",
)
CHOKING = Source(
    title="Highest flow of the labyrinth equation",
    license_status="own_derivation",
    note="With x = P_d/P_u the flow of the equation has its highest value where x²·(1 + 2·n − 2·ln x) = 1. Below this ratio the last gap is choked and the flow stays "
    "as it is there.",
)


def _flow(x: float, n: int) -> float:
    return math.sqrt((1.0 - x**2) / (n - math.log(x)))


def _formula(v, ctx):
    n = whole(CALC_ID, v["tooth_count"], "the number of teeth", 1)
    high, low = v["pressure_high"] * 1e6, v["pressure_low"] * 1e6
    if low >= high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there is no pressure that drives gas through the seal.",
            hint="Give absolute pressures, pressure_high above pressure_low.",
        )
    x = low / high
    critical = bisect(lambda y: y**2 * (1.0 + 2.0 * n - 2.0 * math.log(y)) - 1.0, 1e-9, 1.0)
    used = max(x, critical)
    kelvin = v["temperature"] + 273.15
    if kelvin <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the temperature is below absolute zero.",
            hint="Give the temperature of the gas before the seal.",
        )
    area = math.pi * v["diameter"] * v["clearance"]  # mm²
    unit = v["flow_coefficient"] * v["carry_over_factor"] * area * 1e-6 * high / math.sqrt(v["gas_constant"] * kelvin)
    mass = unit * _flow(used, n)
    out = {
        "mass_flow": mass,
        "critical_ratio": critical,
        "pressure_ratio": x,
        "gap_area": area,
        "simple_flow": unit * math.sqrt(2.0 * (1.0 - x) / n),
        "single_gap_flow": unit * _flow(max(x, bisect(lambda y: y**2 * (3.0 - 2.0 * math.log(y)) - 1.0, 1e-9, 1.0)), 1),
        "volume_flow_low": 3600.0 * mass * v["gas_constant"] * kelvin / low,
    }
    out["reduction"] = 100.0 * (1.0 - mass / out["single_gap_flow"])
    if n > 1:
        flow = _flow(used, n)
        # pressure before the last tooth: the same flow through the first n − 1 teeth
        before = bisect(lambda y: _flow(y, n - 1) - flow, critical, 1.0 - 1e-15)
        out["last_pressure"] = before * high / 1e6
    if x < critical * (1.0 - 1e-9):
        ctx.warn(
            "choked",
            "The gas reaches the speed of sound in the last gap. A lower pressure behind the seal does not change the flow.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Labyrinth seal: gas leakage",
        version="1.0.0",
        summary="Mass flow of gas that leaks through a labyrinth seal with sharp teeth, from the pressures, the gap and the number of teeth, with the limit of "
        "choked flow and the gain over a single gap.",
        keywords=(
            "labyrinth seal leakage",
            "labyrinth gland",
            "martin equation",
            "egli",
            "steam gland leakage",
            "seal teeth",
            "迷宫密封",
            "迷宫密封泄漏",
            "漏气量",
            "汽封",
            "梳齿密封",
            "气封泄漏",
        ),
        inputs=(
            positive("pressure_high", "Absolute pressure before the seal.", "MPa", "P_u"),
            positive("pressure_low", "Absolute pressure behind the seal.", "MPa", "P_d"),
            Param("temperature", "Temperature of the gas before the seal.", unit="degC", symbol="t"),
            positive("gas_constant", "Specific gas constant, such as 287 J/(kg·K) for air.", "J/(kg*K)", "R"),
            positive("diameter", "Diameter of the gap.", "mm", "D"),
            positive("clearance", "Radial clearance at the tips of the teeth.", "mm", "δ"),
            positive("tooth_count", "Number of teeth.", None, "n"),
            positive(
                "flow_coefficient",
                "Flow coefficient of a tooth; it depends on clearance over tip width.",
                None,
                "α",
                hard_max=1.0,
            ),
            positive(
                "carry_over_factor",
                "Factor for speed that the gas keeps from gap to gap: 1 with offset gaps, more for a straight seal.",
                None,
                "γ",
                required=False,
                default=1.0,
                default_reason="stepped seal, the jets break up",
            ),
        ),
        outputs=(
            Output("mass_flow", "Leakage.", "kg/s", "W"),
            Output("volume_flow_low", "Leakage as volume at the low pressure.", "m**3/h", "V"),
            Output("pressure_ratio", "Low over high pressure.", "1", "x"),
            Output("critical_ratio", "Pressure ratio below which the flow does not grow.", "1", "x_c"),
            Output("last_pressure", "Pressure before the last tooth.", "MPa", "P_n"),
            Output("single_gap_flow", "Leakage of one tooth alone.", "kg/s", "W_1"),
            Output("reduction", "Leakage saved against one tooth alone.", "percent", "ξ"),
            Output("simple_flow", "Leakage from the short form for small pressure differences.", "kg/s", "W_s"),
            Output("gap_area", "Area of the gap.", "mm**2", "A"),
        ),
        formulas=(
            "A = π·D·δ, x = P_d/P_u",
            "W = α·γ·A·P_u·√{(1 − x²)/[R·T·(n − ln x)]}",
            "x_c²·(1 + 2·n − 2·ln x_c) = 1; for x < x_c the flow is that at x_c",
            "W_s = α·γ·A·P_u·√[2·(1 − x)/(n·R·T)]",
            "V = W·R·T/P_d, ξ = 1 − W/W_1",
        ),
        assumptions=(
            "Ideal gas with the same temperature before each tooth.",
            "All gaps are alike and the shaft is in the middle.",
        ),
        limitations=(
            "The flow coefficient and the carry-over factor come from tests or curves; they decide the result.",
            "The report tested three teeth, air and small pressure differences.",
            "Honeycomb lands, high surface speed and an off-centre shaft are not covered.",
        ),
        sources=(EGLI, CHOKING),
        related=("mechanical/M-8208", "mechanical/F-1406", "mechanical/M-8210"),
        formula=_formula,
    )
)
