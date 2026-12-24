"""Rules of GB/T 50010 that the calculations of concrete columns share (6.2.15 to 6.2.17, 6.3.12, 11.4)."""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass

from calcbasis import CalcError, Param

from ..foundations._concrete import CONCRETE, STEEL, cube, limit_depth, stability, stress_block  # noqa: F401
from ..foundations._gb import positive
from ._beam import stirrup_strength

AXIAL = positive("force", "Design axial compression.", "kN", "N")
BAR_GRADE = Param(
    "steel",
    "Grade of the bars along the column. HRB400 also stands for HRBF400 and RRB400, HRB500 for HRBF500.",
    kind="choice",
    choices=tuple(STEEL),
)
SECTION = (
    positive("width", "Side of the section at right angles to the plane of bending.", "mm", "b"),
    positive("height", "Side of the section in the plane of bending.", "mm", "h"),
)
COVERS = (
    positive("tension_cover", "Distance from the edge to the centre of the bars far from the force.", "mm", "a_s"),
    positive(
        "compression_cover",
        "Distance from the edge to the centre of the bars near the force. Left out: the same as tension_cover.",
        "mm",
        "a'_s",
        False,
    ),
)
DEPTH_0 = positive("effective_depth", "Distance from the compressed edge to the centre of the far bars.", "mm", "h_0")
SEISMIC = Param(
    "seismic_factor",
    "Factor on the load for a combination with an earthquake: 0.80 for a column, 0.75 below an axial force ratio of 0.15, 0.85 in tension (Table 11.1.6). 1.0 without an earthquake.",
    symbol="γ_RE",
    default=1.0,
    default_reason="no earthquake in the combination",
    hard_min=0.75,
    hard_max=1.0,
)
SYSTEM = Param(
    "system",
    "frame: a structure of frames alone. other: frames together with walls or a tube.",
    kind="choice",
    choices=("frame", "other"),
)
INTENSITY = Param(
    "intensity_9",
    "yes: the site has intensity 9.",
    kind="choice",
    choices=("no", "yes"),
    default="no",
    default_reason="most places have less",
)
CORNER = Param(
    "corner",
    "yes: a corner column of the frame.",
    kind="choice",
    choices=("no", "yes"),
    default="no",
    default_reason="an inner or edge column",
)
TIES = (
    positive("tie_diameter", "Diameter of the ties.", "mm", "d_v"),
    Param(
        "legs",
        "Number of tie legs along the shear force.",
        symbol="n",
        default=2.0,
        default_reason="one closed tie",
        hard_min=1.0,
        hard_max=16.0,
    ),
    positive("spacing", "Spacing of the ties, if it is known.", "mm", "s", False),
)
REAL = "The real bars and the characteristic strengths count here, with the factor of the earthquake."
# slenderness l0/d of Table 6.2.15 for round columns, with the factors of the same table
ROUND = (7.0, 8.5, 10.5, 12.0, 14.0, 15.5, 17.0, 19.0, 21.0, 22.5, 24.0)
ROUND += (26.0, 28.0, 29.5, 31.0, 33.0, 34.5, 36.5, 38.0, 40.0, 41.5, 43.0)
FACTORS = (1.0, 0.98, 0.95, 0.92, 0.87, 0.81, 0.75, 0.70, 0.65, 0.60, 0.56)
FACTORS += (0.52, 0.48, 0.44, 0.40, 0.36, 0.32, 0.29, 0.26, 0.23, 0.21, 0.19)
# largest axial force ratio of Table 11.4.16 for grades one to four
RATIOS = {
    "frame": {"one": 0.65, "two": 0.75, "three": 0.85, "four": 0.90},
    "wall": {"one": 0.75, "two": 0.85, "three": 0.90, "four": 0.95},
    "transfer": {"one": 0.60, "two": 0.70},
}


def round_stability(slenderness: float) -> float | None:
    """φ of Table 6.2.15 for l0/d of a round column. None above 43."""
    if slenderness <= ROUND[0]:
        return 1.0
    for (x0, y0), (x1, y1) in itertools.pairwise(zip(ROUND, FACTORS, strict=True)):
        if slenderness <= x1:
            return y0 + (y1 - y0) * (slenderness - x0) / (x1 - x0)
    return None


def least_total(grade: str, steel: str) -> float:
    """Smallest ratio of all bars of a column (Table 8.5.1)."""
    return {"HPB300": 0.0060, "HRB400": 0.0055, "HRB500": 0.0050}[steel] + (0.0010 if cube(grade) > 60.0 else 0.0)


