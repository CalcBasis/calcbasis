"""mechanical/G-8006 — deflection check of a single-span beam against a span/n limit."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8006"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# support -> (coefficient for w·L^4/(E·I), coefficient for P·L^3/(E·I)); P at midspan, or at the tip of a cantilever
COEFFICIENTS = {
    "simply_supported": (5.0 / 384.0, 1.0 / 48.0),
    "fixed_both_ends": (1.0 / 384.0, 1.0 / 192.0),
    "cantilever": (1.0 / 8.0, 1.0 / 3.0),
}

MECHANICS = Source(
    title="Elastic deflection of prismatic beams (Euler-Bernoulli beam theory; standard beam tables in any "
    "strength of materials text)",
    license_status="public_domain",
    note="Maximum deflection: simply supported 5·w·L⁴/(384·E·I) and P·L³/(48·E·I); both ends fixed "
    "w·L⁴/(384·E·I) and P·L³/(192·E·I); cantilever w·L⁴/(8·E·I) and P·L³/(3·E·I). The limit L/n is an "
    "input because it depends on the standard, the member and what it supports.",
)


def deflection(support: str, span: float, ei: float, w: float, p: float) -> float:
    """Maximum deflection in the units of span for w in force/length and p in force."""
    kw, kp = COEFFICIENTS[support]
    return (kw * w * span + kp * p) * span**3 / ei


def _formula(v, ctx):
    span = v["span"] * 1.0e3
    e = v["elastic_modulus"]
    inertia = v["moment_of_inertia"]
    w = v["uniform_load"]  # kN/m = N/mm
    p = v["point_load"] * 1.0e3
    if w == 0.0 and p == 0.0:
        raise CalcError(
            "invalid_value",
            "Both loads are zero.",
            hint="Give a uniform load, a point load, or both.",
        )
    n = v["limit_ratio"]
    delta = deflection(v["support"], span, e * inertia, w, p)
    allowable = span / n
    required = inertia * delta / allowable
    utilisation = delta / allowable
    if utilisation > 1.0 + 1.0e-9:
        ctx.warn(
            "limit_exceeded",
            f"The deflection is {utilisation:.2f} times the limit. The second moment of area would have to be "
            f"at least {required:.4g} mm⁴.",
        )
    return {
        "deflection": delta,
        "allowable_deflection": allowable,
        "utilisation": utilisation,
        "span_over_deflection": span / delta,
        "required_inertia": required,
        "deflection_uniform": deflection(v["support"], span, e * inertia, w, 0.0),
        "deflection_point": deflection(v["support"], span, e * inertia, 0.0, p),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam deflection check against a span limit",
        version="1.0.0",
        summary=(
            "Maximum elastic deflection of a simply supported, fixed-ended or cantilever beam under a uniform "
            "load, a point load or both, compared with a limit given as span/n. Returns the utilisation, the "
            "span-to-deflection ratio and the second moment of area needed to meet the limit."
        ),
        keywords=(
            "deflection check",
            "deflection limit",
            "span over 250",
            "span over 360",
            "required moment of inertia",
            "serviceability",
            "挠度校核",
            "挠度验算",
            "挠度限值",
            "容许挠度",
            "所需惯性矩",
            "正常使用极限状态",
        ),
        inputs=(
            Param(
                "support",
                "Support condition. For a cantilever the span is its length and the point load is at the tip; "
                "otherwise the point load is at midspan.",
                kind="choice",
                choices=("simply_supported", "fixed_both_ends", "cantilever"),
            ),
            Param("span", "Span, or the length of a cantilever.", unit="m", symbol="L", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
            Param("moment_of_inertia", "Second moment of area of the beam.", unit="mm**4", symbol="I", **_POS),
            Param(
                "limit_ratio",
                "The n of the limit span/n, for example 250 for span/250. Take it from the design standard "
                "for the member and the load combination being checked.",
                unit="1",
                symbol="n",
                **_POS,
            ),
            Param(
                "uniform_load",
                "Uniform load over the whole span, as an unfactored (serviceability) value.",
                unit="kN/m",
                symbol="w",
                hard_min=0.0,
                default=0.0,
                default_reason="No uniform load.",
            ),
            Param(
                "point_load",
                "Point load at midspan, or at the tip of a cantilever, as an unfactored value.",
                unit="kN",
                symbol="P",
                hard_min=0.0,
                default=0.0,
                default_reason="No point load.",
            ),
        ),
        outputs=(
            Output("deflection", "Maximum deflection.", "mm", "δ"),
            Output("allowable_deflection", "The limit span/n.", "mm", "δ_lim"),
            Output("utilisation", "Deflection over the limit; at most 1 to pass.", "1", "δ/δ_lim"),
            Output("span_over_deflection", "Span divided by the deflection.", "1", "L/δ"),
            Output("required_inertia", "Second moment of area that just meets the limit.", "mm**4", "I_req"),
            Output("deflection_uniform", "Part caused by the uniform load.", "mm", "δ_w", intermediate=True),
            Output("deflection_point", "Part caused by the point load.", "mm", "δ_P", intermediate=True),
        ),
        formulas=(
            "δ = k_w·w·L⁴/(E·I) + k_P·P·L³/(E·I)",
            "simply supported: k_w = 5/384, k_P = 1/48",
            "fixed both ends: k_w = 1/384, k_P = 1/192",
            "cantilever: k_w = 1/8, k_P = 1/3",
            "δ_lim = L/n",
            "I_req = I·δ/δ_lim",
        ),
        assumptions=(
            "The beam is prismatic and elastic; shear deformation is ignored.",
            "Loads are unfactored serviceability values. Which loads count (all loads, or variable loads "
            "only) depends on the standard that gives the limit.",
            "For a cantilever the limit is taken as length/n. Standards that express the cantilever limit "
            "on twice the length need n halved.",
        ),
        limitations=(
            "Only the three support conditions and the two load positions listed. Other cases are in the "
            "single-span beam formulas and the continuous beam calculations.",
            "No limit values are built in; n is an input.",
            "Precamber, ponding and vibration are not considered.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-3601", "mechanical/G-3608", "mechanical/G-3609"),
        formula=_formula,
    )
)
