"""mechanical/A-3705 — natural frequency of aluminium beams (mechanics)."""

from __future__ import annotations

from math import ceil, pi, sqrt

from calcbasis import Calculation, Output, Source, register

from ._en1999 import EPS, bad, choice, load, need, passes, positive

CALC_ID = "mechanical/A-3705"
# root of the frequency equation, share of the mass in the first mode (largest amplitude 1)
MODES = {
    "pinned_pinned": (pi, 0.5),
    "fixed_pinned": (3.926602312, 0.43903),
    "fixed_fixed": (4.730040745, 0.39648),
    "cantilever": (1.875104069, 0.25),
}


def _formula(v, ctx):
    root, share = MODES[v["support"]]
    young, length, mass = v["youngs_modulus"], v["span"], v["mass"]

    def natural(per_length):
        return root**2 / (2.0 * pi * (length / 1.0e3) ** 2) * sqrt(young * v["inertia"] / 1.0e6 / per_length)

    empty = natural(mass)
    low, high = v["slowest_step"], v["fastest_step"]
    if low >= high:
        raise bad("The slowest step rate is not below the fastest one.", "Check the two step rates.")
    order = max(1, ceil(empty / high * (1.0 - EPS)))
    out = {"frequency": empty, "frequency_loaded": natural(mass + v["people_mass"]), "harmonic": float(order)}
    if empty / order >= low * (1.0 - EPS):
        out["critical_step_rate"] = empty / order
        if order <= 2:
            ctx.warn("walking_resonance", f"Step {order} of the walking rhythm can meet the natural frequency.")
    modal = share * mass * length / 1.0e3
    out["modal_mass"] = modal
    if v["force_amplitude"] is not None:
        out["acceleration"] = v["force_amplitude"] / (2.0 * need(v, "damping", "The acceleration") * modal)
    uses = []
    if v["frequency_limit"] is not None:
        out["inertia_needed"] = v["inertia"] * (v["frequency_limit"] / empty) ** 2
        uses.append(v["frequency_limit"] / empty)
    if v["acceleration_limit"] is not None:
        need(v, "force_amplitude", "The acceleration limit")
        uses.append(out["acceleration"] / v["acceleration_limit"])
    if uses:
        out["utilization"] = max(uses)
        passes(ctx, out["utilization"], "The beam")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Natural frequency and walking vibration of aluminium beams",
        version="1.0.0",
        summary=(
            "First natural frequency of an aluminium beam with and without people on it, the step rate that "
            "can excite it, and the acceleration at resonance."
        ),
        keywords=(
            "natural frequency aluminium beam walkway",
            "walking vibration aluminum platform resonance",
            "aluminium beam acceleration people damping",
            "铝合金梁 自振 行走共振",
            "铝平台 走道 振动 加速度",
        ),
        inputs=(
            choice(
                "support",
                "Supports of the beam.",
                "pinned_pinned",
                "fixed_pinned",
                "fixed_fixed",
                "cantilever",
                default="pinned_pinned",
                default_reason="Single span on two supports.",
            ),
            positive("span", "Span or length of the cantilever.", "mm", "L"),
            positive("inertia", "Second moment of area of one beam.", "mm**4", "I"),
            positive("mass", "Mass per length that one beam always carries, with its own.", "kg/m", "m"),
            load(
                "people_mass",
                "Mass per length of the people on it.",
                "kg/m",
                "m_p",
                default=0.0,
                default_reason="Empty deck.",
            ),
            positive("damping", "Damping ratio of the structure.", "1", "ζ", hard_max=0.3, required=False),
            load(
                "force_amplitude",
                (
                    "Amplitude of the harmonic of the walking force that meets the natural frequency, acting where "
                    "the mode is largest."
                ),
                "N",
                "F_h",
                required=False,
            ),
            positive(
                "slowest_step",
                "Slowest step rate.",
                "Hz",
                "f_1",
                default=1.0,
                default_reason="Range for walking in EN 1991-2, 5.7.",
            ),
            positive(
                "fastest_step",
                "Fastest step rate.",
                "Hz",
                "f_2",
                default=3.0,
                default_reason="Range for walking in EN 1991-2, 5.7.",
            ),
            positive("frequency_limit", "Lowest natural frequency wanted.", "Hz", "f_min", required=False),
            positive("acceleration_limit", "Largest acceleration allowed.", "m/s**2", "a_lim", required=False),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
        ),
        outputs=(
            Output("frequency", "Natural frequency without people.", "Hz", "f"),
            Output("frequency_loaded", "Natural frequency with people.", "Hz", "f_p"),
            Output("harmonic", "Lowest harmonic of walking that can reach f.", "1", "h"),
            Output("critical_step_rate", "Step rate whose harmonic h meets f.", "Hz", "f_s"),
            Output("modal_mass", "Mass that moves in the first mode.", "kg", "M"),
            Output("acceleration", "Peak acceleration at resonance.", "m/s**2", "a"),
            Output("inertia_needed", "Second moment of area needed for f_min.", "mm**4", "I_req"),
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
        ),
        formulas=(
            "f = β²/(2·π·L²)·√(E·I/m), f_p likewise with m + m_p",
            "β = π (pinned), 3.9266 (fixed and pinned), 4.7300 (fixed), 1.8751 (cantilever)",
            "h = f/f_2, rounded up, at least 1; f_s = f/h",
            "M = μ·m·L; μ = 0.5, 0.4390, 0.3965, 0.25 in the same order",
            "a = F_h/(2·ζ·M)",
            "I_req = I·(f_min/f)²",
            "U = max(f_min/f, a/a_lim)",
        ),
        assumptions=(
            "The beam has the same section and mass over its length.",
            (
                "The walker stays where the mode is largest until the vibration is fully built up. This is on "
                "the safe side for a single person who walks across."
            ),
        ),
        limitations=(
            "Aluminium decks are light: a few people change the frequency and can shake the deck.",
            ("Groups in step, jumping and sideways motion are not covered. For footbridges see G-8111."),
            "Floors with beams and girders are softer than one beam (G-8101).",
        ),
        sources=(
            Source(
                title="Euler-Bernoulli beam and single-mode resonance (own derivation)",
                license_status="own_derivation",
                note=(
                    "The roots β solve the frequency equations of the uniform beam; the mass shares are the "
                    "integrals of the squared mode shapes with a largest value of 1. Resonance of one mode under a "
                    "harmonic force gives a = F/(2·ζ·M). The clause on vibration, EN 1999-1-1 7.2.3, leaves the "
                    "limits to the project."
                ),
            ),
        ),
        related=(
            "mechanical/G-8101",
            "mechanical/G-8111",
            "mechanical/A-3704",
        ),
        formula=_formula,
    )
)