def extra_eccentricity(h: float) -> float:
    """e_a of 6.2.5."""
    return max(20.0, h / 30.0)


def strict_frame(v: dict) -> bool:
    """Grade one in a frame structure or at intensity 9: the real bars count (11.4.1, 11.4.3)."""
    return v["seismic_grade"] == "one" and (v["system"] == "frame" or v["intensity_9"] == "yes")


def axial_limit(system: str, seismic: str, grade: str, slope: float | None, ties: bool, core: bool) -> float | None:
    """Largest axial force ratio with the notes of Table 11.4.16. None if the table has no value."""
    base = RATIOS[system].get(seismic)
    if base is None:
        return None
    size = cube(grade)
    base -= 0.10 if size >= 75.0 else 0.05 if size >= 65.0 else 0.0
    base -= 0.05 if slope is not None and slope <= 2.0 else 0.0
    base += 0.10 if ties else 0.0
    base += 0.05 if core else 0.0
    return min(base, 1.05)


@dataclass(frozen=True)
class Section:
    """Rectangle with bars at two faces. Forces in N, lengths in mm."""

    b: float
    h: float
    far: float
    near: float
    stress: float
    beta: float
    crush: float
    fc: float
    fy: float
    modulus: float
    limit: float

    @property
    def h0(self) -> float:
        return self.h - self.far

    @property
    def arm(self) -> float:
        return self.h0 - self.near

    @property
    def last(self) -> float:
        """Depth of the stress block at which the far bars yield in compression and the whole section is compressed."""
        pull = self.modulus * self.crush
        return max(self.beta * self.h0 * pull / (pull - self.fy), self.h)

    def far_stress(self, x: float) -> float:
        """σ_s of 6.2.17 and equation 6.2.8-1, tension positive."""
        if x <= self.limit:
            return self.fy
        return max(self.modulus * self.crush * (self.beta * self.h0 / x - 1.0), -self.fy)

    def force(self, x: float, far: float, near: float) -> float:
        return self.stress * self.b * min(x, self.h) + self.fy * near - self.far_stress(x) * far

    def moment(self, x: float, far: float, near: float) -> float:
        """Moment about the middle of the section."""
        block = min(x, self.h)
        return (
            self.stress * self.b * block * (self.h - block) / 2.0
            + self.fy * near * (self.h / 2.0 - self.near)
            + self.far_stress(x) * far * (self.h / 2.0 - self.far)
        )

    def strength(self, force: float, far: float, near: float) -> tuple[float, float | None] | None:
        """Largest moment about the middle together with a force, and the block depth. None if the force alone is too large.

        The depth is None where the near bars do not yield (6.2.14).
        """
        shallow = 2.0 * self.near
        if force <= self.force(shallow, far, near):
            return self.fy * far * self.arm + force * (self.h / 2.0 - self.near), None
        if force > self.force(self.last, far, near) * (1.0 + 1e-12):
            return None
        x = solve(lambda depth: self.force(depth, far, near) - force, shallow, self.last)
        return self.moment(x, far, near), x


def solve(function, low: float, high: float) -> float:
    """Root of a function that rises between low and high, by bisection."""
    for _ in range(200):
        middle = (low + high) / 2.0
        if function(middle) < 0.0:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def section_of(v: dict, calc_id: str) -> Section:
    grade, steel = v["concrete"], v["steel"]
    h, far = v["height"], v["tension_cover"]
    near = v["compression_cover"] if v["compression_cover"] is not None else far
    alpha, beta = stress_block(grade)
    fc = CONCRETE[grade][0]
    _, fy, modulus = STEEL[steel]
    limit = limit_depth(grade, steel) * (h - far)
    if far + near >= h or 2.0 * near > limit:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the bars lie too deep in the section, those near the force would not yield.",
            hint="Reduce tension_cover and compression_cover or make the section higher.",
        )
    crush = 0.0033 - max(cube(grade) - 50.0, 0.0) * 1e-5
    return Section(v["width"], h, far, near, alpha * fc, beta, crush, fc, fy, modulus, limit)


def check_section(h0: float, h: float, calc_id: str) -> None:
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: effective_depth must be below height.",
            hint="Take off the cover, the tie and half a bar.",
        )


