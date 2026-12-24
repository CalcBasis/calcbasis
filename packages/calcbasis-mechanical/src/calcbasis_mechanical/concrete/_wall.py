"""Rules of JGJ 3 that the calculations of concrete walls and coupling beams share (chapter 7.2)."""

from __future__ import annotations

from dataclasses import dataclass

from calcbasis import CalcError, Param

from ..foundations._concrete import CONCRETE, STEEL, limit_depth, stress_block
from ..foundations._gb import positive
from ._column import solve

GAMMA = 0.85
SCOPE_WALL = "Follows JGJ 3-2010 for tall buildings. No newer edition was found in December 2026; check before use."
GEOMETRY = (
    positive("length", "Length of the wall section in the plane of the wall.", "mm", "h_w"),
    positive("thickness", "Thickness of the wall.", "mm", "b_w"),
)
EDGE_COVER = positive(
    "end_cover", "Distance from the end of the wall to the centre of the bars at that end.", "mm", "a'_s"
)
EDGE_BARS = Param(
    "steel",
    "Grade of the bars at the ends of the wall. HRB400 also stands for HRBF400 and RRB400, HRB500 for HRBF500.",
    kind="choice",
    choices=tuple(STEEL),
)
WEB_STEEL = Param(
    "web_steel",
    "Grade of the bars spread over the wall.",
    kind="choice",
    choices=tuple(STEEL),
    default="HRB400",
    default_reason="the usual grade",
)
FLANGE = (
    positive(
        "flange_width", "Width of the flange at the compressed end. Leave out for a straight wall.", "mm", "b'_f", False
    ),
    positive("flange_height", "Thickness of the flange at the compressed end.", "mm", "h'_f", False),
)
QUAKE = Param(
    "earthquake",
    "yes: a load combination with an earthquake, γ_RE = 0.85 counts. no: any other combination.",
    kind="choice",
    choices=("yes", "no"),
)
WALL_GRADE = Param(
    "seismic_grade",
    "Seismic grade of the wall, one is the strictest (mechanical/L-8116). none: no design for earthquakes.",
    kind="choice",
    choices=("one", "two", "three", "four", "none"),
)
ZONE = Param(
    "zone",
    "bottom: the strengthened zone at the foot of the wall (mechanical/R-5101). upper: above it.",
    kind="choice",
    choices=("bottom", "upper"),
)
SHORT = Param(
    "short_wall",
    "yes: a short wall, not above 300 mm thick and 4 to 8 times as long as thick.",
    kind="choice",
    choices=("no", "yes"),
    default="no",
    default_reason="an ordinary wall",
)
SLOPE = positive(
    "shear_span_ratio",
    "Shear span ratio M/(V·h_w0) with the moment and shear force before any seismic factor. Take the larger one of the two ends of the wall.",
    "1",
    "λ",
)


def effective_length(v: dict, calc_id: str) -> float:
    """h_w0 of 7.2.8."""
    if v["end_cover"] >= v["length"] / 4.0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: end_cover is too large for this wall.",
            hint="It is the distance from the end of the wall to the middle of the bars at that end.",
        )
    return v["length"] - v["end_cover"]


def shear_limit(slope: float, quake: bool) -> float:
    """Factor of 7.2.7, γ_RE not included."""
    if not quake:
        return 0.25
    return 0.20 if slope > 2.5 else 0.15


# the coupling beams of 7.2.22 use the same factors with the span over the height
coupling_limit = shear_limit


