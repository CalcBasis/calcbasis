"""mechanical/Q-7205 — stability of a compression system by the B parameter."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GREITZER, SURGE_MODEL, scope_error

CALC_ID = "mechanical/Q-7205"


def _formula(v, ctx):
    slope, load = v["compressor_slope"], v["throttle_slope"]
    inertia = v["duct_area"] * v["duct_length"]
    b = v["tip_speed"] / (2.0 * v["sound_speed"]) * math.sqrt(v["plenum_volume"] / inertia)
    if not 1e-4 <= b <= 1e3 or not 1e-3 <= load <= 1e6 or abs(slope) > 1e6:
        raise scope_error(CALC_ID, "B or a slope is far outside real machines.", "Check volume, duct and slopes.")
    omega = v["sound_speed"] * math.sqrt(v["duct_area"] / (v["plenum_volume"] * v["duct_length"]))
    half = 0.5 * (b * slope - 1.0 / (b * load))
    root = half**2 - 1.0 + slope / load
    dynamic = 1.0 / (b**2 * load)
    out = {
        "b_parameter": b,
        "helmholtz_frequency": omega / (2.0 * math.pi),
        "dynamic_limit": dynamic,
        "allowed_slope": min(dynamic, load),
        "growth_rate": omega * (half + math.sqrt(max(0.0, root))),
        "oscillation_frequency": omega * math.sqrt(max(0.0, -root)) / (2.0 * math.pi),
    }
    if slope > 0.0:
        critical = 1.0 / math.sqrt(slope * load)
        out["critical_b"] = critical
        out["largest_volume"] = 4.0 * inertia * (critical * v["sound_speed"] / v["tip_speed"]) ** 2
    if slope >= load:
        ctx.warn(
            "static_instability", "The compressor curve is steeper than the throttle curve: the point cannot be held."
        )
    elif slope >= dynamic:
        ctx.warn("dynamic_instability", "Small disturbances grow: the system goes into surge.")
    elif slope > 0.0:
        ctx.warn("left_of_peak", "The point lies left of the peak of the curve and is held only by the small plenum.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stability of a compression system by the B parameter",
        version="1.0.0",
        summary="B parameter of Greitzer for a compressor with its duct and plenum, the Helmholtz frequency, the slope of the compressor curve at which small disturbances grow into surge, and the largest plenum that stays stable.",
        keywords=(
            "Greitzer B parameter",
            "surge",
            "compression system stability",
            "plenum volume",
            "Helmholtz frequency",
            "dynamic instability",
            "喘振",
            "B 参数",
            "系统稳定性",
            "容腔",
            "亥姆霍兹频率",
        ),
        inputs=(
            Param(
                "tip_speed",
                "Tip speed of the impeller, or blade speed at mid span.",
                unit="m/s",
                symbol="u",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=700.0,
            ),
            Param(
                "sound_speed",
                "Speed of sound in the plenum.",
                unit="m/s",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plenum_volume",
                "Volume between the compressor and the throttle or check valve.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "duct_area",
                "Flow area of the compressor duct, for example the impeller inlet.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "duct_length",
                "Equal length of the compressor and its duct with that area.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressor_slope",
                "Slope of the compressor curve at the working point, pressure coefficient Δp/(ρ·u²/2) over flow coefficient c/u. It is negative right of the peak.",
                symbol="m_c",
            ),
            Param(
                "throttle_slope",
                "Slope of the throttle curve in the same coefficients.",
                symbol="m_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("b_parameter", "B parameter.", "1", "B"),
            Output("helmholtz_frequency", "Helmholtz frequency of duct and plenum.", "Hz", "f_H"),
            Output("dynamic_limit", "Slope of the compressor curve at which disturbances start to grow.", "1", "m_d"),
            Output("allowed_slope", "Smaller of this slope and that of the throttle.", "1", "m_z"),
            Output("growth_rate", "Rate at which a small disturbance grows; negative when it dies out.", "1/s", "s"),
            Output("oscillation_frequency", "Frequency of the disturbance; zero without oscillation.", "Hz", "f"),
            Output("critical_b", "B parameter at which this slope becomes unstable.", "1", "B_c"),
            Output("largest_volume", "Largest plenum that stays stable at this slope.", "m**3", "V_max"),
        ),
        formulas=(
            "B = u/(2·a)·√(V/(A·L)), f_H = a/(2·π)·√(A/(V·L))",
            "dφ/dτ = B·(ψ_c − ψ), dψ/dτ = (φ − φ_t)/B, τ = 2·π·f_H·t",
            "stable for m_c < m_d = 1/(B²·m_t) and m_c < m_t",
            "σ = (B·m_c − 1/(B·m_t))/2, λ = σ ± √(σ² − 1 + m_c/m_t)",
        ),
        assumptions=(
            "The gas in the duct moves as one body and the gas in the plenum is compressed without loss of entropy.",
            "The compressor follows its steady curve at once.",
            "The throttle has no inertia, and disturbances are small.",
        ),
        limitations=(
            "Stall cells that turn with the impeller are not covered and can come first.",
            "Large disturbances can start surge at a point that is stable for small ones.",
            "A surge line for protection must come from a test or from the maker, with a margin.",
        ),
        sources=(
            GREITZER,
            SURGE_MODEL,
        ),
        related=(
            "mechanical/Q-7201",
            "mechanical/Q-7203",
            "mechanical/Q-7202",
        ),
        formula=_formula,
    )
)
