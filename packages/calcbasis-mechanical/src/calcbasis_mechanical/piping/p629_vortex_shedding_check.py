"""mechanical/P-629 — vortex shedding frequency of a pipe in cross flow and lock-in screening."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-629"
LOCK_IN_LOW = 0.8
LOCK_IN_HIGH = 1.2

STROUHAL = Source(
    title="Vortex shedding from a circular cylinder, f_s = St·v/D",
    license_status="public_domain",
    note="Strouhal's relation. For a smooth circular cylinder St is close to 0.2 over Reynolds numbers from "
    "about 300 to 2 x 10⁵, rises and becomes irregular in the critical range up to about 3.5 x 10⁶, and "
    "settles near 0.25 to 0.3 above that. Standard fluid mechanics (for example Blevins, Flow-Induced "
    "Vibration); the values are quoted from memory and the texts were not consulted.",
)
LOCK_IN = Source(
    title="Screening band for lock-in: shedding frequency within 20 % of a natural frequency",
    license_status="own_derivation",
    note="A common screening rule in piping, thermowell and heat exchanger practice is to keep the shedding "
    "frequency at least 20 % away from the natural frequency. The band used here (0.8 to 1.2) is that rule "
    "applied on both sides; it is a screening choice made here, not a limit taken from a particular standard.",
)


def _formula(v, ctx):
    d = v["outside_diameter"] * 1e-3
    st = v["strouhal_number"]
    shedding = st * v["velocity"] / d
    out = {"shedding_frequency": shedding}
    fn = v["natural_frequency"]
    if fn is not None:
        ratio = shedding / fn
        out.update(
            frequency_ratio=ratio,
            critical_velocity=fn * d / st,
            reduced_velocity=v["velocity"] / (fn * d),
        )
        if LOCK_IN_LOW <= ratio <= LOCK_IN_HIGH:
            ctx.warn(
                "lock_in_possible",
                f"The shedding frequency is {ratio:.2f} times the natural frequency, inside the band "
                f"{LOCK_IN_LOW:g} to {LOCK_IN_HIGH:g}. Cross-flow resonance is possible: change the span or "
                "support stiffness, add damping or strakes, or assess the response amplitude.",
            )
        elif ratio > LOCK_IN_HIGH:
            ctx.warn(
                "above_first_mode",
                "The shedding frequency is above this natural frequency. The flow passes through resonance "
                "with this mode on the way up, and higher modes of the span may be excited; check them too.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vortex shedding check for a pipe in cross flow",
        version="1.0.0",
        summary=(
            "Vortex shedding frequency of a pipe exposed to wind or current across its axis, f_s = St·v/D, "
            "the flow velocity at which shedding coincides with a natural frequency, v_c = f_n·D/St, and a "
            "screening check for lock-in when the two frequencies are within 20 % of each other."
        ),
        keywords=(
            "vortex shedding frequency",
            "Strouhal number",
            "vortex induced vibration pipe",
            "wind induced vibration pipe span",
            "lock-in critical velocity",
            "涡激振动",
            "卡门涡街频率",
            "斯特劳哈尔数",
        ),
        inputs=(
            Param(
                "outside_diameter",
                "Outside diameter exposed to the flow, including insulation and cladding.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "velocity",
                "Velocity of the wind or current normal to the pipe axis.",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strouhal_number",
                "Strouhal number of the cross-section.",
                symbol="St",
                default=0.2,
                default_reason="circular cylinder at Reynolds numbers from about 300 to 2 x 10⁵; above that "
                "use about 0.25 to 0.3 and treat the result as approximate",
                hard_min=0.1,
                hard_max=0.5,
            ),
            Param(
                "natural_frequency",
                "Natural frequency of the span in the direction across the flow (mechanical/P-628). Leave "
                "out to get only the shedding frequency.",
                unit="Hz",
                symbol="f_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("shedding_frequency", "Vortex shedding frequency.", "Hz", "f_s"),
            Output("frequency_ratio", "Shedding frequency over natural frequency.", "1", "f_s/f_n"),
            Output("critical_velocity", "Velocity at which shedding equals the natural frequency.", "m/s", "v_c"),
            Output("reduced_velocity", "v/(f_n·D).", "1", "V_r", intermediate=True),
        ),
        formulas=(
            "f_s = St·v/D",
            "v_c = f_n·D/St",
            "V_r = v/(f_n·D)",
            "lock-in possible when 0.8 ≤ f_s/f_n ≤ 1.2",
        ),
        assumptions=(
            "A single circular cylinder in steady, uniform cross flow.",
            "Cross-flow (lift direction) excitation at the shedding frequency.",
        ),
        limitations=(
            "A frequency screening only: it gives no amplitude, stress or fatigue life. In-line excitation "
            "occurs at about half the critical velocity and is not checked.",
            "Pipes in a bank or near a wall or another pipe shed differently.",
            "Flow inside the pipe is a different mechanism and is not covered.",
            "Heavily damped or very heavy spans may not respond even inside the band; lightly damped spans "
            "in water can lock in over a wider band.",
        ),
        sources=(STROUHAL, LOCK_IN),
        related=("mechanical/P-628", "mechanical/P-626", "mechanical/P-701"),
        formula=_formula,
    )
)
