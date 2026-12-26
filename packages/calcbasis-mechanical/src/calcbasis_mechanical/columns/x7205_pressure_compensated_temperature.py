"""mechanical/X-7205 — tray temperature corrected for pressure."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._antoine import ANTOINE, BASIS, antoine, constants
from ._common import bisect, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-7205"


BUBBLE = own(
    "Bubble point of two components solved for the composition",
    "The coefficients are the derivatives of the bubble point.",
)


def _formula(v, ctx):
    light, heavy = antoine(CALC_ID, v, suffix="1"), antoine(CALC_ID, v, suffix="2")
    t, now, then = v["measured_temperature"], v["measured_pressure"], v["reference_pressure"]
    one, two = light.pressure(t), heavy.pressure(t)
    if one <= two * (1.0 + 1e-6):
        raise value_error(CALC_ID, "component 1 must be the more volatile one.", "Exchange the constants.")
    x = (now - two) / (one - two)
    if not -1e-9 <= x <= 1.0 + 1e-9:
        raise scope_error(
            CALC_ID,
            f"at this pressure the tray must lie between {light.temperature(now):.4g} and "
            f"{heavy.temperature(now):.4g} °C.",
            "Check measurement and constants.",
        )
    x = min(max(x, 0.0), 1.0)
    low, high = light.temperature(then), heavy.temperature(then)
    corrected = bisect(lambda s: x * light.pressure(s) + (1.0 - x) * heavy.pressure(s) - then, low, high, 100)
    gain = 1.0 / (x * one * light.slope(t) + (1.0 - x) * two * heavy.slope(t))
    out = {
        "liquid_fraction": x,
        "vapor_fraction": x * one / now,
        "compensated_temperature": corrected,
        "linear_temperature": t - gain * (now - then),
        "pressure_coefficient": gain,
        "composition_coefficient": -(one - two) * gain,
    }
    pretended = (then - two) / (one - two)
    if 0.0 <= pretended <= 1.0:
        out["apparent_fraction"] = pretended
    if abs(out["composition_coefficient"]) < 5.0:
        ctx.warn(
            "weak_signal", "The temperature changes by less than 0.05 K per mole percent: a poor place to measure."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure compensated tray temperature and composition behind it",
        version="1.0.0",
        summary=(
            "Corrects a measured tray temperature to a reference pressure, so that a change of pressure is not "
            "taken for a change of composition, and tells the composition of the liquid on the tray for two "
            "components."
        ),
        keywords=(
            "pressure compensated temperature",
            "temperature control distillation",
            "inferential composition",
            "tray temperature composition",
            "pressure correction control",
            "dT/dP bubble point",
            "压力补偿温度",
            "温度控制 精馏",
            "灵敏板温度",
            "推断成分",
            "温压补偿",
            "塔板组成 温度",
        ),
        inputs=(
            *constants("1", " of the light component"),
            *constants("2", " of the heavy component"),
            *BASIS,
            temperature("measured_temperature", "Measured temperature.", "t"),
            positive("measured_pressure", "Pressure at the tray when it was measured.", "kPa", "P"),
            positive("reference_pressure", "Pressure to which the temperature is corrected.", "kPa", "P_0"),
        ),
        outputs=(
            Output("liquid_fraction", "Mole fraction of the light component in the liquid on the tray.", "1", "x"),
            Output("vapor_fraction", "Mole fraction in the vapour above it.", "1", "y"),
            Output(
                "compensated_temperature",
                "Temperature that the same liquid would have at the reference pressure.",
                "degC",
                "t_c",
            ),
            Output(
                "linear_temperature",
                "The same with the constant coefficient, as a controller would compute it.",
                "degC",
                "t_l",
            ),
            Output(
                "pressure_coefficient",
                "Change of the boiling point with the pressure at constant composition.",
                "K/kPa",
                "K_P",
            ),
            Output(
                "composition_coefficient",
                "Change of the boiling point with the composition at constant pressure.",
                "K",
                "K_x",
            ),
            Output("apparent_fraction", "Composition that the uncompensated temperature would pretend.", "1", "x_a"),
        ),
        formulas=(
            "x = (P − p_2)/(p_1 − p_2) at t, y = x·p_1/P",
            "t_c: x·p_1(t_c) + (1 − x)·p_2(t_c) = P_0",
            "K_P = 1/[x·dp_1/dt + (1 − x)·dp_2/dt]",
            "t_l = t − K_P·(P − P_0)",
            "K_x = −(p_1 − p_2)·K_P",
            "x_a = (P_0 − p_2)/(p_1 − p_2) at t",
        ),
        assumptions=("Two components, ideal liquid (Raoult), tray at its boiling point.",),
        limitations=(
            "Further components change the temperature too; the composition is then only an indication.",
            (
                "Where the temperature hardly depends on the composition (K_x small), near the pure ends of a column, "
                "no compensation helps: choose another tray."
            ),
        ),
        sources=(
            ANTOINE,
            BUBBLE,
        ),
        related=(
            "mechanical/X-1201",
            "mechanical/X-1001",
            "mechanical/X-2309",
            "mechanical/X-3208",
        ),
        formula=_formula,
    )
)
