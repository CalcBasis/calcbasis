"""mechanical/H-2002 — body of even temperature that radiates."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._radiation import AHTT_ENCLOSURE, SIGMA, ZERO, emissivity
from ._transient import LUMPED

CALC_ID = "mechanical/H-2002"


def _formula(v, ctx):
    if v["time"] is None and v["target_temperature"] is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: give time or target_temperature.", hint="Both may be given together."
        )
    walls = v["radiant_temperature"] + ZERO
    air = v["fluid_temperature"] + ZERO if v["fluid_temperature"] is not None else walls
    start, capacity = v["initial_temperature"] + ZERO, v["mass"] * v["specific_heat"]
    e, h, area = v["emissivity"] * SIGMA, v["coefficient"], v["area"]
    low, high = min(walls, air), max(walls, air)
    if h == 0.0:
        low = high = walls
    for _ in range(100):
        middle = (low + high) / 2.0
        if e * (middle**4 - walls**4) + h * (middle - air) < 0.0:
            low = middle
        else:
            high = middle
    final = (low + high) / 2.0
    if start == final:
        raise scope_error(CALC_ID, "the body is already at the steady temperature.", "Check the temperatures.")
    if final <= 0.0:
        raise scope_error(CALC_ID, "surroundings at absolute zero are never reached.", "Raise them a little.")

    # Q(T) = A·(T − T_e)·[ε·σ·(T + T_e)·(T² + T_e²) + h]: with T = T_e + (T_i − T_e)·exp(−s) the time is smooth in s.
    def slope(t):
        return capacity / (area * (e * (t + final) * (t * t + final * final) + h))

    def spent(s):
        n = 2 * max(50, min(int(20 * s), 2000))
        step = s / n
        total = 0.0
        for i in range(n + 1):
            weight = 1.0 if i in (0, n) else 4.0 if i % 2 else 2.0
            total += weight * slope(final + (start - final) * math.exp(-i * step))
        return total * step / 3.0

    def heat(t):
        return area * (e * (t**4 - walls**4) + h * (t - air))

    out = {"steady_temperature": final - ZERO, "initial_heat_flow": heat(start)}
    radiant = area * e * (start**4 - walls**4)
    if radiant * heat(start) >= 0.0 and abs(radiant) <= abs(heat(start)) * (1.0 + 1e-9):
        out["radiation_share"] = min(radiant / heat(start), 1.0)
    if v["target_temperature"] is not None:
        ratio = (v["target_temperature"] + ZERO - final) / (start - final)
        if not 0.0 < ratio <= 1.0:
            raise scope_error(
                CALC_ID, "the target is never reached.", "It must lie between the first and the steady temperature."
            )
        out["time_to_target"] = spent(-math.log(ratio))
    if v["time"] is not None:
        low, high = 0.0, 1.0
        while high < 40.0 and spent(high) < v["time"]:
            low, high = high, 2.0 * high
        for _ in range(50):
            middle = (low + high) / 2.0
            if spent(middle) < v["time"]:
                low = middle
            else:
                high = middle
        t = final + (start - final) * math.exp(-(low + high) / 2.0)
        out["temperature"], out["final_heat_flow"] = t - ZERO, heat(t)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Body cooling or heating by radiation and convection: time and temperature",
        version="1.0.0",
        summary=(
            "Time to a temperature, or the temperature after a time, of a hot or cold part that exchanges heat by "
            "radiation, with or without convection: castings and forgings in air, plates in a furnace, parts in "
            "vacuum."
        ),
        keywords=(
            "radiation cooling time",
            "cooling of a hot steel part in air",
            "lumped capacitance radiation",
            "heating in a furnace by radiation",
            "cooling in vacuum",
            "辐射冷却时间",
            "工件空冷",
            "炉内辐射加热时间",
            "热钢件冷却",
            "真空中冷却",
        ),
        inputs=(
            positive("mass", "Mass of the body.", "kg", "m"),
            positive("specific_heat", "Mean specific heat over the range of temperature.", "J/(kg*K)", "c"),
            positive("area", "Surface of the body that sees the surroundings.", "m**2", "A"),
            emissivity("emissivity", "Emissivity of the surface.", "ε"),
            temperature("initial_temperature", "Temperature at the start.", "t_i"),
            temperature("radiant_temperature", "Temperature of the surrounding walls.", "t_r"),
            temperature(
                "fluid_temperature", "Air temperature; that of the walls when left out.", "t_f", required=False
            ),
            Param(
                "coefficient",
                "Coefficient of convection.",
                unit="W/(m**2*K)",
                symbol="h",
                required=False,
                default=0.0,
                default_reason="radiation only, as in vacuum",
                hard_min=0.0,
            ),
            Param("time", "Time since the start.", unit="s", symbol="τ", required=False, hard_min=0.0),
            temperature("target_temperature", "Temperature whose time is wanted.", "t_t", required=False),
        ),
        outputs=(
            Output("steady_temperature", "Temperature after a very long time.", "degC", "t_e"),
            Output("time_to_target", "Time to the target temperature.", "s", "τ_t"),
            Output("temperature", "Temperature after the time.", "degC", "t"),
            Output("initial_heat_flow", "Heat given off at the start.", "W", "Q_0"),
            Output("radiation_share", "Share of radiation in it, when both flow the same way.", "1", "x_r"),
            Output("final_heat_flow", "Heat given off after the time.", "W", "Q_e"),
        ),
        formulas=(
            "Q(T) = A·[ε·σ·(T⁴ − T_r⁴) + h·(T − T_f)]",
            "Q(T_e) = 0",
            "τ_t = ∫ m·c/Q(T) dT from T_t to T_i",
            "t from τ = ∫ m·c/Q(T) dT",
            "Q_0 = Q(T_i), Q_e = Q(T), x_r = A·ε·σ·(T_i⁴ − T_r⁴)/Q_0",
        ),
        assumptions=(
            "The body has one temperature inside, and its own surfaces do not see each other.",
            "The surroundings are large, so their emissivity does not matter.",
        ),
        limitations=(
            "Changes of phase in steel release heat that is not covered.",
            "The specific heat must be a mean; for a wide range work in steps.",
        ),
        sources=(
            LUMPED,
            AHTT_ENCLOSURE,
        ),
        related=(
            "mechanical/V-9018",
            "mechanical/H-2001",
            "mechanical/H-4008",
        ),
        formula=_formula,
    )
)
