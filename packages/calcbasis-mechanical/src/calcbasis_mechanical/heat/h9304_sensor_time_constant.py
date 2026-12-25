"""mechanical/H-9304 — time constant and lag of a temperature sensor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, positive, scope_error, temperature
from ._sensors import REFERENCE_TEMPERATURE, check_tested, flow_factor, nasa_probe, thermometry
from ._transient import LUMPED

CALC_ID = "mechanical/H-9304"


PROBE_TESTS = nasa_probe(
    "Equations 3 to 5, tables V and VI",
    "Read for the time constant of wedge probes against wire size, flow and temperature.",
)
LAGS = thermometry(
    "Equations 14 to 18",
    "Read for the outer time constant of the wall, the inner one of the sensor and their joint response, which reaches "
    "63 % within 1.08 and 90 % within 2 times the sum of the two.",
)
NEEDS = {
    "given": ("time_constant",),
    "wire": ("diameter", "density", "specific_heat", "coefficient"),
    "well": ("diameter", "wall_thickness", "density", "specific_heat", "coefficient"),
    "nasa_bare": ("diameter", "mach", "total_pressure", "indicated_temperature"),
    "nasa_shielded": ("diameter", "mach", "total_pressure", "indicated_temperature"),
}


def _constant(v, ctx) -> float:
    kind = v["method"]
    missing = [n for n in NEEDS[kind] if v[n] is None]
    if missing:
        raise CalcError("missing_input", f"{CALC_ID}: {kind} needs {', '.join(missing)}.", hint="Give all of them.")
    if kind == "given":
        return v["time_constant"]
    d = v["diameter"]
    if kind.startswith("nasa"):
        kelvin = v["indicated_temperature"] + 273.15
        if not 0.1 <= d <= 1.1 or kelvin < 200.0:
            raise scope_error(CALC_ID, "wires of 0.1 mm to 1.1 mm in gas above 200 K were studied.", "Use the wire.")
        check_tested(ctx, v["mach"], v["total_pressure"], kelvin)
        base = 0.52 * d**1.15 if kind == "nasa_bare" else 1.19 * d**1.4
        return base / flow_factor(v["mach"], v["total_pressure"]) * (kelvin / REFERENCE_TEMPERATURE) ** -0.18
    inner = 0.0
    if kind == "well":
        inner = d - 2.0 * v["wall_thickness"]
        if inner <= 0.0:
            raise scope_error(CALC_ID, "the wall is thicker than half the diameter.", "Check the well.")
    volume = (d**2 - inner**2) / (4.0 * d) / 1000.0  # per outer surface, m
    return v["density"] * v["specific_heat"] * volume / v["coefficient"]


def _left(t: float, first: float, second: float) -> float:
    """Share of a step that is still missing after the time t."""
    slow, fast = max(first, second), min(first, second)
    if fast < 1e-9 * slow:
        return math.exp(-t / slow)
    x = t * (slow - fast) / (slow * fast)
    # (slow e^(-t/slow) - fast e^(-t/fast)) / (slow - fast), written so that equal constants do no harm
    lead = t / slow if x < 1e-9 else -math.expm1(-x) * fast / (slow - fast)
    return math.exp(-t / slow) * (1.0 + lead)


def _time(left: float, first: float, second: float) -> float:
    low, high = 0.0, first + second
    while _left(high, first, second) > left:
        high *= 2.0
    for _ in range(200):
        middle = (low + high) / 2.0
        low, high = (middle, high) if _left(middle, first, second) > left else (low, middle)
    return (low + high) / 2.0


def _formula(v, ctx):
    first, second = _constant(v, ctx), v["inner_constant"]
    out = {"outer_constant": first}
    for name, left in (("time_63", math.exp(-1.0)), ("time_90", 0.1), ("time_99", 0.01)):
        out[name] = _time(left, first, second)
    if (v["step"] is None) != (v["allowed_error"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: step and allowed_error belong together.", hint="Give both or none."
        )
    if v["step"] is not None:
        share = v["allowed_error"] / v["step"]
        if share < 1e-12:
            raise scope_error(CALC_ID, "the allowed error is too small against the step.", "Allow more.")
        out["settling_time"] = 0.0 if share >= 1.0 else _time(share, first, second)
    if v["ramp_rate"] is not None:
        out["ramp_error"] = v["ramp_rate"] / 60.0 * (first + second)
    if v["period"] is not None:
        omega = 2.0 * math.pi / v["period"]
        out["amplitude_ratio"] = 1.0 / math.hypot(1.0, omega * first) / math.hypot(1.0, omega * second)
        out["cycle_lag"] = (math.atan(omega * first) + math.atan(omega * second)) / omega
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature sensor: time constant and lag behind a step, a ramp or a cycle",
        version="1.0.0",
        summary=(
            "Time constant of a wire, a sheathed probe or a thermowell in a stream, with a second lag for the "
            "sensor inside, and what the sensor shows after a step, on a steady ramp or in a cycle."
        ),
        keywords=(
            "thermocouple time constant",
            "sensor response time",
            "thermowell response time",
            "63 percent response",
            "temperature sensor lag",
            "thermocouple step response",
            "热电偶时间常数",
            "传感器响应时间",
            "测温滞后",
            "套管响应时间",
            "温度传感器动态误差",
            "热电阻响应",
        ),
        inputs=(
            Param(
                "method",
                "Given time constant, solid wire or rod across the stream, thin wall of a well, or the wedge probes of NASA, bare or in a shield.",
                kind="choice",
                choices=("given", "wire", "well", "nasa_bare", "nasa_shielded"),
            ),
            positive("time_constant", "Time constant (given).", "s", "τ_g", required=False),
            positive(
                "diameter",
                "Diameter of the wire or rod; outer diameter of the well (wire, well, tests).",
                "mm",
                "d",
                required=False,
            ),
            positive("wall_thickness", "Thickness of the wall of the well.", "mm", "b", required=False),
            positive("density", "Density of wire or wall.", "kg/m**3", "ρ", required=False),
            positive("specific_heat", "Specific heat of wire or wall.", "J/(kg*K)", "c", required=False),
            coefficient(
                "coefficient",
                "Surface coefficient of the stream, from mechanical/H-3003 (wire, well).",
                "h",
                required=False,
            ),
            Param(
                "mach",
                "Mach number of the stream.",
                unit="1",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            positive("total_pressure", "Total pressure of the gas (tests).", "MPa", "p_t", required=False),
            temperature("indicated_temperature", "Temperature shown by the probe (tests).", "t_i", required=False),
            Param(
                "inner_constant",
                "Time constant of the sensor inside its wall, from a test.",
                unit="s",
                symbol="τ_2",
                hard_min=0.0,
                default=0.0,
                default_reason="sensor in close contact with the wall",
            ),
            positive("step", "Sudden change of the temperature of the stream.", "K", "ΔT", required=False),
            positive("allowed_error", "Error that may remain after the step.", "K", "Δ_a", required=False),
            positive("ramp_rate", "Steady rate at which the stream warms or cools.", "K/min", "w", required=False),
            positive("period", "Period of a cycle of the stream.", "s", "P", required=False),
        ),
        outputs=(
            Output("outer_constant", "Time constant of wire, wall or probe.", "s", "τ_1"),
            Output("time_63", "Time to 63.2 % of a step.", "s", "t_63"),
            Output("time_90", "Time to 90 % of a step.", "s", "t_90"),
            Output("time_99", "Time to 99 % of a step.", "s", "t_99"),
            Output("settling_time", "Time until only the allowed error remains.", "s", "t_a"),
            Output("ramp_error", "Lag of the reading on a steady ramp.", "K", "Δ_w"),
            Output("amplitude_ratio", "Swing shown over the true swing.", "1", "A_r"),
            Output("cycle_lag", "Time by which the reading runs behind the cycle.", "s", "t_l"),
        ),
        formulas=(
            "τ_1 = ρ·c·d/(4·h) (wire), τ_1 = ρ·c·(d² − (d − 2·b)²)/(4·d·h) (well)",
            "τ_1 = τ_0/(M·p_t/p_0)^0.5·(T_i/555 K)^−0.18, p_0 = 0.1 MPa (tests)",
            "τ_0 = 0.52·d^1.15 (nasa_bare), τ_0 = 1.19·d^1.4 (nasa_shielded), d in mm, τ_0 in s",
            "y(t) = 1 − [τ_1·e^(−t/τ_1) − τ_2·e^(−t/τ_2)]/(τ_1 − τ_2)",
            "Δ_w = w·(τ_1 + τ_2), 1 − y(t_a) = Δ_a/ΔT",
            "A_r = 1/{[1 + (ω·τ_1)²]·[1 + (ω·τ_2)²]}^0.5, ω = 2·π/P",
            "t_l = [atan(ω·τ_1) + atan(ω·τ_2)]/ω",
        ),
        assumptions=(
            "Wire or wall has one temperature over its thickness, and the coefficient does not change.",
            "The wall leads and the sensor inside follows it, without heating the wall in turn.",
            "No heat runs along the stem.",
        ),
        limitations=(
            (
                "The two lags act apart only while the sensor inside is light against its wall; otherwise the inner "
                "constant counts up to double."
            ),
            (
                "The equations for the probes match tests within 25 %; air gaps in a well often rule its lag: measure "
                "it."
            ),
        ),
        sources=(
            PROBE_TESTS,
            LAGS,
            LUMPED,
        ),
        related=(
            "mechanical/H-2001",
            "mechanical/H-2003",
            "mechanical/H-3003",
            "mechanical/H-9301",
        ),
        formula=_formula,
    )
)