def column_steel(part: Section, force: float, eccentricity: float, first: float) -> dict[str, float]:
    """Least bars at the two faces for a force in N (6.2.17). first is e_0 − e_a, for the check of equation 6.2.17-5."""
    b, h, h0, near, fy, arm = part.b, part.h, part.h0, part.near, part.fy, part.arm
    side = 0.0020 * b * h
    outer = force * (eccentricity + h / 2.0 - part.far)
    limit = part.limit
    second = max((outer - part.stress * b * limit * (h0 - limit / 2.0)) / (fy * arm), side)
    rest = max(outer - fy * second * arm, 0.0)
    x = h0 * (1.0 - math.sqrt(max(1.0 - 2.0 * rest / (part.stress * b * h0**2), 0.0)))
    if x >= 2.0 * near:
        tension = (part.stress * b * x + fy * second - force) / fy
    else:
        tension = force * (eccentricity - h / 2.0 + near) / (fy * arm)
    if tension >= side:
        return {"far": tension, "near": second, "depth": x, "small": 0.0}
    far = side
    inner = h - near
    if force > part.fc * b * h:
        turned = force * (h / 2.0 - near - first) - part.fc * b * h * (inner - h / 2.0)
        far = max(far, turned / (fy * (inner - part.far)))
    target = force * (h / 2.0 - eccentricity - near)

    def about_near(depth: float) -> float:
        block = min(depth, h)
        return part.stress * b * block * (block / 2.0 - near) - part.far_stress(depth) * far * arm - target

    x = solve(about_near, 2.0 * near, part.last)
    second = max((force - part.stress * b * min(x, h) + part.far_stress(x) * far) / fy, side)
    return {"far": far, "near": second, "depth": min(x, h), "small": 1.0 if x > limit else 0.0}


def slope_ratio(v: dict, h0: float, calc_id: str) -> float:
    """λ of a frame column from the clear height or from the moment, before its limits (6.3.12, 11.4.6)."""
    if v["moment"] is not None:
        return v["moment"] * 1000.0 / (v["shear"] * h0)
    if v["clear_height"] is None:
        raise CalcError(
            "missing_input",
            f"{calc_id}: give clear_height or moment for the shear span ratio.",
            hint="clear_height is enough if the moment changes its sign within the storey, as in most frames.",
        )
    return v["clear_height"] * 1000.0 / (2.0 * h0)


def column_shear(v: dict, slope: float, limit: float, quake: bool) -> tuple[dict[str, float], bool]:
    """Shear strength with an axial force (6.3.12, 6.3.14, 11.4.7, 11.4.8). limit in N without γ_RE. True: too few ties."""
    fc, ft, _ = CONCRETE[v["concrete"]]
    b, h, h0 = v["width"], v["height"], v["effective_depth"]
    share, push, factor = (1.05, 0.056, 0.85) if quake else (1.75, 0.07, 1.0)
    fyv = stirrup_strength(v["stirrup_steel"])
    plain = share / (slope + 1.0) * ft * b * h0
    axial = v["force"] * 1000.0
    tension = v["axial_kind"] == "tension"
    counted = axial if tension else min(axial, 0.3 * fc * b * h)
    help_ = -0.2 * counted if tension else push * counted
    demand = factor * v["shear"] * 1000.0
    needed = max(demand - plain - help_, 0.0)
    least = 0.36 * ft * b * h0 if tension else 0.0
    if tension:
        needed = max(min(needed, demand), least)
    area = v["legs"] * math.pi * v["tie_diameter"] ** 2 / 4.0
    result = {
        "concrete_share": plain / factor / 1000.0,
        "axial_share": help_ / factor / 1000.0,
        "section_limit": limit / factor / 1000.0,
        "needed_steel": 1000.0 * needed / (fyv * h0),
        "shear_span_ratio": slope,
        "axial_ratio": axial / (fc * b * h),
    }
    if needed > 0.0:
        result["largest_spacing"] = area * fyv * h0 / needed
    spacing = v["spacing"] if v["spacing"] is not None else result.get("largest_spacing")
    ties = fyv * area / spacing * h0 if spacing is not None else 0.0
    strength = min(max(plain + help_ + ties, ties if tension else 0.0), limit)
    result.update(
        {
            "tie_share": ties / factor / 1000.0,
            "capacity": strength / factor / 1000.0,
            "utilization": 100.0 * demand / strength,
        }
    )
    return result, ties < needed * (1.0 - 1e-9)
