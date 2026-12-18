"""mechanical/G-3605 — influence lines of simply supported and continuous beams."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3605"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
STEPS = 1000

THEORY = Source(
    title="Influence lines of statically determinate and continuous beams, by the three-moment equation "
    "(Clapeyron) for a unit point load (Timoshenko & Young, Theory of Structures; Ghali & Neville, Structural "
    "Analysis)",
    license_status="public_domain",
    note="For a unit load at a from the left end of a span L (b = L − a), the load terms of the three-moment "
    "equation are a·(L² − a²)/L at the support on the right of the span and b·(L² − b²)/L at the support on its "
    "left. Constant E·I over all spans.",
)


def unit_load_response(lengths: list[float], span: int, a: float) -> tuple[list[float], list[float]]:
    """Support moments (sagging positive) and left-end shear of every span for a unit load at a in the given span."""
    n = len(lengths)
    moments = [0.0] * (n + 1)
    if n > 1:
        size = n - 1
        lower, diag, upper, rhs = [0.0] * size, [0.0] * size, [0.0] * size, [0.0] * size
        for k in range(size):
            left, right = lengths[k], lengths[k + 1]
            lower[k], diag[k], upper[k] = left, 2.0 * (left + right), right
            if span == k:
                rhs[k] -= a * (left**2 - a**2) / left
            if span == k + 1:
                b = right - a
                rhs[k] -= b * (right**2 - b**2) / right
        for k in range(1, size):
            factor = lower[k] / diag[k - 1]
            diag[k] -= factor * upper[k - 1]
            rhs[k] -= factor * rhs[k - 1]
        inner = [0.0] * size
        inner[-1] = rhs[-1] / diag[-1]
        for k in range(size - 2, -1, -1):
            inner[k] = (rhs[k] - upper[k] * inner[k + 1]) / diag[k]
        moments = [0.0, *inner, 0.0]
    shears = []
    for k, length in enumerate(lengths):
        simple = (length - a) / length if k == span else 0.0
        shears.append(simple + (moments[k + 1] - moments[k]) / length)
    return moments, shears


def ordinate(lengths: list[float], quantity: str, where, span: int, a: float) -> float:
    """Influence ordinate for a unit load at a in the given span.

    where is (span index, local position) for moment and shear, or the support index for a reaction.
    A load exactly at the section counts as just to its right for the shear.
    """
    moments, shears = unit_load_response(lengths, span, a)
    if quantity == "reaction":
        value = shears[where] if where < len(lengths) else 0.0
        if where > 0:
            value += (1.0 if span == where - 1 else 0.0) - shears[where - 1]
        return value
    k, xi = where
    left_of_section = span == k and a < xi
    if quantity == "shear":
        return shears[k] - (1.0 if left_of_section else 0.0)
    return moments[k] + shears[k] * xi - ((xi - a) if left_of_section else 0.0)


def locate(lengths: list[float], position: float) -> tuple[int, float]:
    """Span index and local position of a point given from the left end of the beam."""
    start = 0.0
    for k, length in enumerate(lengths):
        if position <= start + length + 1e-12 * max(1.0, start + length):
            return k, min(max(position - start, 0.0), length)
        start += length
    raise CalcError(
        "out_of_scope",
        f"{CALC_ID} does not apply to these inputs: the position ({position:g} m) is beyond the end of the beam "
        f"({start:g} m). No result is returned.",
        hint="Give positions from the left end of the beam, within its total length.",
    )


def scan(lengths: list[float], quantity: str, where) -> dict[str, float]:
    """Largest and smallest ordinates, where they occur, and the positive and negative areas."""
    best = {"max": 0.0, "max_at": 0.0, "min": 0.0, "min_at": 0.0, "positive": 0.0, "negative": 0.0}
    start = 0.0
    for k, length in enumerate(lengths):
        breaks = [0.0, length]
        if quantity != "reaction" and where[0] == k and 0.0 < where[1] < length:
            breaks = [0.0, where[1], length]
        for lo, hi in zip(breaks[:-1], breaks[1:], strict=True):
            step = (hi - lo) / STEPS
            previous = None
            for i in range(STEPS + 1):
                a = lo + step * i
                # at the right end of the piece left of a shear section, stay just left of the jump
                probe = a
                if quantity == "shear" and where[0] == k and i == STEPS and abs(hi - where[1]) < 1e-12:
                    probe = a - 1e-9 * length
                y = ordinate(lengths, quantity, where, k, probe)
                if y > best["max"] + 1e-12:
                    best["max"], best["max_at"] = y, start + a
                if y < best["min"] - 1e-12:
                    best["min"], best["min_at"] = y, start + a
                if previous is not None:
                    if previous >= 0.0 and y >= 0.0:
                        best["positive"] += (previous + y) / 2.0 * step
                    elif previous <= 0.0 and y <= 0.0:
                        best["negative"] += (previous + y) / 2.0 * step
                    else:
                        zero = step * previous / (previous - y)
                        first, second = previous * zero / 2.0, y * (step - zero) / 2.0
                        best["positive"] += max(first, 0.0) + max(second, 0.0)
                        best["negative"] += min(first, 0.0) + min(second, 0.0)
                previous = y
        start += length
    return best


def _formula(v, ctx):
    rows = v["spans"]
    if not 1 <= len(rows) <= 10:
        raise CalcError(
            "out_of_scope",
            f"{len(rows)} span(s) given; this calculation takes 1 to 10 spans.",
            hint="Give between one and ten spans.",
        )
    lengths = [row["length"] for row in rows]
    quantity = v["quantity"]
    if quantity == "reaction":
        support = v["support"]
        if support is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs support for the influence line of a reaction. No result is returned.",
                hint="Give the support number, counting from 1 at the left end.",
            )
        if abs(support - round(support)) > 1e-9 or not 1 <= round(support) <= len(lengths) + 1:
            raise CalcError(
                "invalid_value",
                f"support must be a whole number from 1 to {len(lengths) + 1}; got {support:g}.",
                hint="Count the supports from 1 at the left end.",
            )
        where = int(round(support)) - 1
    else:
        if v["position"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs position for the influence line of a {quantity}. No result is returned.",
                hint="Give the position of the section from the left end of the beam.",
            )
        where = locate(lengths, v["position"])
    found = scan(lengths, quantity, where)
    out = {"max_position": found["max_at"], "min_position": found["min_at"]}
    point = None
    if v["load_position"] is not None:
        span, a = locate(lengths, v["load_position"])
        point = ordinate(lengths, quantity, where, span, a)
    if quantity == "moment":
        out.update(
            {
                "max_moment_ordinate": found["max"],
                "min_moment_ordinate": found["min"],
                "positive_moment_area": found["positive"],
                "negative_moment_area": found["negative"],
            }
        )
        if point is not None:
            out["moment_ordinate"] = point
    else:
        out.update(
            {
                "max_ordinate": found["max"],
                "min_ordinate": found["min"],
                "positive_area": found["positive"],
                "negative_area": found["negative"],
            }
        )
        if point is not None:
            out["ordinate"] = point
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Influence lines of simply supported and continuous beams",
        version="1.0.0",
        summary=(
            "Influence line of the bending moment or shear at a section, or of a support reaction, for a simply "
            "supported beam or a continuous beam of up to ten spans with constant stiffness. It reports the "
            "largest positive and negative ordinates and where the unit load stands for them, the positive and "
            "negative areas (which multiply a uniform load placed on the adverse lengths), and the ordinate "
            "for one given load position."
        ),
        keywords=(
            "influence line",
            "continuous beam influence line",
            "moving load",
            "pattern loading",
            "influence ordinate",
            "influence area",
            "three-moment equation",
            "影响线",
            "连续梁影响线",
            "简支梁影响线",
            "最不利荷载布置",
            "移动荷载",
        ),
        inputs=(
            Param(
                "spans",
                "Spans from left to right. One row is a simply supported beam.",
                kind="table",
                fields=(Param("length", "Span length.", unit="m", **_POS),),
            ),
            Param(
                "quantity",
                "moment: bending moment at the section (sagging positive). shear: shear force at the section "
                "(positive when the left part pushes up). reaction: reaction at a support (upward positive).",
                kind="choice",
                choices=("moment", "shear", "reaction"),
            ),
            Param(
                "position",
                "Position of the section, from the left end of the beam. Needed for moment and shear.",
                unit="m",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "support",
                "Support number, counting from 1 at the left end. Needed for a reaction.",
                required=False,
                hard_min=1.0,
            ),
            Param(
                "load_position",
                "Position of a unit load, from the left end of the beam, to get the ordinate there. Optional.",
                unit="m",
                symbol="a",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("max_moment_ordinate", "Largest positive ordinate of the moment influence line.", "m"),
            Output("min_moment_ordinate", "Largest negative ordinate of the moment influence line.", "m"),
            Output("positive_moment_area", "Area of the positive parts of the moment influence line.", "m**2"),
            Output("negative_moment_area", "Area of the negative parts of the moment influence line.", "m**2"),
            Output("moment_ordinate", "Moment ordinate for the given load position.", "m"),
            Output("max_ordinate", "Largest positive ordinate of the shear or reaction influence line.", "1"),
            Output("min_ordinate", "Largest negative ordinate of the shear or reaction influence line.", "1"),
            Output("positive_area", "Area of the positive parts of the shear or reaction influence line.", "m"),
            Output("negative_area", "Area of the negative parts of the shear or reaction influence line.", "m"),
            Output("ordinate", "Shear or reaction ordinate for the given load position.", "1"),
            Output("max_position", "Load position for the largest positive ordinate, from the left end.", "m"),
            Output("min_position", "Load position for the largest negative ordinate, from the left end.", "m"),
        ),
        formulas=(
            "simple span, moment at x, load at a ≤ x: ordinate = a·(L − x)/L",
            "simple span, moment at x, load at a > x: ordinate = x·(L − a)/L",
            "simple span, shear at x: ordinate = −a/L for a < x;  (L − a)/L for a > x",
            "continuous: M_(i−1)·L_i + 2·M_i·(L_i + L_(i+1)) + M_(i+1)·L_(i+1) = −a·(L² − a²)/L (left span) − b·(L² − b²)/L (right span)",
            "effect of a uniform load w on the adverse lengths = w × (positive or negative area)",
        ),
        assumptions=(
            "Elastic beam of constant E·I on unyielding simple supports; the ends are simply supported.",
            "The unit load is vertical and travels along the whole beam.",
        ),
        limitations=(
            "No cantilever overhangs, fixed ends or varying stiffness.",
            "Positions are searched in steps of one thousandth of a span piece; the reported positions are that accurate.",
            "At a shear section the ordinate jumps by 1; a load exactly on the section counts as just to its right.",
        ),
        sources=(THEORY,),
        related=("mechanical/G-3603", "mechanical/G-3604", "mechanical/G-3602"),
        formula=_formula,
    )
)
