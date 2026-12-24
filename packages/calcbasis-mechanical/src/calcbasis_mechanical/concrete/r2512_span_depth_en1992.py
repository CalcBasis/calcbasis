"""mechanical/R-2512 — Span to depth ratio that needs no deflection check (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    BAR_STRENGTH,
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1992,
)

CALC_ID = "mechanical/R-2512"
# K of Table 7.4N
SYSTEM = {"simple": 1.0, "end_span": 1.3, "interior_span": 1.5, "flat_slab": 1.2, "cantilever": 0.4}


def _formula(v, ctx):
    f, tension, press = v["concrete_strength"], v["steel_ratio"] / 100.0, v["compression_ratio"] / 100.0
    check_range("en1992", f, v["yield_strength"], CALC_ID)
    if press >= tension:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: compression_ratio must be below steel_ratio.",
            hint="Both are the steel that the moment needs, over width times effective depth.",
        )
    base, root = 1e-3 * math.sqrt(f), math.sqrt(f)
    if tension <= base:
        plain = 11.0 + 1.5 * root * base / tension + 3.2 * root * (base / tension - 1.0) ** 1.5
    else:
        plain = 11.0 + 1.5 * root * base / (tension - press) + root * math.sqrt(press / base) / 12.0
    system, span = v["system"], v["span"]
    stress = 500.0 / v["yield_strength"] * v["steel_provided"] / 100.0
    wide = 0.8 if v["wide_flange"] == "yes" else 1.0
    free = 8500.0 if system == "flat_slab" else 7000.0
    long = min(free / span, 1.0) if v["partitions"] == "yes" else 1.0
    limit = SYSTEM[system] * plain * stress * wide * long
    if v["steel_provided"] > 150.0:
        ctx.warn(
            "much_extra_steel",
            "The steel is more than 1.5 times what is needed. Several National Annexes do not let the ratio grow beyond that.",
        )
    result = {
        "limit": limit,
        "basic_ratio": plain,
        "system_factor": SYSTEM[system],
        "steel_factor": stress,
        "flange_factor": wide,
        "span_factor": long,
        "reference_ratio": 100.0 * base,
        "least_depth": span / limit,
    }
    if v["effective_depth"] is not None:
        ratio = span / v["effective_depth"]
        result.update({"ratio": ratio, "utilization": 100.0 * ratio / limit})
        if ratio > limit * (1.0 + 1e-9):
            ctx.warn(
                "too_slender",
                "The member is more slender than this limit. Make it deeper, add steel, or calculate the deflection.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Span to depth ratio that needs no deflection check (EN 1992-1-1)",
        version="1.0.0",
        summary="Largest ratio of span to effective depth of a beam or slab for which no deflection has to be calculated, to EN 1992-1-1, 7.4.2.",
        keywords=(
            "span to depth ratio",
            "deflection control",
            "slenderness",
            "serviceability",
            "slab thickness",
            "EN 1992",
            "Eurocode 2",
            "跨高比",
            "挠度免算",
            "梁高估算",
        ),
        inputs=(
            Param(
                "system",
                "simple: simply supported. end_span: end span of a continuous beam or slab. interior_span: span between two others. flat_slab: slab on columns without beams, with its longer span. cantilever: fixed at one end.",
                kind="choice",
                choices=("simple", "end_span", "interior_span", "flat_slab", "cantilever"),
            ),
            positive(
                "span",
                "Effective span. For slabs that span in two directions the shorter one, for flat slabs the longer one.",
                "mm",
                "l",
            ),
            positive("effective_depth", "Effective depth, to check it.", "mm", "d", False),
            Param(
                "steel_ratio",
                "Tension steel that the design moment needs at midspan, over b·d. For a cantilever at the support.",
                unit="percent",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=4.0,
            ),
            zero(
                "compression_ratio",
                "Compression steel that the design moment needs at the same place, over b·d.",
                "percent",
                "ρ'",
                "no compression steel",
            ),
            Param(
                "steel_provided",
                "Steel provided over steel needed.",
                unit="percent",
                symbol="ψ",
                default=100.0,
                default_reason="just the steel that is needed",
                hard_min=100.0,
                hard_max=300.0,
            ),
            CYLINDER,
            BAR_STRENGTH,
            Param(
                "wide_flange",
                "yes: a T-beam whose flange is more than 3 times as wide as the web.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a rectangle or a slab",
            ),
            Param(
                "partitions",
                "yes: the member carries partitions that a large deflection can damage.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="no such partitions",
            ),
        ),
        outputs=(
            Output("limit", "Largest ratio of span to effective depth.", "1", "λ_lim"),
            Output("least_depth", "Smallest effective depth for this span.", "mm", "d_min"),
            Output("ratio", "Ratio of span to effective depth.", "1", "λ"),
            Output("utilization", "Ratio over its limit.", "percent", "η"),
            Output("basic_ratio", "Ratio for a simple span, 500 MPa steel and no extra steel.", "1", "λ_0"),
            Output(
                "reference_ratio", "Steel ratio that parts lightly from highly stressed concrete.", "percent", "ρ_0"
            ),
            Output("system_factor", "Factor for the supports.", "1", "K"),
            Output("steel_factor", "Factor for the stress of the steel.", "1", "k_s"),
            Output("flange_factor", "Factor for wide flanges.", "1", "k_f"),
            Output("span_factor", "Factor for long spans with partitions.", "1", "k_l"),
        ),
        formulas=(
            "λ_lim = K·λ_0·k_s·k_f·k_l, d_min = l/λ_lim",
            "ρ ≤ ρ_0: λ_0 = 11 + 1.5·√f_ck·ρ_0/ρ + 3.2·√f_ck·(ρ_0/ρ − 1)^1.5",
            "ρ > ρ_0: λ_0 = 11 + 1.5·√f_ck·ρ_0/(ρ − ρ') + √f_ck·√(ρ'/ρ_0)/12",
            "ρ_0 = 0.001·√f_ck",
            "K = 1.0 (simple), 1.3 (end span), 1.5 (interior span), 1.2 (flat slab), 0.4 (cantilever)",
            "k_s = (500 MPa/f_yk)·ψ",
            "k_f = 0.8 for wide flanges, else 1",
            "with partitions: k_l = min(7 m/l, 1), flat slab: min(8.5 m/l, 1), else 1",
            "λ = l/d, η = λ/λ_lim",
        ),
        assumptions=(
            "The lasting load is about half of the design load, and the steel stress under service load is about 310 MPa for 500 MPa steel.",
            "The aim is a sag of at most span/250 under the lasting load, and span/500 after the partitions are built.",
        ),
        limitations=(
            SCOPE_EN,
            "For beams and slabs in buildings without axial force.",
            "The steel ratio must come from the design for strength first. As a first guess use 0.5 % for slabs and 1.5 % for beams.",
            "The code does not say which width counts for a T-beam. The width of the compressed flange gives the larger ratio.",
        ),
        sources=(en1992("7.4.2", "Span to depth ratios, Expressions (7.16) and (7.17), Table 7.4N."),),
        related=(
            "mechanical/R-2513",
            "mechanical/R-2501",
            "mechanical/C-1405",
        ),
        formula=_formula,
    )
)
