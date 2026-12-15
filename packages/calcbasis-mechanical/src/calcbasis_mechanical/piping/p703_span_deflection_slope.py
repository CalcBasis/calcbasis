"""mechanical/P-703 — sag and bending stress of a pipe span, and the slope needed so the span drains."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .p602_restrained_thermal_stress import ELASTIC_MODULUS
from .p603_pressure_stresses import OUTSIDE_DIAMETER, WALL, section
from .p701_allowable_span import BEAM_THEORY, END_CONDITIONS, PIPING_PRACTICE

CALC_ID = "mechanical/P-703"

DRAINAGE = Source(
    title="Slope at which a sagging span has no low point (derived from the beam deflection curves)",
    license_status="own_derivation",
    note="A sloped span drains fully when the slope of the line is at least the steepest upward slope of the "
    "deflection curve. Simply supported: the steepest slope is at the support, w·L³/(24·E·I) = 3.2·δ/L. Fixed "
    "ends: v′ = w·x·(L − x)·(L − 2x)/(12·E·I) peaks at x = L·(1 ± 1/√3)/2, giving w·L³/(124.7·E·I) = 3.08·δ/L. "
    "Handbooks round this to a drop between supports of four times the sag. For the continuous case this "
    "calculation uses the simply supported ratio 3.2, the larger of the two.",
)

WEIGHT_PER_LENGTH = Param(
    "weight_per_length",
    "Total weight per unit length: pipe metal plus contents plus insulation and cladding (mechanical/P-105 gives "
    "the pipe and water weights).",
    unit="N/m",
    symbol="w",
    hard_min=0.0,
    hard_min_exclusive=True,
)
SPAN = Param(
    "span",
    "Distance between supports.",
    unit="m",
    symbol="L",
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_max=30.0,
    range_reason="pipe spans above 30 m are bridges or suspended crossings, not beam spans between supports.",
)

# end condition -> steepest slope of the deflection curve as a multiple of δ/L
SLOPE_RATIO = {
    "simply_supported": 3.2,
    "continuous_typical": 3.2,
    "fixed_ends": 384.0 * 0.5 * (1.0 - 3.0**-0.5) * 0.5 * (1.0 + 3.0**-0.5) * 3.0**-0.5 / 12.0,
}


def _formula(v, ctx):
    sec = section(v["outside_diameter"], v["wall_thickness"], CALC_ID)
    c_m, c_d = END_CONDITIONS[v["end_condition"]]
    w_mm = v["weight_per_length"] * 1e-3
    length = v["span"] * 1e3
    e = v["elastic_modulus"] * 1e3
    deflection = c_d * w_mm * length**4 / (e * sec["inertia"])
    slope = SLOPE_RATIO[v["end_condition"]] * deflection / length
    given = v["pipe_slope"]
    if given is not None and given < slope * 1e3:
        ctx.warn(
            "span_does_not_drain",
            f"The pipe slope of {given:g} mm/m is less than the {slope * 1e3:.3g} mm/m needed: the sag leaves a "
            f"low point in the span where liquid collects. Shorten the span or steepen the line.",
        )
    if deflection > length / 300.0:
        ctx.warn(
            "large_deflection",
            f"The sag of {deflection:.1f} mm is more than 1/300 of the span. Check the weight, the span and "
            "their units; a real line with this sag needs more supports.",
        )
    return {
        "deflection": deflection,
        "bending_stress": c_m * w_mm * length**2 / sec["modulus"],
        "minimum_drainage_slope": slope * 1e3,
        "minimum_drop_between_supports": slope * length,
        "support_load": v["weight_per_length"] * v["span"] / 1e3,
        "deflection_ratio": length / deflection,
        "moment_of_inertia": sec["inertia"] / 1e4,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pipe span deflection and drainage slope",
        version="1.0.0",
        summary=(
            "Mid-span sag and weight bending stress of a horizontal pipe span of given length under a uniform "
            "weight, and the smallest slope of the line at which the sagging span still drains completely."
        ),
        keywords=(
            "pipe deflection",
            "pipe sag between supports",
            "drainage slope pipe",
            "pocketing pipe span",
            "pipe span bending stress",
            "管道挠度",
            "防积液坡度",
            "管道下垂",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            WALL,
            WEIGHT_PER_LENGTH,
            ELASTIC_MODULUS,
            SPAN,
            Param(
                "end_condition",
                "How the span is held: 'simply_supported' (single span, or the conservative choice), "
                "'continuous_typical' (a run over many supports) or 'fixed_ends' (both ends clamped against "
                "rotation).",
                kind="choice",
                choices=tuple(END_CONDITIONS),
                default="continuous_typical",
                default_reason="most pipe runs pass over several supports; choose simply_supported for a single "
                "span or to be conservative",
            ),
            Param(
                "pipe_slope",
                "Slope of the line, to check whether the span drains. Leave out to get only the required slope.",
                unit="mm/m",
                symbol="i",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("deflection", "Largest sag in the span.", "mm", "δ"),
            Output("bending_stress", "Largest weight bending stress.", "MPa", "σ_b"),
            Output("minimum_drainage_slope", "Smallest slope of the line that leaves no low point.", "mm/m", "i_min"),
            Output(
                "minimum_drop_between_supports",
                "Elevation difference between the two supports at that slope.",
                "mm",
                "Δh_min",
            ),
            Output("support_load", "Weight carried by one intermediate support.", "kN", "R"),
            Output("deflection_ratio", "Span over sag, L/δ.", "1", intermediate=True),
            Output("moment_of_inertia", "Moment of inertia of the pipe.", "cm**4", "I", intermediate=True),
        ),
        formulas=(
            "δ = c_δ·w·L⁴/(E·I)",
            "σ_b = c_M·w·L²/Z",
            "i_min = c_i·δ/L, Δh_min = i_min·L",
            "c_M, c_δ, c_i = 1/8, 5/384, 3.2 (simply supported); 1/10, 3/384, 3.2 (continuous, typical); "
            "1/12, 1/384, 3.08 (fixed ends)",
        ),
        assumptions=(
            "Straight pipe of constant section with a uniformly distributed weight, behaving as an elastic beam.",
            "The slope is small, so the sag is the same as for a level span.",
            "The modulus of elasticity is the value at the operating temperature.",
        ),
        limitations=(
            "Valves, flanges and other concentrated weights add sag and are not included.",
            "The continuous case uses blended coefficients (see mechanical/P-701), not the exact curve of a "
            "particular run; end spans sag more than interior spans.",
            "Creep sag of plastic and hot lines and settlement of supports are not covered; allow margin on the "
            "slope for both.",
        ),
        sources=(BEAM_THEORY, PIPING_PRACTICE, DRAINAGE),
        related=("mechanical/P-701", "mechanical/P-702", "mechanical/P-105", "mechanical/P-628"),
        formula=_formula,
    )
)
