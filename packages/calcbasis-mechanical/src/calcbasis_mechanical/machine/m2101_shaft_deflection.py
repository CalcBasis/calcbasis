"""mechanical/M-2101 — deflection and slope of a stepped shaft on two bearings."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._vibration import ELASTIC_MODULUS

CALC_ID = "mechanical/M-2101"
STEPS = 40  # samples per piece in the search for the largest deflection

BEAM = Source(
    title="Bending of a stepped beam on two supports",
    license_status="own_derivation",
    note="Between steps, bearings and loads the moment is linear and E·I constant, so M/(E·I) is integrated twice in "
    "closed form, piece by piece. The straight line through both bearings is then taken off. Loads in two planes "
    "at right angles are treated separately and added as vectors.",
)


def _plane(span: tuple[float, float], loads: list[tuple[float, float]]) -> tuple[float, float]:
    """Reactions at bearings A and B in N for loads (position, force)."""
    a, b = span
    right = sum(force * (x - a) for x, force in loads) / (b - a)
    return sum(force for _, force in loads) - right, right


def _moment(x: float, span, reactions, loads) -> float:
    """Bending moment in N·mm at x."""
    total = sum(r * max(x - at, 0.0) for at, r in zip(span, reactions, strict=True))
    return total - sum(force * max(x - at, 0.0) for at, force in loads)


def _integrate(cuts, inertia, modulus, span, loads):
    """Pieces (x0, h, EI, M0, M1, slope0, deflection0) of one plane, with zero deflection at both bearings."""
    reactions = _plane(span, loads)
    moments = [_moment(x, span, reactions, loads) for x in cuts]
    slope = height = 0.0
    pieces = []
    for i, second in enumerate(inertia):
        h, stiff = cuts[i + 1] - cuts[i], modulus * second
        m0, m1 = moments[i], moments[i + 1]
        pieces.append([cuts[i], h, stiff, m0, m1, slope, height])
        height += slope * h + (m0 / 2.0 + (m1 - m0) / 6.0) * h * h / stiff
        slope += (m0 + m1) / 2.0 * h / stiff
    at_a, at_b = (_state(pieces, x)[1] for x in span)
    tilt = (at_b - at_a) / (span[1] - span[0])
    for piece in pieces:
        piece[6] -= at_a + tilt * (piece[0] - span[0])
        piece[5] -= tilt
    return reactions, moments, pieces


def _state(pieces, x: float) -> tuple[float, float]:
    """Slope in rad and deflection in mm at x."""
    piece = next((p for p in pieces if x <= p[0] + p[1]), pieces[-1])
    x0, h, stiff, m0, m1, slope, height = piece
    s = x - x0
    rise = (m1 - m0) / h
    return (
        slope + (m0 * s + rise * s * s / 2.0) / stiff,
        height + slope * s + (m0 * s * s / 2.0 + rise * s**3 / 6.0) / stiff,
    )


def _formula(v, ctx):
    ends = [0.0]
    for number, row in enumerate(v["sections"], 1):
        if row["inner_diameter"] >= row["outer_diameter"]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: in row {number} the bore is not smaller than the diameter.",
                hint="Give inner_diameter below outer_diameter, or leave it out for a solid step.",
            )
        ends.append(ends[-1] + row["length"])
    total = ends[-1]
    span = (v["bearing_a_position"], v["bearing_b_position"])
    if not span[0] < span[1] <= total * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bearings must lie on the shaft (0 to {total:g} mm), A to the left of B.",
            hint="Measure both positions from the left end of the shaft.",
        )
    places = [row["position"] for row in v["loads"]]
    check = v["check_position"]
    if max(places + ([check] if check is not None else [])) > total * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a load or the check position lies beyond the end of the shaft ({total:g} mm).",
            hint="Measure positions from the left end, and list every step of the shaft up to its right end.",
        )
    cuts = sorted({*ends, *(min(x, total) for x in (*span, *places))})
    inertia, radius = [], []
    for left in cuts[:-1]:
        row = v["sections"][max(i for i, x in enumerate(ends[:-1]) if x <= left)]
        inertia.append(math.pi * (row["outer_diameter"] ** 4 - row["inner_diameter"] ** 4) / 64.0)
        radius.append(row["outer_diameter"] / 2.0)
    planes = [
        _integrate(cuts, inertia, v["elastic_modulus"], span, [(r["position"], r[name] * 1e3) for r in v["loads"]])
        for name in ("force", "force_second_plane")
    ]

    def at(x: float, which: int) -> float:
        return math.hypot(*(_state(pieces, x)[which] for _, _, pieces in planes))

    best = 0.0
    for left, right in zip(cuts, cuts[1:], strict=False):
        best = max((best, *(left + (right - left) * i / STEPS for i in range(STEPS + 1))), key=lambda x: at(x, 1))
    # golden section around the best sample
    width = max(b - a for a, b in zip(cuts, cuts[1:], strict=False)) / STEPS
    low, high = max(best - width, 0.0), min(best + width, total)
    ratio = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(60):
        one, two = high - ratio * (high - low), low + ratio * (high - low)
        low, high = (low, two) if at(one, 1) >= at(two, 1) else (one, high)
    best = max((best, (low + high) / 2.0), key=lambda x: at(x, 1))

    stress = 0.0
    for i, second in enumerate(inertia):
        for j in (i, i + 1):
            stress = max(stress, math.hypot(*(moments[j] for _, moments, _ in planes)) * radius[i] / second)
    slopes = [at(x, 0) * 1e3 for x in span]
    out = {
        "max_deflection": at(best, 1),
        "max_deflection_position": best,
        "slope_a": slopes[0],
        "slope_b": slopes[1],
        "reaction_a": math.hypot(*(reactions[0] for reactions, _, _ in planes)) / 1e3,
        "reaction_b": math.hypot(*(reactions[1] for reactions, _, _ in planes)) / 1e3,
        "max_bending_stress": stress,
    }
    if check is not None:
        out["deflection_at_check"], out["slope_at_check"] = at(check, 1), at(check, 0) * 1e3
    if v["allowable_deflection"] is not None and out["max_deflection"] > v["allowable_deflection"]:
        ctx.warn(
            "deflection_too_large",
            f"The shaft bends by {out['max_deflection']:.3g} mm at {best:.4g} mm, more than the allowable "
            f"{v['allowable_deflection']:g} mm.",
        )
    if v["allowable_slope"] is not None and max(slopes) > v["allowable_slope"]:
        ctx.warn(
            "slope_too_large",
            f"The slope at bearing {'A' if slopes[0] >= slopes[1] else 'B'} is {max(slopes):.3g} mrad, more than the "
            f"allowable {v['allowable_slope']:g} mrad.",
        )
    return out


def _place(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0)


def _limit(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(
        name, text, unit=unit, symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True
    )  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Stepped shaft on two bearings: deflection and slope",
        version="1.0.0",
        summary=(
            "Deflection of a stepped shaft on two bearings under any number of transverse loads in one or two "
            "planes, between the bearings or overhung, with the slope in the bearings and at a gear, the bearing "
            "reactions and the largest nominal bending stress."
        ),
        keywords=(
            "shaft deflection",
            "stepped shaft",
            "slope at bearing",
            "shaft stiffness",
            "bearing misalignment",
            "gear misalignment",
            "bearing reactions",
            "overhung load",
            "轴的挠度",
            "阶梯轴",
            "轴的转角",
            "轴的刚度",
            "支座反力",
            "轴承倾斜",
        ),
        inputs=(
            Param(
                "sections",
                "Steps of the shaft from the left end to the right end, one row each.",
                kind="table",
                fields=(
                    Param(
                        "length",
                        "Length of the step.",
                        unit="mm",
                        symbol="L_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "outer_diameter",
                        "Outside diameter of the step.",
                        unit="mm",
                        symbol="D_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "inner_diameter",
                        "Bore of the step.",
                        unit="mm",
                        symbol="b_i",
                        default=0.0,
                        default_reason="solid step",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
            ),
            _place("bearing_a_position", "Middle of the left bearing, from the left end.", "x_A"),
            _place("bearing_b_position", "Middle of the right bearing, from the left end.", "x_B"),
            Param(
                "loads",
                "Transverse forces on the shaft, one row each. Loads in the same direction have the same sign.",
                kind="table",
                fields=(
                    _place("position", "Position of the force, from the left end.", "x_i"),
                    Param("force", "Force in the first plane, for example vertical.", unit="kN", symbol="F_i"),
                    Param(
                        "force_second_plane",
                        "Force in the plane at right angles, for example horizontal.",
                        unit="kN",
                        symbol="H_i",
                        default=0.0,
                        default_reason="loads in one plane",
                    ),
                ),
                min_rows=1,
            ),
            ELASTIC_MODULUS,
            _place("check_position", "Position for deflection and slope, for example a gear (optional).", "x_c", False),
            _limit("allowable_deflection", "Allowable deflection (optional).", "mm", "y_lim"),
            _limit("allowable_slope", "Allowable slope in the bearings (optional).", "mrad", "θ_lim"),
        ),
        outputs=(
            Output("max_deflection", "Largest deflection of the shaft.", "mm", "y_max"),
            Output("max_deflection_position", "Where it is, from the left end.", "mm", "x_m"),
            Output("slope_a", "Slope of the shaft in bearing A.", "mrad", "θ_A"),
            Output("slope_b", "Slope of the shaft in bearing B.", "mrad", "θ_B"),
            Output("deflection_at_check", "Deflection at the check position.", "mm", "y_c"),
            Output("slope_at_check", "Slope at the check position.", "mrad", "θ_c"),
            Output("reaction_a", "Load on bearing A.", "kN", "R_A"),
            Output("reaction_b", "Load on bearing B.", "kN", "R_B"),
            Output("max_bending_stress", "Largest nominal bending stress.", "MPa", "σ_max"),
        ),
        formulas=(
            "R_B = Σ F_i·(x_i − x_A)/(x_B − x_A), R_A = Σ F_i − R_B",
            "I_i = π·(D_i⁴ − b_i⁴)/64",
            "θ(x) = ∫ M/(E·I) dx + c_1",
            "y(x) = ∫ θ dx + c_2, y(x_A) = y(x_B) = 0",
            "y = √(y_1² + y_2²) (two planes)",
            "σ_max = max[M·D_i/(2·I_i)]",
        ),
        assumptions=(
            "Linear elastic shaft, small deflections; the bearings do not give way and do not resist tilting.",
            "Each step is fully effective over its whole length.",
        ),
        limitations=(
            "Shear deflection is not included; it matters for shafts shorter than about five diameters.",
            "Bearing and housing deflection come on top.",
            "The weight of the shaft counts only if it is entered as loads. Moments, such as from the axial force of "
            "a helical gear, can be entered as a pair of opposite forces.",
            "More than two bearings and stress concentration are not covered.",
        ),
        sources=(BEAM,),
        related=("mechanical/M-2006", "mechanical/M-2007", "mechanical/M-2103", "mechanical/M-2105"),
        formula=_formula,
    )
)
