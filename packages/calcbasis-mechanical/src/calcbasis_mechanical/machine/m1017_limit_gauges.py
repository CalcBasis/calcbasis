"""mechanical/M-1017 — limits of size of plug and gap gauges (IS 3455, ISO/R 1938)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive

CALC_ID = "mechanical/M-1017"
IS_3455 = Source(
    title="IS 3455:1971, Gauging practice for plain workpieces (first revision)",
    publisher="Indian Standards Institution, 1971",
    license_status="cite_only",
    section="10 and 11, table of formulae and sample calculations of 11.2",
    url="https://law.resource.org/pub/in/bis/S01/is.3455.1971.pdf",
    note="Follows ISO/R 1938. Tables 2 and 3 with the values of H, z, y and α are not reproduced; the values are inputs. Both sample "
    "calculations are verification cases.",
)


def _formula(v, ctx):
    lower, upper = v["lower_limit"], v["upper_limit"]
    if upper <= lower:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the upper limit of {upper:g} mm is not above the lower limit of {lower:g} mm.",
            hint="Give the two limits of size of the part; the upper one has to be larger.",
        )
    half, shift, margin, safety = (v[k] / 1e3 for k in ("gauge_tolerance", "go_offset", "wear_margin", "safety_zone"))
    half /= 2.0
    hole = v["part"] == "hole"
    sign = 1.0 if hole else -1.0
    go_limit, nogo_limit = (lower, upper) if hole else (upper, lower)
    go = go_limit + sign * shift
    nogo = nogo_limit - sign * safety
    wear = go_limit - sign * (margin - safety)
    left = sign * (nogo - go) - 2.0 * half
    if left <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a new GO gauge and the NO GO gauge would leave nothing of the tolerance of {upper - lower:.4g} mm.",
            hint="Check the unit of gauge_tolerance, go_offset and safety_zone: they are micrometres in the tables.",
        )
    if lower > 180.0 and safety == 0.0:
        ctx.warn(
            "safety_zone_missing",
            "Above 180 mm the standard moves the limits inwards by a safety zone. Give safety_zone.",
        )
    if upper <= 180.0 and safety > 0.0:
        ctx.warn("safety_zone_not_used", "Up to 180 mm the standard has no safety zone. Set safety_zone to zero.")
    if sign * (go - wear) <= half:
        ctx.warn("no_wear_reserve", "A new GO gauge at the end of its tolerance is already worn out. Check go_offset.")
    return {
        "go_low": go - half,
        "go_high": go + half,
        "wear_limit": wear,
        "nogo_low": nogo - half,
        "nogo_high": nogo + half,
        "go_size": go,
        "nogo_size": nogo,
        "tolerance_left": left,
        "tolerance_widest": sign * (nogo - wear) + half,
        "share_left": left / (upper - lower) * 100.0,
    }


def _micron(name, text, symbol, **more):
    return Param(name, text, unit="um", symbol=symbol, hard_min=0.0, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Limit gauges: GO and NO GO sizes with wear limit",
        version="1.0.0",
        summary="Limits of size of the GO and NO GO gauge for a hole or a shaft, the wear limit of the GO gauge, and what they leave of the "
        "tolerance of the part.",
        keywords=(
            "limit gauge",
            "plug gauge size",
            "gap gauge",
            "snap gauge",
            "GO NO GO gauge",
            "gauge wear limit",
            "ISO 1938",
            "GB/T 1957",
            "光滑极限量规",
            "塞规尺寸",
            "卡规尺寸",
            "通规止规",
            "量规磨损极限",
        ),
        inputs=(
            Param(
                "part",
                "Feature to be checked: hole with a plug gauge, shaft with a gap gauge.",
                kind="choice",
                choices=("hole", "shaft"),
            ),
            positive("upper_limit", "Upper limit of size of the part.", "mm", "G"),
            positive("lower_limit", "Lower limit of size of the part.", "mm", "K"),
            positive(
                "gauge_tolerance", "Manufacturing tolerance of the gauge (H for holes, H_1 for shafts).", "um", "H"
            ),
            _micron(
                "go_offset", "Distance of the middle of the new GO gauge from the GO limit, into the tolerance.", "z"
            ),
            _micron(
                "wear_margin",
                "How far the GO gauge may wear beyond the GO limit; zero from grade IT9 on.",
                "y",
                default=0.0,
                default_reason="part of grade IT9 or coarser",
            ),
            _micron(
                "safety_zone",
                "Safety zone for the uncertainty of measuring large gauges, above 180 mm only.",
                "α",
                default=0.0,
                default_reason="part of up to 180 mm",
            ),
        ),
        outputs=(
            Output("go_low", "Smallest size of the new GO gauge.", "mm", "GO_min"),
            Output("go_high", "Largest size of the new GO gauge.", "mm", "GO_max"),
            Output("wear_limit", "Size at which the GO gauge is worn out.", "mm", "GO_w"),
            Output("nogo_low", "Smallest size of the NO GO gauge.", "mm", "NG_min"),
            Output("nogo_high", "Largest size of the NO GO gauge.", "mm", "NG_max"),
            Output("tolerance_left", "Tolerance left to the workshop with the tightest new gauges.", "mm", "T_1"),
            Output("tolerance_widest", "Range of parts that the loosest worn gauges may let pass.", "mm", "T_2"),
            Output("share_left", "Share of the tolerance left with the tightest new gauges.", "percent", "q"),
            Output("go_size", "Middle size of the new GO gauge.", "mm", "GO", intermediate=True),
            Output("nogo_size", "Middle size of the NO GO gauge.", "mm", "NG", intermediate=True),
        ),
        formulas=(
            "hole: GO = K + z, GO_w = K − y + α, NG = G − α",
            "shaft: GO = G − z, GO_w = G + y − α, NG = K + α",
            "GO_min, GO_max = GO ∓ H/2; NG_min, NG_max = NG ∓ H/2",
            "T_1 = |NG − GO| − H, T_2 = |NG − GO_w| + H/2, q = T_1/(G − K)",
        ),
        assumptions=(
            "Gauge and part have 20 °C when they are used.",
            "Gauges of the tightest and loosest size are taken as perfect in form.",
        ),
        limitations=(
            "Take H, z, y and α from table 2 of the standard for the size range and the grade of the part.",
            "ISO 1938-1:2015 and GB/T 1957 were not read. Their values can differ; their tables fit the same formulas.",
            "A GO gauge should be as long as the fit, a NO GO gauge should touch at two points only (Taylor's principle).",
        ),
        sources=(IS_3455,),
        related=("mechanical/M-1003", "mechanical/M-1015"),
        formula=_formula,
    )
)
