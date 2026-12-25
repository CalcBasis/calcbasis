"""mechanical/G-6208 — room for the brace end on a corner gusset that must fold out of plane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6208"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
AISC_341 = Source(
    title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
    publisher="American Institute of Steel Construction",
    section="Commentary to section F2.6c",
    note="The commentary gives the linear zone of two plate thicknesses and the elliptical zone of eight plate "
    "thicknesses for corner gussets. Method cited; text not reproduced. Read on 2026-12-25.",
    url="https://www.aisc.org/standards",
    license_status="method_cited",
)
NIST = Source(
    title="NIST GCR 13-917-24, Seismic Design of Steel Special Concentrically Braced Frame Systems",
    publisher="National Institute of Standards and Technology",
    url="https://www.nehrp.gov/pdf/nistgcr13-917-24.pdf",
    license_status="method_cited",
    section="5.6, gusset plates",
    note="Read as extracted text on 2026-12-22. A straight hinge zone square to the brace is at least two plate "
    "thicknesses wide; the elliptical one is eight thicknesses. Method cited; text not reproduced.",
)
ROEDER = Source(
    title="C. W. Roeder and others, Gusset plate connections for seismic design",
    publisher="AISC",
    license_status="method_cited",
    section="Equations (1a), (1b) and (2) to (4c), corner gussets",
    note="Read as extracted text on 2026-12-22: the ellipse has the half axes a − 8·t and b − 8·t, and the length of the "
    "brace is counted from the imaginary corner of the gusset. The closed equations of the paper are approximate and "
    "damaged in the text, so they are not used. Method cited; text not reproduced.",
)
OWN = Source(
    title="CalcBasis derivation: brace corners against the ellipse and against the straight fold line",
    publisher="CalcBasis",
    license_status="own_derivation",
    section="Plane geometry",
    note="Both corners of the brace end are put on the ellipse and the shorter length counts. An ellipse is convex, so "
    "the whole end edge is then clear.",
)


def _ellipse_lap(a, b, angle, offset, half, thickness, multiple):
    """Longest lap from the free corner that keeps both brace corners inside the ellipse, or None."""
    p, q = a - multiple * thickness, b - multiple * thickness
    if min(p, q) <= 0.0:
        return None
    c, s = math.cos(angle), math.sin(angle)
    laps = []
    for eta in (offset + half, offset - half):
        k2 = (c / p) ** 2 + (s / q) ** 2
        k1 = eta * s * c * (1.0 / p**2 - 1.0 / q**2)
        k0 = eta**2 * ((s / p) ** 2 + (c / q) ** 2) - 1.0
        root = k1**2 - k2 * k0
        if root < 0.0:
            return None
        laps.append((math.sqrt(root) - k1) / k2)
    return min(laps)


def _formula(v, ctx):
    a, b, t = v["gusset_length"], v["gusset_height"], v["gusset_thickness"]
    angle, offset, half = math.radians(v["brace_angle"]), v["axis_offset"], v["brace_width"] / 2.0
    c, s = math.cos(angle), math.sin(angle)
    lap = _ellipse_lap(a, b, angle, offset, half, t, 8.0)
    if lap is None or lap <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the brace does not fit on the gusset with a clearance of eight thicknesses.",
            hint="Use a larger or a thinner gusset, or a narrower brace.",
        )
    corner = a * c + b * s
    straight = min(a * c, b * s) - 2.0 * t
    out = {
        "lap_ellipse": lap,
        "lap_straight": straight,
        "end_distance_ellipse": corner - lap,
        "end_distance_straight": corner - straight,
        "half_axis_a": a - 8.0 * t,
        "half_axis_b": b - 8.0 * t,
    }
    if straight <= 0.0:
        ctx.warn("no_straight_lap", "With the straight fold line the brace does not reach the gusset.")
    actual = v["brace_lap"]
    if actual is not None:
        out["straight_clearance"] = (min(a * c, b * s) - actual) / t
        low, high = 0.0, min(a, b) / t
        fits = _ellipse_lap(a, b, angle, offset, half, t, 0.0)
        if fits is None or fits < actual:
            high = 0.0
        for _ in range(100):
            mid = (low + high) / 2.0
            fits = _ellipse_lap(a, b, angle, offset, half, t, mid)
            if fits is not None and fits >= actual:
                low = mid
            else:
                high = mid
        out["ellipse_clearance"] = low
        if low < 8.0 - 1e-6 and out["straight_clearance"] < 2.0 - 1e-6:
            ctx.warn("cannot_fold", "The brace goes too far in. Neither fold zone has its full width.")
    return out


def _mm(name, text, symbol, **extra):
    return Param(name, text, unit="mm", symbol=symbol, **(_POS | extra))


register(
    Calculation(
        id=CALC_ID,
        name="Gusset plate fold clearance for seismic braces: 2t line and 8t ellipse",
        version="1.1.0",
        summary=(
            "How far a brace may lap onto a corner gusset that must fold when the brace buckles out of plane, with a "
            "straight fold zone of two thicknesses and with an elliptical one of eight thicknesses."
        ),
        keywords=(
            "gusset plate 2t clearance",
            "8t elliptical clearance gusset",
            "SCBF gusset hinge zone",
            "brace buckling out of plane gusset rotation",
            "special concentrically braced frame gusset",
            "fold line gusset plate",
            "抗震节点板 2t 净距",
            "节点板 椭圆净距 8t",
            "支撑 平面外屈曲 节点板 转动",
        ),
        inputs=(
            _mm("gusset_length", "Length of the gusset along the beam, up to the free corner.", "a"),
            _mm("gusset_height", "Height of the gusset along the column, up to the free corner.", "b"),
            _mm("gusset_thickness", "Thickness of the gusset.", "t"),
            Param(
                "brace_angle",
                "Angle between the brace and the beam.",
                unit="deg",
                symbol="α",
                hard_min=15.0,
                hard_max=75.0,
            ),
            _mm("brace_width", "Width of the brace end in the plane of the gusset.", "w"),
            _mm(
                "axis_offset",
                "Distance from the free corner to the brace axis, positive toward the column.",
                "o",
                hard_min=-1000.0,
                hard_min_exclusive=False,
                hard_max=1000.0,
                default=0.0,
                default_reason="A gusset is usually sized so that the brace axis meets its free corner.",
            ),
            _mm(
                "brace_lap", "Lap of the brace on the gusset, along the axis from the free corner.", "l", required=False
            ),
        ),
        outputs=(
            Output("lap_ellipse", "Longest lap with the ellipse of eight thicknesses.", "mm", "l_8t"),
            Output("lap_straight", "Longest lap with the straight zone of two thicknesses.", "mm", "l_2t"),
            Output("ellipse_clearance", "Clearance to the ellipse, in thicknesses.", "1", "N_e"),
            Output("straight_clearance", "Clearance to the straight fold line, in thicknesses.", "1", "N_s"),
            Output("end_distance_ellipse", "From the inner corner to the brace end, ellipse.", "mm", "d_8t"),
            Output("end_distance_straight", "From the inner corner to the brace end, straight.", "mm", "d_2t"),
            Output("half_axis_a", "Half axis of the ellipse along the beam.", "mm", "a_e", intermediate=True),
            Output("half_axis_b", "Half axis of the ellipse along the column.", "mm", "b_e", intermediate=True),
        ),
        formulas=(
            "l_2t = min(a·cos α, b·sin α) − 2·t",
            "a_e = a − 8·t, b_e = b − 8·t",
            "η = o ± w/2",
            "x = l·cos α + η·sin α, y = l·sin α − η·cos α",
            "(x/a_e)² + (y/b_e)² = 1 gives l for each η; l_8t is the smaller",
            "d = a·cos α + b·sin α − l",
            "N_s = [min(a·cos α, b·sin α) − l]/t",
        ),
        assumptions=(
            "The gusset is a rectangle that is held along the full length a and the full height b.",
            "The distances x and y run from the free corner toward the column and toward the beam.",
            "The distance d is measured parallel to the brace, from the corner between beam and column.",
        ),
        limitations=(
            "Out-of-plane buckling only. A knife plate for in-plane buckling needs three thicknesses and is not covered.",
            "Gussets at the middle of a beam, tapered gussets and gussets held on one side are not covered.",
            "Strength and buckling of the gusset are in mechanical/G-6203, forces in mechanical/G-8503.",
            "Read your seismic code. This page gives the geometry, not the full set of rules.",
        ),
        sources=(AISC_341, NIST, ROEDER, OWN),
        related=("mechanical/G-6203", "mechanical/G-8503", "mechanical/G-6201"),
        formula=_formula,
    )
)
