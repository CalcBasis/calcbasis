"""Pile caps on any pattern of piles, to the codes of Hong Kong and India (IDs C-7103, C-7104)."""

from __future__ import annotations

from dataclasses import dataclass

from calcbasis import CalcError, Param

from ._gb import positive

CAP_INPUTS = (
    Param(
        "piles",
        "Centres and loads of all piles.",
        kind="table",
        min_rows=2,
        max_rows=200,
        fields=(
            Param("x", "Place of the pile along x, from the centre of the column.", unit="m", symbol="x_i"),
            Param("y", "Place of the pile along y, from the centre of the column.", unit="m", symbol="y_i"),
            Param(
                "force",
                "Design load of the pile, without the weight of the cap and of the soil on it.",
                unit="kN",
                symbol="R_i",
                hard_min=0.0,
            ),
        ),
    ),
    positive("pile_diameter", "Diameter of the piles.", "m", "d_p"),
    positive("column_x", "Side of the column along x.", "m", "c_1"),
    positive("column_y", "Side of the column along y. Leave out for a square column.", "m", "c_2", False),
    positive("cap_x", "Length of the cap along x. The column stands in the middle.", "m", "L"),
    positive("cap_y", "Length of the cap along y.", "m", "B"),
    positive("height", "Height of the cap.", "mm", "h"),
    positive("effective_depth", "Mean effective depth of the bars in both directions.", "mm", "d"),
)


@dataclass(frozen=True)
class Cap:
    """Lengths in mm, forces in N. Index 0 is x, 1 is y."""

    piles: list[tuple[tuple[float, float], float]]
    column: tuple[float, float]
    sides: tuple[float, float]
    diameter: float
    d: float
    h: float

    @property
    def load(self) -> float:
        return sum(force for _, force in self.piles)

    def moment(self, k: int, from_middle: float) -> float:
        """Moment of the piles beyond a section at a distance from the middle, the larger of both sides."""
        return max(sum(r * max(s * p[k] - from_middle, 0.0) for p, r in self.piles) for s in (1.0, -1.0))

    def spacing(self) -> float:
        """Smallest distance between two piles."""
        places = [p for p, _ in self.piles]
        return min(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 for i, a in enumerate(places) for b in places[:i])


def read_cap(v: dict, calc_id: str) -> Cap:
    d, h, size = v["effective_depth"], v["height"], v["pile_diameter"] * 1000.0
    if d >= h:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: effective_depth must be below height.",
            hint="effective_depth is measured from the top to the centre of the bars.",
        )
    column = v["column_x"] * 1000.0, (v["column_x"] if v["column_y"] is None else v["column_y"]) * 1000.0
    cap = Cap(
        [((r["x"] * 1000.0, r["y"] * 1000.0), r["force"] * 1000.0) for r in v["piles"]],
        column,
        (v["cap_x"] * 1000.0, v["cap_y"] * 1000.0),
        size,
        d,
        h,
    )
    if any(abs(p[k]) + size / 2.0 > cap.sides[k] / 2.0 * (1.0 + 1e-9) for p, _ in cap.piles for k in (0, 1)):
        raise CalcError(
            "invalid_value",
            f"{calc_id}: a pile reaches past the edge of the cap.",
            hint="x and y start at the centre of the column, which stands in the middle of the cap.",
        )
    if cap.spacing() < size * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value", f"{calc_id}: two piles overlap.", hint="Check the places of the piles and their diameter."
        )
    if cap.load <= 0.0:
        raise CalcError("invalid_value", f"{calc_id}: the piles carry no load.", hint="Give the pile loads in kN.")
    return cap
