"""mechanical/V-8404 — critical crossflow velocity for fluidelastic instability of a tube array (Connors)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8404"

CONNORS = Source(
    title="Fluidelastic instability of tube arrays in crossflow: Connors' relation, as given in GB/T 151-2026, "
    "Heat exchangers, annex C, clause C.1.5, formulas (C-5) and (C-6)",
    license_status="method_cited",
    note="Above a critical gap velocity the tubes of an array feed on the flow and their amplitude grows "
    "without limit. Connors' relation is V_c/(f_n·d) = K·[m·δ/(ρ·d²)]^0.5, with m the tube mass per length "
    "including the fluid inside and the added mass of the shell-side fluid, δ the logarithmic decrement and K "
    "an instability constant that depends on layout and pitch. Checked against GB/T 151-2026 annex C, which "
    "was read: its formulas (C-5) and (C-6) are this relation with an exponent b, and its table C-1 gives K "
    "and b by layout angle, pitch ratio and range of the mass damping parameter; b is 0.5 over the upper "
    "range of every layout and smaller below it, which this calculation does not cover (the hosted V-8408 "
    "applies the table). The constant is an input with no default. TEMA and the original papers were not read.",
)


def _formula(v, ctx):
    d = v["tube_od"] / 1000.0
    parameter = v["mass_per_length"] * v["log_decrement"] / (v["density"] * d * d)
    critical = v["instability_constant"] * v["natural_frequency"] * d * math.sqrt(parameter)
    out = {
        "critical_velocity": critical,
        "mass_damping_parameter": parameter,
        "reduced_critical_velocity": critical / (v["natural_frequency"] * d),
    }
    velocity = v["crossflow_velocity"]
    if velocity is not None:
        ratio = velocity / critical
        out["velocity_ratio"] = ratio
        if ratio >= 1.0 - 1.0e-9:
            ctx.warn(
                "fluidelastic_instability",
                f"The crossflow velocity ({velocity:.2f} m/s) is at or above the critical velocity "
                f"({critical:.2f} m/s): the span is unstable. Shorten the unsupported span or lower the velocity.",
            )
        elif ratio > 0.8:
            ctx.warn(
                "little_margin",
                f"The crossflow velocity is {ratio:.0%} of the critical velocity; designers usually keep a margin "
                "because the constant and the damping are uncertain.",
            )
    return out


def _positive(name: str, text: str, unit: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Fluidelastic instability critical velocity (Connors)",
        version="1.0.0",
        summary=(
            "Critical crossflow velocity at which the tubes of an exchanger bundle become fluidelastically "
            "unstable, from the tube natural frequency, mass, damping and the shell-side density, and the ratio "
            "of the actual crossflow velocity to it."
        ),
        keywords=(
            "fluidelastic instability",
            "Connors",
            "critical velocity",
            "flow-induced vibration",
            "tube vibration",
            "mass damping parameter",
            "流体弹性不稳定",
            "临界流速",
            "流致振动",
            "换热管振动",
        ),
        inputs=(
            _positive("natural_frequency", "Natural frequency of the tube span (V-8401).", "Hz", "f_n"),
            _positive("tube_od", "Tube outside diameter.", "mm", "d"),
            _positive(
                "mass_per_length",
                "Tube mass per length with the fluid inside and the added mass of the shell-side fluid (V-8314).",
                "kg/m",
                "m",
            ),
            Param(
                "log_decrement",
                "Logarithmic decrement of damping in the shell-side fluid. No default.",
                unit="1",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.01,
                soft_max=0.3,
                range_reason="values for exchanger tubes are mostly between about 0.02 (gas) and 0.2 (liquid).",
            ),
            _positive("density", "Shell-side fluid density.", "kg/m**3", "ρ"),
            Param(
                "instability_constant",
                "Connors constant K for the layout and pitch. No default.",
                unit="1",
                symbol="K",
                hard_min=0.5,
                hard_max=15.0,
                soft_min=2.0,
                soft_max=10.0,
                range_reason="GB/T 151 table C-1 gives constants between about 2 and 7 for pitch ratios of 1.2 to 2.0.",
            ),
            _positive(
                "crossflow_velocity",
                "Gap (reference crossflow) velocity between the tubes (optional).",
                "m/s",
                "V",
                required=False,
            ),
        ),
        outputs=(
            Output("critical_velocity", "Gap velocity at the onset of instability.", "m/s", "V_c"),
            Output("velocity_ratio", "Crossflow velocity over the critical velocity.", "1", "V/V_c"),
            Output("mass_damping_parameter", "m·δ/(ρ·d²).", "1", "m_δ", intermediate=True),
            Output("reduced_critical_velocity", "V_c/(f_n·d).", "1", "V_r", intermediate=True),
        ),
        formulas=("V_c = K·f_n·d·√[m·δ/(ρ·d²)]",),
        assumptions=(
            "One span with one natural frequency; uniform crossflow over the span.",
            "The velocity is the gap velocity, the approach velocity times pitch/(pitch − diameter).",
        ),
        limitations=(
            "Check every span, in particular inlet, outlet and U-bend spans, with its own frequency and velocity.",
            "The constant and the damping are uncertain by a factor of about two; keep a margin.",
        ),
        sources=(CONNORS,),
        related=("mechanical/V-8401", "mechanical/V-8314", "mechanical/V-8407"),
        formula=_formula,
    )
)
