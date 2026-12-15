"""mechanical/P-701 — allowable pipe span between supports by bending stress and by deflection."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .p602_restrained_thermal_stress import ELASTIC_MODULUS
from .p603_pressure_stresses import OUTSIDE_DIAMETER, WALL, section

CALC_ID = "mechanical/P-701"

BEAM_THEORY = Source(
    title="Euler-Bernoulli beam under uniform load: maximum moment and deflection for simply supported and "
    "fixed-ended spans",
    license_status="public_domain",
    note="M = wL²/8 and δ = 5wL⁴/(384EI) for simple supports; M = wL²/12 and δ = wL⁴/(384EI) for fixed ends. "
    "Standard results found in any strength of materials text.",
)
PIPING_PRACTICE = Source(
    title="Piping practice for continuous runs: moment wL²/10, between the simply supported and fixed-ended values",
    license_status="method_cited",
    note="The moment coefficient 1/10 is the usual hand-calculation choice for a pipe run over many supports. The "
    "deflection coefficient used with it here, 3/384, is the arithmetic mean of the simply supported and fixed "
    "values and is this project's own choice; handbooks differ. Written from memory of common practice and not "
    "compared with a specific handbook or with MSS SP-58.",
)

# end condition -> (moment coefficient c_M in M = c_M·w·L², deflection coefficient c_δ in δ = c_δ·w·L⁴/(E·I))
END_CONDITIONS = {
    "simply_supported": (1.0 / 8.0, 5.0 / 384.0),
    "continuous_typical": (1.0 / 10.0, 3.0 / 384.0),
    "fixed_ends": (1.0 / 12.0, 1.0 / 384.0),
}


def _formula(v, ctx):
    sec = section(v["outside_diameter"], v["wall_thickness"], CALC_ID)
    c_m, c_d = END_CONDITIONS[v["end_condition"]]
    w = v["weight_per_length"]  # N/m, equal to 1e-3 N/mm
    w_mm = w * 1e-3
    e = v["elastic_modulus"] * 1e3  # MPa
    span_stress = (v["allowable_bending_stress"] * sec["modulus"] / (c_m * w_mm)) ** 0.5 / 1e3
    span_deflection = (v["allowable_deflection"] * e * sec["inertia"] / (c_d * w_mm)) ** 0.25 / 1e3
    span = min(span_stress, span_deflection)
    length = span * 1e3
    if span > 30.0:
        ctx.warn(
            "very_long_span",
            f"The calculated span is {span:.1f} m. Check the weight per length and its unit: it must include the "
            "pipe, its contents and any insulation.",
        )
    return {
        "allowable_span": span,
        "span_by_stress": span_stress,
        "span_by_deflection": span_deflection,
        "stress_governs": 1.0 if span_stress <= span_deflection else 0.0,
        "bending_stress": c_m * w_mm * length**2 / sec["modulus"],
        "deflection": c_d * w_mm * length**4 / (e * sec["inertia"]),
        "support_load": w * span / 1e3,
        "section_modulus": sec["modulus"] / 1e3,
        "moment_of_inertia": sec["inertia"] / 1e4,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Allowable pipe span between supports",
        version="1.0.0",
        summary=(
            "Longest span of a horizontal pipe between supports that keeps the weight bending stress and the "
            "mid-span sag within given limits, for a uniformly distributed weight. Returns the span by each "
            "criterion and the smaller of the two."
        ),
        keywords=(
            "pipe span",
            "support spacing",
            "allowable span",
            "pipe sag",
            "pipe deflection between supports",
            "管道跨距",
            "支架间距",
            "许用跨距",
            "管道挠度",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            WALL,
            Param(
                "weight_per_length",
                "Total weight per unit length: pipe metal plus contents plus insulation and cladding. Use the "
                "water-filled weight if the line will be hydrotested on these supports. P-105 gives the pipe and "
                "water weights.",
                unit="N/m",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ELASTIC_MODULUS,
            Param(
                "allowable_bending_stress",
                "Bending stress allowed for weight alone. This is only the part of the code allowable left after "
                "the longitudinal pressure stress; design offices often use a fixed fraction of the hot allowable "
                "stress. No default.",
                unit="MPa",
                symbol="S_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_deflection",
                "Mid-span sag allowed. Values of a few millimetres are usual for process piping; lines that must "
                "drain need a limit tied to the slope. No default.",
                unit="mm",
                symbol="δ_allow",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_condition",
                "How the span is held: 'simply_supported' (single span, or the conservative choice), "
                "'continuous_typical' (a run over many supports, the usual hand-calculation case) or 'fixed_ends' "
                "(both ends clamped against rotation).",
                kind="choice",
                choices=tuple(END_CONDITIONS),
                default="continuous_typical",
                default_reason="most pipe runs pass over several supports; choose simply_supported for a single "
                "span or to be conservative",
            ),
        ),
        outputs=(
            Output("allowable_span", "The smaller of the two spans.", "m", "L"),
            Output("span_by_stress", "Span at which the bending stress reaches the limit.", "m", "L_S"),
            Output("span_by_deflection", "Span at which the sag reaches the limit.", "m", "L_δ"),
            Output("stress_governs", "1 if the stress criterion gives the shorter span, 0 if deflection does.", "1"),
            Output("bending_stress", "Bending stress at the allowable span.", "MPa", "σ_b"),
            Output("deflection", "Sag at the allowable span.", "mm", "δ"),
            Output("support_load", "Weight carried by one intermediate support at the allowable span.", "kN", "R"),
            Output("section_modulus", "Section modulus of the pipe.", "cm**3", "Z", intermediate=True),
            Output("moment_of_inertia", "Moment of inertia of the pipe.", "cm**4", "I", intermediate=True),
        ),
        formulas=(
            "M = c_M·w·L²;  δ = c_δ·w·L⁴/(E·I)",
            "L_S = √(S_b·Z/(c_M·w))",
            "L_δ = (δ_allow·E·I/(c_δ·w))^(1/4)",
            "L = min(L_S, L_δ)",
            "c_M, c_δ = 1/8, 5/384 (simply supported); 1/10, 3/384 (continuous, typical); 1/12, 1/384 (fixed ends)",
        ),
        assumptions=(
            "Straight horizontal pipe of constant section with a uniformly distributed weight.",
            "The pipe behaves as an elastic beam; ovalisation and local stress at the support are not considered.",
            "The modulus of elasticity is the value at the operating temperature.",
        ),
        limitations=(
            "Valves, flanges and other concentrated weights shorten the span and are not included; put a support "
            "next to them.",
            "Changes of direction, risers and branch connections need shorter spans than a straight run.",
            "Does not check the natural frequency, wind, seismic or slug loads, or local stress at support "
            "attachments.",
            "Thin-walled large pipe and plastic pipe are usually limited by local effects or creep, not by this "
            "beam check.",
        ),
        sources=(BEAM_THEORY, PIPING_PRACTICE),
        related=("mechanical/P-105", "mechanical/P-606"),
        formula=_formula,
    )
)
