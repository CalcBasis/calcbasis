"""mechanical/H-1204 — conduction between two arcs of a round body."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-1204"


SHAPES = Source(
    title="Exterior shape factors from interior shape factors",
    publisher="J. H. Lienhard V, Massachusetts Institute of Technology, Pacific Rim Thermal Engineering Conference",
    year=2019,
    license_status="method_cited",
    section="Slides 6 to 13",
    url="https://web.mit.edu/lienhard/www/papers/conf/LIENHARD_PRTEC2019_Interior-and-exterior-conduction-shape-factors.pdf",
    note="Read for the proof that the shape factor of a disc between two isothermal arcs is the same inside and outside.",
)
ARCS = own(
    "Disc with two isothermal arcs mapped on a rectangle",
    "Derived by conformal mapping: the cross ratio of the four ends of the arcs sets the sides of the rectangle.",
)


def _mean(x: float) -> float:
    """Arithmetic-geometric mean of 1 and x."""
    a, b = 1.0, x
    while abs(a - b) > 1e-15 * a:
        a, b = (a + b) / 2.0, math.sqrt(a * b)
    return a


def _formula(v, ctx):
    path, rest = v["path"], 360.0 - v["first_arc"] - v["second_arc"]
    gap = v["gap_angle"] if v["gap_angle"] is not None else rest / 2.0
    other = rest - gap
    if min(gap, other) < 1e-6:
        raise scope_error(CALC_ID, "the arcs touch or overlap.", "The four angles have to add up to 360 degrees.")
    names = {"rod": ("rod_conductivity",), "around_hole": ("outer_conductivity",)}.get(
        path, ("rod_conductivity", "outer_conductivity")
    )
    if any(v[n] is None for n in names):
        raise CalcError(
            "missing_input", f"{CALC_ID}: {path} needs {' and '.join(names)}.", hint="Give the conductivity."
        )
    a, b, c, d = (math.sin(math.radians(x) / 2.0) for x in (v["first_arc"], v["second_arc"], gap, other))
    arcs, gaps = a * b, c * d  # their sum is sin((α + γ)/2)·sin((β + γ)/2)
    shape = _mean(math.sqrt(arcs / (arcs + gaps))) / _mean(math.sqrt(gaps / (arcs + gaps)))
    guide = sum(v[n] for n in names) * shape * v["length"] / 1000.0
    return {
        "heat_flow": guide * (v["first_temperature"] - v["second_temperature"]),
        "shape_factor": shape,
        "resistance": 1.0 / guide,
        "other_gap": other,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rod or hole with two contact arcs: heat flow between them",
        version="1.0.0",
        summary=(
            "Steady heat flow between two parts of the rim of a long rod, each at one temperature, with the rest "
            "of the rim insulated; the same through the solid around a round hole, or through both."
        ),
        keywords=(
            "conduction between arcs of a cylinder",
            "rod between two contacts",
            "shape factor of a disk with two isothermal arcs",
            "heat flow around a hole",
            "interior and exterior shape factor",
            "圆棒两弧面导热",
            "圆截面两接触面传热",
            "孔周围导热",
            "二维形状因子",
            "圆盘内外形状因子",
        ),
        inputs=(
            Param(
                "path",
                "Heat flows through the rod, through the large solid around a hole, or through both side by side.",
                kind="choice",
                choices=("rod", "around_hole", "both"),
            ),
            Param(
                "first_arc",
                "Angle of the arc at the first temperature.",
                unit="deg",
                symbol="α",
                hard_min=0.1,
                hard_max=359.0,
            ),
            Param(
                "second_arc",
                "Angle of the arc at the second temperature.",
                unit="deg",
                symbol="β",
                hard_min=0.1,
                hard_max=359.0,
            ),
            Param(
                "gap_angle",
                "Angle of one of the two insulated arcs between them; without it both are equal.",
                unit="deg",
                symbol="γ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=359.0,
                required=False,
            ),
            positive("length", "Length of the rod or hole.", "mm", "L"),
            temperature("first_temperature", "Temperature of the first arc.", "t_1"),
            temperature("second_temperature", "Temperature of the second arc.", "t_2"),
            positive("rod_conductivity", "Thermal conductivity of the rod.", "W/(m*K)", "k_i", required=False),
            positive(
                "outer_conductivity",
                "Thermal conductivity of the solid around the hole.",
                "W/(m*K)",
                "k_e",
                required=False,
            ),
        ),
        outputs=(
            Output("heat_flow", "Heat flow from the first to the second arc.", "W", "Q"),
            Output(
                "shape_factor",
                "Shape factor per length; it is the same inside and outside and does not depend on the diameter.",
                "1",
                "S_L",
            ),
            Output("resistance", "Thermal resistance between the arcs.", "K/W", "R_t"),
            Output("other_gap", "Angle of the other insulated arc.", "deg", "δ"),
        ),
        formulas=(
            "Q = k·S_L·L·(t_1 − t_2), R_t = 1/(k·S_L·L)",
            "k = k_i (rod), k = k_e (around_hole), k = k_i + k_e (both)",
            "S_L = K(m)/K(1 − m), m = sin(α/2)·sin(β/2)/[sin((α + γ)/2)·sin((β + γ)/2)]",
            "K(m) = π/(2·M(1, (1 − m)^0.5)), M the arithmetic-geometric mean",
            "δ = 360° − α − β − γ",
        ),
        assumptions=(
            (
                "The body is long, uniform and in steady state; each arc has one temperature and the rest of the rim "
                "lets no heat through."
            ),
            "With both, rod and solid touch the same two arcs and nothing passes between them elsewhere.",
        ),
        limitations=(
            "Contacts with a resistance of their own have to be added in series: see mechanical/H-1401.",
            "Around a hole the solid has to reach many diameters in every direction, or be insulated far away.",
        ),
        sources=(
            SHAPES,
            ARCS,
        ),
        related=(
            "mechanical/H-1202",
            "mechanical/H-1205",
            "mechanical/H-1401",
        ),
        formula=_formula,
    )
)
