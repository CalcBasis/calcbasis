"""Strip footing beam below a row of columns, with a soil reaction that varies linearly along the beam."""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass

from calcbasis import CalcError, Param

from ._gb import positive

COLUMNS = Param(
    "columns",
    "Columns from left to right, with their design loads.",
    kind="table",
    fields=(
        Param(
            "position", "Distance of the column from the left end of the beam.", unit="m", symbol="x_i", hard_min=0.0
        ),
        Param("load", "Design load of the column.", unit="kN", symbol="N_i", hard_min=0.0, hard_min_exclusive=True),
        Param(
            "moment",
            "Design moment of the column. Positive when it presses the right end of the beam down.",
            unit="kN*m",
            symbol="M_i",
            default=0.0,
            default_reason="the column brings no moment",
        ),
    ),
    min_rows=2,
    max_rows=20,
)
BEAM_LENGTH = positive("beam_length", "Whole length of the beam with both overhangs.", "m", "L")
LINEAR = "The soil reaction runs in a straight line along the beam and balances the column loads."
AXIS = "Moments and shears are those at the axis of the columns. At the faces they are smaller."


@dataclass(frozen=True)
class Strip:
    """Lengths in m, loads in kN. A positive moment pulls at the bottom of the beam."""

    length: float
    places: tuple[float, ...]
    loads: tuple[float, ...]
    moments: tuple[float, ...]

    @property
    def mean(self) -> float:
        return sum(self.loads) / self.length

    @property
    def slope(self) -> float:
        half = self.length / 2.0
        centre = sum(n * (x - half) for n, x in zip(self.loads, self.places, strict=True)) + sum(self.moments)
        return 12.0 * centre / self.length**3

    def reaction(self, x: float) -> float:
        return self.mean + self.slope * (x - self.length / 2.0)

    def soil(self, a: float, b: float) -> tuple[float, float]:
        """Soil force between a and b, and its moment about b."""
        w, pa, pb = b - a, self.reaction(a), self.reaction(b)
        return (pa + pb) / 2.0 * w, w * w * (2.0 * pa + pb) / 6.0

    def low_point(self, a: float, b: float, moment: float, shear: float) -> tuple[float, float]:
        """Smallest moment between a and b and its place, from the moment and the shear just right of a."""
        pa, k = self.reaction(a), self.slope

        def value(u: float) -> float:
            return moment + shear * u + pa * u * u / 2.0 + k * u**3 / 6.0

        spots = [0.0, b - a]
        root = pa * pa - 2.0 * k * shear
        if root >= 0.0 and pa + math.sqrt(root) > 0.0:
            u = -2.0 * shear / (pa + math.sqrt(root))
            if 0.0 < u < b - a:
                spots.append(u)
        best = min(spots, key=value)
        return value(best), a + best


def read_strip(length: float, rows, calc_id: str) -> Strip:
    places = tuple(r["position"] for r in rows)
    if any(b <= a for a, b in itertools.pairwise(places)) or places[-1] > length:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the columns must stand from left to right, within the {length:g} m of the beam.",
            hint="position is the distance from the left end of the beam, not the spacing.",
        )
    strip = Strip(length, places, tuple(r["load"] for r in rows), tuple(r["moment"] for r in rows))
    if min(strip.reaction(0.0), strip.reaction(length)) < -1e-9 * strip.mean:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: one end of the beam lifts off, because the resultant is too far from the middle.",
            hint="Make the overhang longer on the side of the heavy columns.",
        )
    return strip


def static_forces(strip: Strip) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """(moment, shear) just left and just right of every column, from statics with the real column loads."""
    left, right = [], []
    moment = shear = at = 0.0
    for x, load, extra in zip(strip.places, strip.loads, strip.moments, strict=True):
        force, about = strip.soil(at, x)
        moment, shear = moment + shear * (x - at) + about, shear + force
        left.append((moment, shear))
        moment, shear = moment + extra, shear - load
        right.append((moment, shear))
        at = x
    return left, right


def continuous_forces(strip: Strip) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """The same for a continuous beam that is held at the columns and loaded by the soil."""
    xs, m = strip.places, strip.moments
    count = len(xs)
    left = [0.0] * count
    left[0] = strip.soil(0.0, xs[0])[1]
    end = strip.length - xs[-1]
    left[-1] = end * end * (strip.reaction(xs[-1]) + 2.0 * strip.reaction(strip.length)) / 6.0 - m[-1]
    # three-moment equation at every inner column, solved from the left
    rows = []
    for i in range(1, count - 1):
        a, b = xs[i] - xs[i - 1], xs[i + 1] - xs[i]
        pa, p, pb = (strip.reaction(x) for x in xs[i - 1 : i + 2])
        load = a**3 * (7.0 * pa + 8.0 * p) / 60.0 + b**3 * (8.0 * p + 7.0 * pb) / 60.0
        rows.append([a, 2.0 * (a + b), b, load - a * m[i - 1] - 2.0 * b * m[i]])
    if rows:
        rows[0][3] -= rows[0][0] * left[0]
        rows[-1][3] -= rows[-1][2] * left[-1]
        for before, row in itertools.pairwise(rows):
            share = row[0] / before[1]
            row[1] -= share * before[2]
            row[3] -= share * before[3]
        later = 0.0
        for i in range(len(rows), 0, -1):
            row = rows[i - 1]
            later = left[i] = (row[3] - (row[2] * later if i < len(rows) else 0.0)) / row[1]
    before, after = [(left[0], strip.soil(0.0, xs[0])[0])], []
    for i in range(count - 1):
        width = xs[i + 1] - xs[i]
        force, about = strip.soil(xs[i], xs[i + 1])
        start = left[i] + m[i]
        shear = (left[i + 1] - start - about) / width
        after.append((start, shear))
        before.append((left[i + 1], shear + force))
    after.append((left[-1] + m[-1], -strip.soil(xs[-1], strip.length)[0]))
    return before, after


def largest(strip: Strip, left, right, edge_factor: float = 1.0) -> dict[str, float]:
    """Largest moments and shear. The factor goes on the first inner column and on the end spans."""
    count = len(strip.places)
    inner = {1, count - 2} if count > 2 else set()
    column, place = max(
        ((max(left[i][0], right[i][0]) * (edge_factor if i in inner else 1.0), strip.places[i]) for i in range(count)),
        key=lambda item: round(item[0], 6),
    )
    span, middle = 0.0, None
    for i in range(count - 1):
        low, where = strip.low_point(strip.places[i], strip.places[i + 1], *right[i])
        low *= edge_factor if i in (0, count - 2) else 1.0
        if low < span - 1e-9:
            span, middle = low, where
    result = {
        "column_moment": column,
        "column_place": place,
        "span_moment": -span,
        "shear": max(abs(q) for _, q in (*left, *right)),
        "left_reaction": strip.reaction(0.0),
        "right_reaction": strip.reaction(strip.length),
    }
    if middle is not None:
        result["span_place"] = middle
    return result
