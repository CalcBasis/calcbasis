"""mechanical/G-9502 — sag, tension and length of a cable between level supports: parabola and catenary."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9502"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

CABLE = Source(
    title="Statics of a perfectly flexible cable (Irvine, Cable Structures; Timoshenko & Young, Engineering Mechanics)",
    license_status="public_domain",
    note="Load uniform along the span: parabola, H = w·L²/(8·f). Load uniform along the cable: catenary, "
    "y = a·(cosh(x/a) − 1) with a = H/w.",
)


def parabola_length(span: float, sag: float) -> float:
    """Exact arc length of a parabola of given span and sag."""
    n = 4.0 * sag / span
    return span / 2.0 * (math.sqrt(1.0 + n**2) + math.asinh(n) / n)


def catenary_parameter(span: float, sag: float) -> float:
    """Catenary parameter a = H/w for a given span and sag, by bisection on f = a·(cosh(L/2a) − 1)."""
    low, high = span / 1400.0, span**2 / (8.0 * sag) * 2.0 + span
    for _ in range(200):
        mid = 0.5 * (low + high)
        if mid * (math.cosh(span / (2.0 * mid)) - 1.0) > sag:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def _formula(v, ctx):
    span = v["span"]
    w = v["load"]
    sag, tension = v["sag"], v["horizontal_tension"]
    if (sag is None) == (tension is None):
        raise CalcError(
            "invalid_value" if sag is not None else "missing_input",
            "Give exactly one of sag and horizontal_tension.",
            hint="Give the sag to get the tension, or the horizontal tension to get the sag.",
        )
    if v["profile"] == "parabola":
        if sag is None:
            sag = w * span**2 / (8.0 * tension)
        else:
            tension = w * span**2 / (8.0 * sag)
        slope = 4.0 * sag / span
        length = parabola_length(span, sag)
        vertical = w * span / 2.0
    else:
        if sag is None:
            a = tension / w
            if span / (2.0 * a) > 700.0:
                raise CalcError(
                    "out_of_scope",
                    "The horizontal tension is far too small for this span and load: the cable would hang "
                    "almost vertically.",
                    hint="Give a horizontal tension of at least a few per cent of load × span.",
                )
            sag = a * (math.cosh(span / (2.0 * a)) - 1.0)
        else:
            a = catenary_parameter(span, sag)
            tension = w * a
        slope = math.sinh(span / (2.0 * a))
        length = 2.0 * a * slope
        vertical = w * length / 2.0
    if sag / span > 0.5:
        raise CalcError(
            "out_of_scope",
            f"The sag is {sag / span:.2f} of the span; {CALC_ID} covers sags up to half the span.",
            hint="Increase the tension or reduce the sag.",
        )
    if v["profile"] == "parabola" and sag / span > 0.125:
        ctx.warn(
            "deep_parabola",
            f"The sag is 1/{span / sag:.1f} of the span. If the load is the cable's own weight, the parabola "
            "underestimates the tension at this depth; use the catenary.",
        )
    return {
        "sag": sag * 1e3,
        "horizontal_tension": tension,
        "max_tension": math.hypot(tension, vertical),
        "cable_length": length,
        "excess_length": (length - span) * 1e3,
        "sag_ratio": sag / span,
        "end_angle": math.degrees(math.atan(slope)),
        "vertical_reaction": vertical,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cable sag, tension and length",
        version="1.0.0",
        summary=(
            "Sag, horizontal tension, largest tension, length and end slope of a cable hung between two "
            "supports at the same level. The parabola applies to a load uniform along the span (a deck hung "
            "from the cable, or a shallow cable); the catenary to a load uniform along the cable (its own "
            "weight, ice). Give the sag to get the tension, or the horizontal tension to get the sag."
        ),
        keywords=(
            "cable sag",
            "cable tension",
            "catenary",
            "parabolic cable",
            "cable length",
            "guy wire sag",
            "悬索垂度",
            "悬链线",
            "抛物线索",
            "索张力",
            "索长",
        ),
        inputs=(
            Param("span", "Horizontal distance between the supports.", unit="m", symbol="L", **_POS),
            Param(
                "load",
                "Uniform load: per metre of span for the parabola, per metre of cable for the catenary.",
                unit="kN/m",
                symbol="w",
                **_POS,
            ),
            Param(
                "profile",
                "parabola: load uniform along the span. catenary: load uniform along the cable.",
                kind="choice",
                choices=("parabola", "catenary"),
            ),
            Param(
                "sag", "Sag at midspan. Give this or horizontal_tension.", unit="m", symbol="f", required=False, **_POS
            ),
            Param(
                "horizontal_tension",
                "Horizontal component of the cable tension. Give this or sag.",
                unit="kN",
                symbol="H",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("sag", "Sag at midspan.", "mm", "f"),
            Output("horizontal_tension", "Horizontal component of the tension, constant along the cable.", "kN", "H"),
            Output("max_tension", "Largest tension, at the supports.", "kN", "T_max"),
            Output("cable_length", "Length of the cable between the supports under load.", "m", "S"),
            Output("excess_length", "Cable length minus span.", "mm", "S − L"),
            Output("sag_ratio", "Sag divided by span.", "1", "f/L"),
            Output("end_angle", "Slope of the cable at the supports, from the horizontal.", "deg", "θ"),
            Output("vertical_reaction", "Vertical reaction at each support.", "kN", "V", intermediate=True),
        ),
        formulas=(
            "H = w·L²/(8·f)",
            "T_max = H·√(1 + 16·(f/L)²)",
            "S ≈ L·(1 + 8·(f/L)²/3)",
            "f = a·(cosh(L/(2·a)) − 1)",
            "S = 2·a·sinh(L/(2·a))",
            "T_max = H + w·f",
        ),
        assumptions=(
            "The cable is perfectly flexible and inextensible in this calculation; the supports are at the same level.",
            "The first three lines are the parabola; the length is evaluated exactly, the series shown is "
            "its shallow-cable approximation. The last three are the catenary, with a = H/w.",
        ),
        limitations=(
            "Supports at different levels, point loads and elastic stretch are not covered. For the change "
            "of tension with temperature, load or support movement use G-9504.",
            "The strength of the cable and its end fittings is a separate check.",
        ),
        sources=(CABLE,),
        related=("mechanical/G-9504", "mechanical/G-2006"),
        formula=_formula,
    )
)
