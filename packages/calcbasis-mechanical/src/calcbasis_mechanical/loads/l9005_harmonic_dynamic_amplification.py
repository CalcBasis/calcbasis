"""mechanical/L-9005 — response to a harmonic force."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._dynamics import derivation

CALC_ID = "mechanical/L-9005"


def _formula(v, ctx):
    r, zeta = v["forcing_frequency"] / v["natural_frequency"], v["damping_ratio"]
    denominator = math.hypot(1.0 - r * r, 2.0 * zeta * r)
    if denominator < 1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: undamped resonance has no steady response.",
            hint="Give a damping ratio above zero, or move the natural frequency away.",
        )
    amplification = 1.0 / denominator
    transmissibility = math.hypot(1.0, 2.0 * zeta * r) * amplification
    if 0.8 < r < 1.25:
        ctx.warn("near_resonance", f"The frequency ratio is {r:.3g}: small changes of mass or stiffness matter here.")
    out = {
        "amplification": amplification,
        "transmissibility": transmissibility,
        "frequency_ratio": r,
        "phase_angle": math.degrees(math.atan2(2.0 * zeta * r, 1.0 - r * r)),
    }
    if 0.0 < zeta < math.sqrt(0.5):
        out["peak_amplification"] = 1.0 / (2.0 * zeta * math.sqrt(1.0 - zeta**2))
    if v["force_amplitude"] is not None:
        out["equivalent_static_force"] = amplification * v["force_amplitude"]
        out["transmitted_force"] = transmissibility * v["force_amplitude"]
    if v["static_displacement"] is not None:
        out["dynamic_displacement"] = amplification * v["static_displacement"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Dynamic amplification under a harmonic load",
        version="1.0.0",
        summary="Steady-state dynamic amplification factor, phase, force transmissibility and largest possible amplification of a single-degree-of-freedom structure under a sinusoidal force.",
        keywords=(
            "dynamic amplification factor",
            "harmonic load",
            "resonance",
            "transmissibility",
            "forced vibration",
            "steady state response",
            "动力放大系数",
            "简谐荷载",
            "共振放大",
            "强迫振动",
            "力传递率",
        ),
        inputs=(
            Param("forcing_frequency", "Frequency of the force.", unit="Hz", symbol="f", hard_min=0.0),
            Param(
                "natural_frequency",
                "Natural frequency of the structure.",
                unit="Hz",
                symbol="f_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("damping_ratio", "Damping as a fraction of critical.", symbol="ζ", hard_min=0.0, hard_max=1.0),
            Param("force_amplitude", "Amplitude of the force.", unit="kN", symbol="F_0", required=False, hard_min=0.0),
            Param(
                "static_displacement",
                "Displacement if the amplitude acted as a static force.",
                unit="mm",
                symbol="u_st",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("amplification", "Dynamic amplification factor.", "1", "D"),
            Output("transmissibility", "Force passed to the support over the applied force.", "1", "TR"),
            Output("frequency_ratio", "Frequency ratio.", "1", "r"),
            Output("phase_angle", "Lag of the displacement behind the force.", "deg", "φ"),
            Output("peak_amplification", "Largest amplification over all frequencies.", "1", "D_max"),
            Output("equivalent_static_force", "Static force with the same peak displacement.", "kN", "D F_0"),
            Output("transmitted_force", "Force amplitude at the support.", "kN", "F_T"),
            Output("dynamic_displacement", "Displacement amplitude.", "mm", "u_0"),
        ),
        formulas=(
            "r = f/f_n",
            "D = 1/√[(1 − r²)² + (2 ζ r)²]",
            "TR = D √[1 + (2 ζ r)²]",
            "tan φ = 2 ζ r/(1 − r²)",
            "D_max = 1/(2 ζ √(1 − ζ²)), ζ < 1/√2",
        ),
        assumptions=(
            "Linear single-degree-of-freedom system with viscous damping.",
            "Steady state: the force has acted for many cycles.",
        ),
        limitations=(
            "Start-up through resonance and several modes are not covered.",
            "For the choice of machine mounts use mechanical/M-5604.",
        ),
        sources=(derivation("Forced vibration", "steady solution of m x'' + c x' + k x = F_0 sin ωt."),),
        related=(
            "mechanical/L-9001",
            "mechanical/L-9006",
            "mechanical/M-5604",
        ),
        formula=_formula,
    )
)
