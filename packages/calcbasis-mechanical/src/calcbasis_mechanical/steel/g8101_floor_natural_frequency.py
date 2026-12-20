"""mechanical/G-8101 — natural frequency of floor beams and girders from their deflection, Dunkerley combination."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8101"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
G = 9810.0  # mm/s²

BEAM_VIBRATION = Source(
    title="Fundamental frequency of a simply supported uniform beam and Dunkerley's combination rule (classical "
    "structural dynamics)",
    license_status="public_domain",
    note="f = (π/2)·√(E·I·g/(w·L⁴)) for a simply supported beam carrying a uniform weight w per unit length. With "
    "the mid-span deflection Δ = 5wL⁴/(384EI) this is f = (π/2)·√(5/384)·√(g/Δ) = 0.18·√(g/Δ). Dunkerley's "
    "lower-bound estimate for two flexible elements in series: 1/f_n² = 1/f_j² + 1/f_g². Using the beam and girder "
    "deflections under the weight that vibrates is an own simplification commonly used for floors.",
)


def beam_frequency(deflection_mm: float) -> float:
    """Fundamental frequency (Hz) from the mid-span deflection (mm) under the weight that vibrates."""
    return math.pi / 2.0 * math.sqrt(5.0 / 384.0) * math.sqrt(G / deflection_mm)


def _deflection(w, span, e, i):
    return 5.0 * w * span**4 / (384.0 * e * i)  # w in N/mm


def _formula(v, ctx):
    e = v["elastic_modulus"]
    dj = _deflection(v["beam_load"], v["beam_span"], e, v["beam_inertia"])
    fj = beam_frequency(dj)
    out = {"beam_deflection": dj, "beam_frequency": fj, "system_frequency": fj}
    if v["girder_span"] is not None and v["girder_load"] is not None and v["girder_inertia"] is not None:
        dg = _deflection(v["girder_load"], v["girder_span"], e, v["girder_inertia"])
        fg = beam_frequency(dg)
        fn = 1.0 / math.sqrt(1.0 / fj**2 + 1.0 / fg**2)
        out.update({"girder_deflection": dg, "girder_frequency": fg, "system_frequency": fn,
                    "combined_deflection": dj + dg})  # fmt: skip
    else:
        ctx.warn("rigid_supports", "No girder given: the beam supports are taken as rigid.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Floor beam and girder natural frequency (deflection method, Dunkerley)",
        version="1.0.0",
        summary=(
            "Fundamental vertical frequency of a simply supported floor beam from its deflection under the weight "
            "that vibrates (dead load plus the expected part of the live load), optionally combined with the "
            "girder that supports it by Dunkerley's rule."
        ),
        keywords=(
            "floor natural frequency",
            "beam natural frequency",
            "0.18 sqrt(g/delta)",
            "Dunkerley",
            "floor vibration frequency",
            "楼盖 自振频率",
            "梁 自振频率",
            "楼盖振动 频率",
        ),
        inputs=(
            Param("beam_span", "Span of the floor beam (joist).", unit="mm", symbol="L_j", **_POS),
            Param(
                "beam_load",
                "Weight per unit length carried by the beam while vibrating.",
                unit="kN/m",
                symbol="w_j",
                **_POS,
            ),
            Param(
                "beam_inertia",
                "Second moment of area of the beam (composite if it acts compositely).",
                unit="mm**4",
                symbol="I_j",
                **_POS,
            ),
            Param("girder_span", "Span of the supporting girder.", unit="mm", symbol="L_g", required=False, **_POS),
            Param(
                "girder_load",
                "Equivalent uniform weight per unit length on the girder.",
                unit="kN/m",
                symbol="w_g",
                required=False,
                **_POS,
            ),
            Param(
                "girder_inertia",
                "Second moment of area of the girder.",
                unit="mm**4",
                symbol="I_g",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                required=False,
                default=200000.0,
                default_reason="Steel, as in AISC 360.",
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output(
                "system_frequency", "Frequency of the beam-girder system (beam alone without a girder).", "Hz", "f_n"
            ),
            Output("beam_frequency", "Beam frequency on rigid supports.", "Hz", "f_j"),
            Output("girder_frequency", "Girder frequency.", "Hz", "f_g"),
            Output(
                "beam_deflection",
                "Beam mid-span deflection under the vibrating weight.",
                "mm",
                "Δ_j",
                intermediate=True,
            ),
            Output("girder_deflection", "Girder mid-span deflection.", "mm", "Δ_g", intermediate=True),
            Output("combined_deflection", "Δ_j + Δ_g.", "mm", "Δ_j + Δ_g", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "Δ = 5wL⁴/(384EI)",
            "f = (π/2)·√(EIg/(wL⁴)) = 0.18·√(g/Δ)",
            "1/f_n² = 1/f_j² + 1/f_g²",
        ),
        assumptions=("Simply supported uniform members, mass uniformly distributed, g = 9.81 m/s².",),
        limitations=(
            "Gives frequencies only, not acceleration response; continuous beams, cantilevers and column "
            "shortening are not covered.",
        ),
        sources=(BEAM_VIBRATION,),
        related=("mechanical/G-8006",),
        formula=_formula,
    )
)
