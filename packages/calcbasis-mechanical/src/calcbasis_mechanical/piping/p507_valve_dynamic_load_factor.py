"""mechanical/P-507 — dynamic load factor for a force that rises linearly as a valve opens or closes."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-507"

RAMP_RESPONSE = Source(
    title="Response of an undamped single-degree-of-freedom system to a force rising linearly to a constant value",
    license_status="own_derivation",
    note="For a force that rises from zero to F over the time t_o and then stays, the displacement after t_o is "
    "u/u_static = 1 + (sin ω(t − t_o) − sin ωt)/(ω·t_o), whose largest value is "
    "DLF = 1 + |sin(π·t_o/T)|/(π·t_o/T). It tends to 2 for a sudden load and to 1 for a slow one. This is "
    "the textbook result (for example Biggs, Introduction to Structural Dynamics) and the curve that piping "
    "codes plot for safety valve discharge loads; the unit tests compare it with the time history.",
)
CODE_USE = Source(
    title="ASME B31.1 Nonmandatory Appendix II; EN 13480-3 Annex A; GB/T 20801.3 Annex H",
    license_status="method_cited",
    note="These texts apply a dynamic load factor of this kind to the reaction force of an opening safety "
    "valve and to valve closure loads. None of them was consulted, and their expressions for the period of "
    "a valve installation are not reproduced: the natural period or frequency is an input.",
)


def dynamic_load_factor(ratio: float) -> float:
    x = math.pi * ratio
    return 2.0 if x == 0.0 else 1.0 + abs(math.sin(x)) / x


def _formula(v, ctx):
    period, frequency = v["natural_period"], v["natural_frequency"]
    if (period is None) == (frequency is None):
        raise CalcError(
            "missing_input" if period is None else "invalid_value",
            f"{CALC_ID}: give either natural_period or natural_frequency, "
            + ("neither was given." if period is None else "not both."),
            hint="The frequency of the pipe span is in mechanical/P-628.",
        )
    if period is None:
        period = 1.0 / frequency
    ratio = v["rise_time"] / period
    dlf = dynamic_load_factor(ratio)
    envelope = 2.0 if ratio <= 0.5 else 1.0 + 1.0 / (math.pi * ratio)
    out = {
        "dynamic_load_factor": dlf,
        "time_ratio": ratio,
        "envelope_factor": envelope,
        "natural_period_used": period,
    }
    if v["static_force"] is not None:
        out["dynamic_force"] = dlf * v["static_force"]
        out["envelope_force"] = envelope * v["static_force"]
    if ratio > 0.5 and envelope - dlf > 0.05:
        ctx.warn(
            "factor_sensitive_to_timing",
            f"At t_o/T = {ratio:.3g} the factor {dlf:.3f} sits in a dip between peaks of the curve; a small "
            f"error in the rise time or the period raises it towards the envelope value {envelope:.3f}. "
            "Use the envelope unless both times are well known.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Dynamic load factor for valve opening and closing loads",
        version="1.0.0",
        summary=(
            "Dynamic load factor for a force that rises linearly while a valve opens or closes and then "
            "stays, such as a safety valve reaction or a closure thrust, from the ratio of the rise time to "
            "the natural period of the piping, with the envelope of the curve and the amplified force."
        ),
        keywords=(
            "dynamic load factor",
            "DLF safety valve opening",
            "valve opening time load",
            "ramp load response",
            "relief valve reaction dynamic amplification",
            "动载系数",
            "阀门启闭动载荷",
            "安全阀开启动载荷",
            "动力放大系数",
        ),
        inputs=(
            Param(
                "rise_time",
                "Time over which the force rises from zero to its full value: the opening time of the valve, "
                "or the effective closing time. Use 0 for a sudden load.",
                unit="s",
                symbol="t_o",
                hard_min=0.0,
            ),
            Param(
                "natural_period",
                "Natural period of the piping or valve installation in the direction of the force. Give this "
                "or the frequency.",
                unit="s",
                symbol="T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "natural_frequency",
                "Natural frequency in the direction of the force (mechanical/P-628 for a span). Give this or "
                "the period.",
                unit="Hz",
                symbol="f_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "static_force",
                "Full value of the force applied statically (mechanical/P-915 for a relief valve reaction, "
                "mechanical/P-505 for a surge force). Give it to get the amplified force.",
                unit="kN",
                symbol="F",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("dynamic_load_factor", "Largest response divided by the static response.", "1", "DLF"),
            Output("dynamic_force", "Static force times the dynamic load factor.", "kN", "F_dyn"),
            Output(
                "envelope_factor",
                "Upper envelope of the curve at this time ratio: 2 up to t_o/T = 0.5, then 1 + T/(π·t_o).",
                "1",
                "DLF_env",
            ),
            Output("envelope_force", "Static force times the envelope factor.", "kN", "F_env"),
            Output("time_ratio", "Rise time divided by the natural period.", "1", intermediate=True),
            Output("natural_period_used", "Natural period used.", "s", "T", intermediate=True),
        ),
        formulas=(
            "T = 1/f_n",
            "DLF = 1 + |sin(π·t_o/T)|/(π·t_o/T), DLF = 2 for t_o = 0",
            "DLF_env = 2 for t_o/T ≤ 0.5, DLF_env = 1 + T/(π·t_o) above",
            "F_dyn = DLF·F, F_env = DLF_env·F",
        ),
        assumptions=(
            "The piping responds in one mode as an undamped single-degree-of-freedom system.",
            "The force rises linearly and then stays constant for longer than the natural period.",
        ),
        limitations=(
            "A force that falls again within about one period (a short pressure pulse or a valve that "
            "reseats at once) has a different factor.",
            "Several modes, gaps at supports and plastic behaviour need a time history analysis.",
            "The factor multiplies loads on supports and stresses from the force; it does not change the "
            "force the fluid exerts.",
        ),
        sources=(RAMP_RESPONSE, CODE_USE),
        related=("mechanical/P-915", "mechanical/P-505", "mechanical/P-628", "mechanical/P-502"),
        formula=_formula,
    )
)
