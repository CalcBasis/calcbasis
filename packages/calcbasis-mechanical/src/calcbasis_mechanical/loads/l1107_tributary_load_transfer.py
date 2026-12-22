"""mechanical/L-1107 — slab load transfer to edge beams by the 45° tributary rule (triangle and trapezoid)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-1107"
OWN = Source(
    title="CalcBasis note: 45° tributary split and fixed-end-moment equivalent loads",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Derived: 45° lines from the panel corners give triangles (peak q·lx/2) on the short edges and trapezoids "
    "on the long edges. Integrating w(x)·x(L − x)²/L² over each shape and equating it to w_e·L²/12 gives 5/8 for "
    "the triangle and 1 − 2α² + α³ for the trapezoid with ramps α·L; checked by numerical integration in the "
    "unit tests.",
)


def trapezoid_factor(alpha: float) -> float:
    """Uniform load with the same fixed-end moment as a trapezoid of peak 1 and ramps alpha·L at each end."""
    return 1.0 - 2.0 * alpha**2 + alpha**3


def _formula(v, ctx):
    lx, ly, q = v["short_span"], v["long_span"], v["area_load"]
    if lx > ly:
        lx, ly = ly, lx
        ctx.warn("swapped", "The spans were swapped so that the short span is lx.")
    p = q * lx / 2.0
    if v["slab_action"] == "one_way":
        return {"long_beam_peak": p, "long_beam_total": p * ly, "long_beam_equivalent": p, "short_beam_peak": 0.0,
                "short_beam_total": 0.0, "short_beam_equivalent": 0.0, "panel_total": q * lx * ly}  # fmt: skip
    alpha = lx / (2.0 * ly)
    if ly / lx > 2.0:
        ctx.warn("aspect", "ly/lx > 2: most load goes the short way; check whether the slab acts one way.")
    return {
        "long_beam_peak": p,
        "long_beam_total": p * (2.0 * ly - lx) / 2.0,
        "long_beam_equivalent": trapezoid_factor(alpha) * p,
        "short_beam_peak": p,
        "short_beam_total": p * lx / 2.0,
        "short_beam_equivalent": 5.0 / 8.0 * p,
        "ramp_ratio": alpha,
        "panel_total": q * lx * ly,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Slab-to-beam load transfer, triangular and trapezoidal (tributary area)",
        version="1.0.0",
        summary=(
            "Splits the area load of a rectangular slab panel among its four edge beams with 45° lines from the "
            "corners: triangles on the short beams, trapezoids on the long beams (or uniform strips for one-way "
            "slabs). Gives peak line loads, totals and the uniform loads with the same fixed-end moments (5/8 p "
            "and (1 − 2α² + α³) p)."
        ),
        keywords=(
            "tributary area",
            "load transfer",
            "trapezoidal load",
            "triangular load",
            "从属面积",
            "荷载传递",
            "梯形荷载",
            "三角形荷载",
            "板传梁",
        ),  # fmt: skip
        inputs=(
            Param(
                "short_span", "Short side of the panel.", unit="m", symbol="l_x", hard_min=0.0, hard_min_exclusive=True
            ),  # fmt: skip
            Param(
                "long_span", "Long side of the panel.", unit="m", symbol="l_y", hard_min=0.0, hard_min_exclusive=True
            ),  # fmt: skip
            Param("area_load", "Uniform load on the panel.", unit="kN/m^2", symbol="q", hard_min=0.0),
            Param(
                "slab_action",
                "two_way (45° lines) or one_way (all to the long beams).",
                kind="choice",
                choices=("two_way", "one_way"),
                default="two_way",
                default_reason="Panels supported on four sides are taken as two-way.",
            ),  # fmt: skip
        ),
        outputs=(
            Output("long_beam_peak", "Peak line load on each long beam.", "kN/m", "p"),
            Output(
                "long_beam_equivalent", "Equivalent uniform load on a long beam (fixed-end moment).", "kN/m", "q_{e,y}"
            ),  # fmt: skip
            Output(
                "short_beam_equivalent",
                "Equivalent uniform load on a short beam (fixed-end moment).",
                "kN/m",
                "q_{e,x}",
            ),  # fmt: skip
            Output("long_beam_total", "Total load on each long beam.", "kN", "W_y"),
            Output("short_beam_total", "Total load on each short beam.", "kN", "W_x"),
            Output("short_beam_peak", "Peak line load on each short beam.", "kN/m", "p_x", intermediate=True),
            Output("ramp_ratio", "Ramp length over long span, lx/(2ly).", "1", "α", intermediate=True),
            Output("panel_total", "Total panel load.", "kN", "q l_x l_y", intermediate=True),
        ),
        formulas=(
            "p = q l_x / 2; W_y = p (2 l_y − l_x)/2, W_x = p l_x / 2",
            "q_{e,x} = 5/8 p; q_{e,y} = (1 − 2α² + α³) p, α = l_x/(2 l_y)",
        ),
        assumptions=(
            "Beams on all four sides; an interior beam takes the sum from the panels on both sides.",
            "Equivalent loads match the fixed-end moment of the beam, as in common slab-beam practice.",
        ),
        limitations=("Equivalent loads are for moments only; shears and reactions use the totals.",),
        sources=(OWN,),
        related=("mechanical/L-1218", "mechanical/L-1207"),
        formula=_formula,
    )
)
