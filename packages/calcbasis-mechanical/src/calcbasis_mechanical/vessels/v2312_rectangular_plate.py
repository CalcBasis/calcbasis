"""mechanical/V-2312 — rectangular flat plate under uniform pressure: simply supported or clamped edges."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p231_fill_pressurizing_volume import ELASTIC_MODULUS

CALC_ID = "mechanical/V-2312"
EDGES = ("simply_supported", "clamped")

NAVIER = Source(
    title="Navier's double series for a simply supported rectangular plate under uniform load (Timoshenko and "
    "Woinowsky-Krieger, Theory of Plates and Shells, 2nd ed., McGraw-Hill, 1959, article 28)",
    license_status="public_domain",
    note="w = (16·q/(π⁶·D))·Σ sin(mπx/a)·sin(nπy/b)/(m·n·(m²/a² + n²/b²)²) over odd m and n, with "
    "D = E·t³/(12·(1 − ν²)); the moments follow by differentiation. The series is summed here to m, n = 399. "
    "It reproduces the textbook values for ν = 0.3 (square plate: w = 0.00406·q·a⁴/D, M = 0.0479·q·a²; "
    "sides 2 to 1: 0.01013, 0.1017 and 0.0464), which are quoted from memory and used in the unit tests.",
)
CLAMPED = Source(
    title="Rectangular plate with all edges clamped under uniform load: coefficients as tabulated in Roark's "
    "Formulas for Stress and Strain (Young and Budynas, table 11.4 case 8), after Timoshenko and "
    "Woinowsky-Krieger, article 44",
    license_status="method_cited",
    note="Stress at the middle of the long edges σ = β_1·q·b²/t², at the centre β_2·q·b²/t², deflection "
    "α·q·b⁴/(E·t³), for ν = 0.3 and a/b = 1, 1.2, 1.4, 1.6, 1.8, 2 and beyond. The coefficients are "
    "written from memory, not copied from the book, and were checked on 2026-12-17 against a "
    "finite-difference solution of the plate equation (80 intervals on the short side, extrapolated): "
    "all agree within 1 %. Values between the ratios are interpolated linearly; beyond a/b = 2 the "
    "long-strip values are used. The deflection coefficient is scaled by (1 − ν²)/0.91 for other Poisson's "
    "ratios; the edge stress does not depend on ν, the centre stress is for ν = 0.3.",
)

_RATIOS = (1.0, 1.2, 1.4, 1.6, 1.8, 2.0)
_BETA_EDGE = (0.3078, 0.3834, 0.4356, 0.4680, 0.4872, 0.4974)
_BETA_CENTRE = (0.1386, 0.1794, 0.2094, 0.2286, 0.2406, 0.2472)
_ALPHA = (0.0138, 0.0188, 0.0226, 0.0251, 0.0267, 0.0277)
_STRIP = (0.5, 0.25, 0.0284)


def clamped_coefficients(ratio: float) -> tuple[float, float, float]:
    """(β_1 edge, β_2 centre, α) of a clamped plate for long side over short side, ν = 0.3."""
    if ratio >= 2.0:
        return (_BETA_EDGE[-1], _BETA_CENTRE[-1], _ALPHA[-1]) if ratio == 2.0 else _STRIP
    for i in range(len(_RATIOS) - 1):
        low, high = _RATIOS[i], _RATIOS[i + 1]
        if ratio <= high:
            f = (ratio - low) / (high - low)
            return tuple(t[i] + f * (t[i + 1] - t[i]) for t in (_BETA_EDGE, _BETA_CENTRE, _ALPHA))
    raise AssertionError


def navier_centre(ratio: float, nu: float, terms: int = 399) -> tuple[float, float, float]:
    """Centre of a simply supported plate, short side b = 1, long side a = ratio, unit load and unit D:
    (w·D/(q·b⁴), M_short/(q·b²), M_long/(q·b²)); M_short bends the short span."""
    a = ratio
    w = m_x = m_y = 0.0
    for m in range(1, terms + 1, 2):  # along the long side a
        sm = 1.0 if m % 4 == 1 else -1.0
        for n in range(1, terms + 1, 2):  # along the short side b = 1
            sn = 1.0 if n % 4 == 1 else -1.0
            k = (m / a) ** 2 + n * n
            base = sm * sn / (m * n * k * k)
            w += base
            m_x += base * (m / a) ** 2  # curvature along a
            m_y += base * n * n  # curvature along b
    c = 16.0 / math.pi**6
    cm = 16.0 / math.pi**4
    return c * w, cm * (m_y + nu * m_x), cm * (m_x + nu * m_y)


def _formula(v, ctx):
    a, b, t = v["long_side"], v["short_side"], v["thickness"]
    if a < b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the long side {a:g} mm is shorter than the short side {b:g} mm.",
            hint="Give the longer side as long_side.",
        )
    q = v["pressure"] / 1e3  # MPa
    e, nu = v["elastic_modulus"] * 1e3, v["poisson_ratio"]
    ratio = a / b
    scale = q * b * b / (t * t)
    if v["edges"] == "simply_supported":
        cw, cm_short, cm_long = navier_centre(ratio, nu)
        alpha = cw * 12.0 * (1.0 - nu * nu)
        out = {
            "maximum_stress": 6.0 * cm_short * scale,
            "centre_stress_short_span": 6.0 * cm_short * scale,
            "centre_stress_long_span": 6.0 * cm_long * scale,
            "stress_coefficient": 6.0 * cm_short,
        }
        ctx.warn(
            "corners_must_be_held",
            "The largest stress is at the centre, across the short span. The corners of a simply supported "
            "plate tend to lift: they must be held down for these values to apply.",
        )
    else:
        beta_edge, beta_centre, alpha = clamped_coefficients(ratio)
        alpha *= (1.0 - nu * nu) / 0.91
        out = {
            "maximum_stress": beta_edge * scale,
            "edge_stress": beta_edge * scale,
            "centre_stress_short_span": beta_centre * scale,
            "stress_coefficient": beta_edge,
        }
        ctx.warn(
            "stress_at_edge",
            "The largest stress is at the middle of the long edges. Real edges are rarely fully clamped: "
            "the centre stress and the deflection are then larger, up to the simply supported values.",
        )
    deflection = alpha * q * b**4 / (e * t**3)
    out.update(maximum_deflection=deflection, deflection_coefficient=alpha, aspect_ratio=ratio)
    if deflection > 0.5 * t:
        ctx.warn(
            "large_deflection",
            f"The deflection is {deflection / t:.2g} times the thickness: membrane action stiffens the plate "
            "and small-deflection theory overstates deflection and stress.",
        )
    if t > b / 5.0:
        ctx.warn("thick_plate", f"t/b = {t / b:.2g}: shear deformation is not negligible in so thick a plate.")
    allowable = v["allowable_stress"]
    if allowable is not None:
        out["utilisation"] = out["maximum_stress"] / allowable
        if out["utilisation"] > 1.0:
            ctx.warn(
                "overstressed",
                f"Bending stress {out['maximum_stress']:.4g} MPa exceeds the allowable {allowable:.4g} MPa.",
            )
    return out


def _positive(name, text, unit, symbol, **kw):
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Rectangular flat plate under uniform pressure",
        version="1.0.0",
        summary=(
            "Largest bending stress and deflection of a rectangular flat plate under uniform pressure with "
            "all four edges simply supported (Navier series) or all four clamped (tabulated coefficients), "
            "by small-deflection plate theory."
        ),
        keywords=(
            "rectangular plate",
            "flat plate bending",
            "plate under uniform pressure",
            "clamped plate",
            "simply supported plate",
            "Roark plate",
            "rectangular cover",
            "矩形平板",
            "矩形板应力",
            "平板挠度",
            "四边简支",
            "四边固支",
            "矩形盖板",
        ),
        inputs=(
            Param(
                "edges",
                "simply_supported (all four edges free to rotate) or clamped (all four held against "
                "rotation). No default: the two differ by a factor of up to 3 in deflection.",
                kind="choice",
                choices=EDGES,
            ),
            _positive("long_side", "Longer side of the plate, between supports.", "mm", "a"),
            _positive("short_side", "Shorter side of the plate, between supports.", "mm", "b"),
            _positive("thickness", "Plate thickness (corroded).", "mm", "t"),
            Param("pressure", "Uniform pressure on the plate.", unit="kPa", symbol="q", hard_min=0.0),
            ELASTIC_MODULUS,
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                default=0.3,
                default_reason="steel; the clamped coefficients are tabulated for 0.3",
                hard_min=0.0,
                hard_max=0.49,
            ),
            _positive("allowable_stress", "Allowable bending stress (optional).", "MPa", "S", required=False),
        ),
        outputs=(
            Output("maximum_stress", "Largest bending stress in the plate.", "MPa", "σ_max"),
            Output("maximum_deflection", "Deflection at the centre.", "mm", "w_max"),
            Output("edge_stress", "Stress at the middle of the long edges (clamped).", "MPa", "σ_e"),
            Output("centre_stress_short_span", "Stress at the centre across the short span.", "MPa", "σ_b"),
            Output(
                "centre_stress_long_span", "Stress at the centre along the long span (simply supported).", "MPa", "σ_a"
            ),
            Output("utilisation", "Largest stress over allowable.", "", "σ_max/S"),
            Output("stress_coefficient", "β in σ_max = β·q·b²/t².", "", "β", intermediate=True),
            Output("deflection_coefficient", "α in w_max = α·q·b⁴/(E·t³).", "", "α", intermediate=True),
            Output("aspect_ratio", "a/b.", "", "a/b", intermediate=True),
        ),
        formulas=(
            "σ_max = β·q·b²/t²",
            "w_max = α·q·b⁴/(E·t³)",
            "simply supported: w = (16·q/(π⁶·D))·Σ sin(mπx/a)·sin(nπy/b)/(m·n·(m²/a² + n²/b²)²);  D = E·t³/(12·(1 − ν²))",
        ),
        assumptions=(
            "Thin flat plate of uniform thickness, elastic, with deflection small against the thickness.",
            "All four edges alike: either simply supported with the corners held down, or fully clamped.",
        ),
        limitations=(
            "Mixed edge conditions, free edges, concentrated or varying loads and stiffened plates are not covered.",
            "No code rule is applied: for non-circular flat covers of pressure vessels see ASME VIII-1 UG-34 "
            "(mechanical/V-2301) and its factor Z.",
            "The clamped coefficients are written from memory and verified numerically within 1 %.",
        ),
        sources=(NAVIER, CLAMPED),
        related=("mechanical/V-2311", "mechanical/V-2301", "mechanical/V-2302"),
        formula=_formula,
    )
)