@dataclass(frozen=True)
class Wall:
    """Wall section with the same bars at both ends (7.2.8). Forces in N, lengths in mm."""

    b: float
    h: float
    cover: float
    wide: float
    thick: float
    stress: float
    beta: float
    fy: float
    limit: float
    web: float

    @property
    def h0(self) -> float:
        return self.h - self.cover

    @property
    def last(self) -> float:
        return max(self.h, (2.0 * self.beta - self.limit / self.h0) * self.h0)

    def block(self, x: float) -> tuple[float, float]:
        """N_c and M_c about the bars at the far end."""
        x = min(x, self.h)
        top = min(x, self.thick)
        web, flange = self.stress * self.b * x, self.stress * (self.wide - self.b) * top
        return web + flange, web * (self.h0 - x / 2.0) + flange * (self.h0 - top / 2.0)

    def spread(self, x: float) -> tuple[float, float]:
        """N_sw and the lever arm of these bars about the far end."""
        free = max(self.h0 - 1.5 * x, 0.0)
        return free * self.web, free / 2.0

    def far_stress(self, x: float) -> float:
        """σ_s of 7.2.8-7 and 7.2.8-10, tension positive."""
        if x <= self.limit:
            return self.fy
        return max(self.fy * (x / self.h0 - self.beta) / (self.limit / self.h0 - self.beta), -self.fy)

    def small(self, x: float, area: float) -> float:
        return self.block(x)[0] + (self.fy - self.far_stress(x)) * area

    def shallowest(self) -> float:
        """Depth at which the compressed concrete is centred on the bars near the force."""

        def centre(x: float) -> float:
            force, moment = self.block(x)
            return self.h0 - moment / force - self.cover

        return solve(centre, self.cover, self.h)

    def strength(self, force: float, area: float) -> dict[str, float | None] | None:
        """Largest moment about the middle together with a force. None if the force alone is too large."""
        low = self.shallowest()
        if low >= self.limit:
            return None
        arm = self.h0 - self.cover
        couple = self.fy * area * arm

        def large(x: float) -> float:
            return self.block(x)[0] - self.spread(x)[0]

        if force <= large(low):
            pull, lever = self.spread(low)
            moment = couple + force * (self.h / 2.0 - self.cover) + pull * (arm - lever)
            return {"moment": moment, "depth": None, "far": self.fy, "pull": pull}
        if force <= large(self.limit):
            x = solve(lambda depth: large(depth) - force, low, self.limit)
            pull, lever = self.spread(x)
        elif force <= self.block(self.limit)[0]:
            # the code drops the spread bars at once at this depth; between the two forces they count in part
            x = self.limit
            pull, lever = self.block(x)[0] - force, self.spread(x)[1]
        elif force <= self.small(self.last, area):
            x = solve(lambda depth: self.small(depth, area) - force, self.limit, self.last)
            pull = lever = 0.0
        else:
            return None
        moment = couple - pull * lever + self.block(x)[1] - force * (self.h0 - self.h / 2.0)
        return {"moment": moment, "depth": x, "far": self.far_stress(x), "pull": pull}


def wall_of(v: dict, calc_id: str) -> Wall:
    h0 = effective_length(v, calc_id)
    grade = v["concrete"]
    alpha, beta = stress_block(grade)
    wide, thick = v["flange_width"], v["flange_height"]
    if (wide is None) != (thick is None):
        raise CalcError(
            "missing_input",
            f"{calc_id}: flange_width and flange_height belong together.",
            hint="Give both sizes of the flange or none.",
        )
    if wide is None:
        wide, thick = v["thickness"], 0.0
    if wide < v["thickness"] or thick >= v["length"] / 2.0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the flange must be wider than the wall is thick, and thinner than half its length.",
            hint="Enter the whole width of the flange with the wall in it.",
        )
    return Wall(
        v["thickness"],
        v["length"],
        v["end_cover"],
        wide,
        thick,
        alpha * CONCRETE[grade][0],
        beta,
        STEEL[v["steel"]][1],
        limit_depth(grade, v["steel"]) * h0,
        v["thickness"] * STEEL[v["web_steel"]][1] * v["web_ratio"] / 100.0,
    )


EDGE_FORM = Param(
    "end_form",
    "straight: the wall just ends. flange: another wall crosses the end on both sides. corner: another wall goes off to one side. column: a thicker column stands at the end.",
    kind="choice",
    choices=("straight", "flange", "corner", "column"),
)


def edge_form(v: dict, calc_id: str) -> tuple[str, float, float]:
    """Shape of the end of a wall with the size along the wall and the size across it (Figures 7.2.15 and 7.2.16)."""
    form, size, wide = v["end_form"], v["end_size"], v["end_width"]
    if form == "straight":
        return form, 0.0, 0.0
    if size is None or wide is None:
        raise CalcError(
            "missing_input",
            f"{calc_id}: end_form {form} needs end_size and end_width.",
            hint="Thickness and length of the flange, or both sides of the end column.",
        )
    if wide < v["thickness"]:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: end_width must not be below the thickness of the wall.",
            hint="It is the whole length of the flange or the width of the column across the wall.",
        )
    return form, size, wide
