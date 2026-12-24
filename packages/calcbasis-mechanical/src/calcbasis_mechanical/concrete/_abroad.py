"""Pieces that the concrete calculations to the Eurocodes and the Indian standards share."""

from __future__ import annotations

import math
from typing import NamedTuple

from calcbasis import CalcError, Param

from ..foundations._codes import (
    ALPHA_CC,
    SCOPE_CODES,
    SCOPE_EN,
    aci318,
    bending_steel,
    block,
    check_range,
    en1992,
    en_mean_tension,
    is456,
    slab_shear_strength,
    sp16,
    steel_stress,
)
from ..foundations._gb import _read, positive
from ..loads._en_seismic import en1998_1

__all__ = [
    "SCOPE_CODES",
    "aci318",
    "CEMENT",
    "CEMENT_AGEING",
    "COLUMN_SHAPE",
    "DUCTILITY",
    "column_shape",
    "curvature_ductility",
    "end_moments",
    "en_age_factor",
    "en_strains",
    "uncracked_section",
    "en_softening",
    "en_modulus",
    "en_mean_tension",
    "en_cot",
    "cracked_section",
    "block",
    "beam_section",
    "TEE_WIDTHS",
    "LINK_ANGLE",
    "ES",
    "ALPHA_CC",
    "BAR_STRENGTH",
    "CUBE_STRENGTH",
    "CYLINDER",
    "SAFETY",
    "SCOPE_EN",
    "SCOPE_IS",
    "check_range",
    "en1992",
    "en1998_1",
    "en_shear",
    "en_tension",
    "is456",
    "is13920",
    "is1343",
    "is_shear",
    "is_shear_limit",
    "sp16",
    "sp24",
    "bending_steel",
    "steel_stress",
]

is13920 = _read(
    "IS 13920:2016 with amendments 1 and 2, Ductile design and detailing of reinforced concrete structures subjected "
    "to seismic forces, Code of practice",
    "Bureau of Indian Standards",
    2016,
    "https://archive.org/details/gov.in.is.13920.2016",
)
sp24 = _read(
    "SP 24:1983, Explanatory handbook on the Indian Standard code of practice for plain and reinforced concrete",
    "Bureau of Indian Standards",
    1983,
    "https://law.resource.org/pub/in/bis/S03/is.sp.24.1983.pdf",
)
is1343 = _read(
    "IS 1343:2012, Prestressed concrete, Code of practice",
    "Bureau of Indian Standards",
    2012,
    "https://archive.org/details/gov.in.is.1343.2012",
)
SCOPE_IS = "Indian practice: the concrete strength is that of cubes, and the partial factors are inside the formulas."
CYLINDER = Param(
    "concrete_strength",
    "Characteristic cylinder strength of the concrete, 30 for C30/37.",
    unit="MPa",
    symbol="f_ck",
    hard_min=0.0,
    hard_min_exclusive=True,
)
CUBE_STRENGTH = Param(
    "concrete_strength",
    "Characteristic cube strength of the concrete, 25 for M25.",
    unit="MPa",
    symbol="f_ck",
    hard_min=0.0,
    hard_min_exclusive=True,
)
BAR_STRENGTH = Param(
    "yield_strength",
    "Characteristic yield strength of the bars.",
    unit="MPa",
    symbol="f_yk",
    hard_min=0.0,
    hard_min_exclusive=True,
)
SAFETY = Param(
    "concrete_factor",
    "Partial factor of the concrete: 1.5 for normal design cases, 1.2 for accidents.",
    unit="1",
    symbol="γ_c",
    default=1.5,
    default_reason="normal design cases (2.4.2.4)",
    hard_min=1.0,
    hard_max=2.0,
)
# Table 20 of IS 456: strength of the concrete and largest shear stress, MPa
_LIMIT = ((15.0, 2.5), (20.0, 2.8), (25.0, 3.1), (30.0, 3.5), (35.0, 3.7), (40.0, 4.0))


def en_tension(fck: float, factor: float = 1.5) -> float:
    """Design tensile strength f_ctd with α_ct = 1.0."""
    return 0.7 * en_mean_tension(fck) / factor


def en_shear(fck: float, ratio: float, d: float) -> float:
    """v_Rd,c of 6.2.2 without axial force, MPa. ratio is the bending steel in percent."""
    return slab_shear_strength("en1992", fck, ratio, d)[0]


def is_shear(fck: float, ratio: float) -> float:
    """τ_c of Table 19 of IS 456, by the formula behind the table (SP 16, 4.1). ratio in percent."""
    return slab_shear_strength("is456", fck, ratio, 1000.0)[0]


def is_shear_limit(fck: float) -> float:
    """τ_c,max of Table 20 of IS 456, for the next grade below."""
    return max(limit for grade, limit in _LIMIT if grade <= fck * (1.0 + 1e-9))


ES = 2.0e5  # modulus of the bars, MPa
LINK_ANGLE = Param(
    "link_angle",
    "Angle between the links and the axis of the beam, 90 for vertical links.",
    unit="deg",
    symbol="α",
    default=90.0,
    default_reason="vertical links",
    hard_min=45.0,
    hard_max=90.0,
)
TEE_WIDTHS = (
    positive(
        "flange_width", "Effective width of a flange in compression. Leave it out for a rectangle.", "mm", "b_f", False
    ),
    positive("flange_thickness", "Thickness of this flange.", "mm", "h_f", False),
)


def en_modulus(fck: float) -> float:
    """E_cm of Table 3.1 of EN 1992-1-1, MPa."""
    return 22000.0 * ((fck + 8.0) / 10.0) ** 0.3


def en_softening(fck: float) -> float:
    """ν of Expression (6.6N) for concrete cracked in shear."""
    return 0.6 * (1.0 - fck / 250.0)


def en_cot(use: float, extra: float = 0.0, top: float = 2.5) -> float | None:
    """Flattest strut, as cot θ from 1 to top, with (cot θ + extra)/(1 + cot²θ) not below use. None if there is none."""
    if use > (1.0 + extra) / 2.0 * (1.0 + 1e-12):
        return None
    root = math.sqrt(max(1.0 - 4.0 * use * (use - extra), 0.0))
    return min(max((1.0 + root) / (2.0 * use), 1.0), top)


class Section(NamedTuple):
    """Beam section in mm. A rectangle has flange = web and thickness = 0."""

    web: float
    flange: float
    thickness: float
    height: float
    depth: float
    steel: float
    top: float
    top_cover: float


def beam_section(v, calc_id: str) -> Section:
    """Read width, height, effective_depth, steel_area, the flange and the compression steel, and check them."""
    web, height, depth = v["width"], v["height"], v["effective_depth"]
    if depth >= height:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: effective_depth must be below height.",
            hint="It ends at the centre of the tension bars.",
        )
    flange, thickness = v["flange_width"], v["flange_thickness"]
    if (flange is None) != (thickness is None):
        raise CalcError(
            "missing_input",
            f"{calc_id}: a flange needs flange_width and flange_thickness.",
            hint="Give both, or leave both out for a rectangle.",
        )
    if flange is None:
        flange, thickness = web, 0.0
    elif flange < web or thickness >= depth:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the flange must be at least as wide as the web and thinner than the effective depth.",
            hint="flange_width is the whole width with the web.",
        )
    top, cover = v["compression_steel"], v["compression_cover"]
    if top > 0.0 and cover is None:
        raise CalcError(
            "missing_input",
            f"{calc_id}: compression_steel needs compression_cover.",
            hint="Give the distance from the compressed edge to the centre of these bars.",
        )
    if cover is not None and cover >= depth:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: compression_cover must be below effective_depth.",
            hint="It is the distance from the compressed edge.",
        )
    return Section(web, flange, thickness, height, depth, v["steel_area"], top, cover or 0.0)


def cracked_section(s: Section, ratio: float) -> tuple[float, float]:
    """Neutral axis depth and second moment of area (in concrete) of a section cracked by bending. ratio is E_s over E_c."""

    def share(x: float) -> float:
        return ratio - 1.0 if x > s.top_cover else ratio

    low, high = 0.0, s.depth
    for _ in range(200):
        x = (low + high) / 2.0
        pressed = s.flange * x**2 / 2.0 - (s.flange - s.web) * max(x - s.thickness, 0.0) ** 2 / 2.0
        if pressed + share(x) * s.top * (x - s.top_cover) < ratio * s.steel * (s.depth - x):
            low = x
        else:
            high = x
    x = (low + high) / 2.0
    inertia = s.flange * x**3 / 3.0 - (s.flange - s.web) * max(x - s.thickness, 0.0) ** 3 / 3.0
    return x, inertia + share(x) * s.top * (x - s.top_cover) ** 2 + ratio * s.steel * (s.depth - x) ** 2


def uncracked_section(s: Section, ratio: float) -> tuple[float, float]:
    """Depth of the centroid and second moment of area (in concrete) of the whole section."""
    wings = (s.flange - s.web) * s.thickness
    parts = (
        (s.web * s.height, s.height / 2.0, s.web * s.height**3 / 12.0),
        (wings, s.thickness / 2.0, wings * s.thickness**2 / 12.0),
        ((ratio - 1.0) * s.steel, s.depth, 0.0),
        ((ratio - 1.0) * s.top, s.top_cover, 0.0),
    )
    x = sum(area * at for area, at, _ in parts) / sum(area for area, _, _ in parts)
    return x, sum(own + area * (at - x) ** 2 for area, at, own in parts)


class Strains(NamedTuple):
    """Strains of Table 3.1 of EN 1992-1-1 (as plain numbers) and the exponent of the parabola."""

    peak: float
    crush: float
    parabola: float
    ultimate: float
    exponent: float
    bilinear: float


def en_strains(fck: float) -> Strains:
    """ε_c1, ε_cu1, ε_c2, ε_cu2 (the same as ε_cu3), n and ε_c3 from the formulas of Table 3.1."""
    peak = min(0.7 * (fck + 8.0) ** 0.31, 2.8) / 1000.0
    if fck <= 50.0:
        return Strains(peak, 0.0035, 0.002, 0.0035, 2.0, 0.00175)
    left = ((90.0 - fck) / 100.0) ** 4
    return Strains(
        peak,
        (2.8 + 27.0 * left) / 1000.0,
        (2.0 + 0.085 * (fck - 50.0) ** 0.53) / 1000.0,
        (2.6 + 35.0 * left) / 1000.0,
        1.4 + 23.4 * left,
        (1.75 + 0.55 * (fck - 50.0) / 40.0) / 1000.0,
    )


CEMENT = Param(
    "cement_class",
    "Class of the cement: slow (S, CEM 32.5 N), normal (N, CEM 32.5 R and 42.5 N) or rapid (R, CEM 42.5 R and 52.5).",
    kind="choice",
    choices=("slow", "normal", "rapid"),
)
CEMENT_AGEING = {"slow": 0.38, "normal": 0.25, "rapid": 0.20}  # s of 3.1.2 (6)


def en_age_factor(age: float, cement: str) -> float:
    """β_cc(t) of Expression (3.2), age in days."""
    return math.exp(CEMENT_AGEING[cement] * (1.0 - math.sqrt(28.0 / age)))


COLUMN_SHAPE = (
    Param(
        "shape",
        "Shape of the section.",
        kind="choice",
        choices=("rectangular", "circular"),
        default="rectangular",
        default_reason="the most common shape",
    ),
    positive("height", "Depth of the section in the direction of the bending, or the diameter of a circle.", "mm", "h"),
    positive(
        "width", "Width of a rectangular section, across the bending. Leave it out for a circle.", "mm", "b", False
    ),
)


def column_shape(v, calc_id: str) -> tuple[float, float]:
    """Area and second moment of area of the concrete section."""
    h, b = v["height"], v["width"]
    if v["shape"] == "circular":
        if b is not None:
            raise CalcError(
                "invalid_value",
                f"{calc_id}: a circular section has no width.",
                hint="Give the diameter as height and leave width out.",
            )
        return math.pi * h**2 / 4.0, math.pi * h**4 / 64.0
    if b is None:
        raise CalcError(
            "missing_input",
            f"{calc_id}: a rectangular section needs width.",
            hint="Give width, or choose shape circular.",
        )
    return b * h, b * h**3 / 12.0


def end_moments(v, calc_id: str) -> tuple[float, float]:
    """The two end moments and the equal moment M_0e of Expression (5.32), kN·m."""
    large, small = v["large_moment"], v["small_moment"]
    if abs(small) > large * (1.0 + 1e-12):
        raise CalcError(
            "invalid_value",
            f"{calc_id}: small_moment must not be larger than large_moment.",
            hint="large_moment is the end moment with the larger size, always entered as positive.",
        )
    return large, max(0.6 * large + 0.4 * small, 0.4 * large)


DUCTILITY = (
    positive("basic_factor", "Basic value of the behaviour factor, from Table 5.1 of EN 1998-1.", "1", "q_o"),
    positive("period", "Fundamental period of the building in the plane of the bending.", "s", "T_1"),
    positive("corner_period", "Period at the end of the flat part of the spectrum.", "s", "T_C"),
    Param(
        "steel_class",
        "Class of the long bars to EN 1992-1-1, Annex C. Class B needs 1.5 times the ductility.",
        kind="choice",
        choices=("B", "C"),
    ),
)


def curvature_ductility(v, calc_id: str) -> float:
    """μ_φ of 5.2.3.4 of EN 1998-1."""
    q = v["basic_factor"]
    if q < 1.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: basic_factor must be at least 1.",
            hint="Table 5.1 of EN 1998-1 gives 1.5 to about 5.9.",
        )
    ratio = max(v["corner_period"] / v["period"], 1.0)
    return (1.0 + 2.0 * (q - 1.0) * ratio) * (1.5 if v["steel_class"] == "B" else 1.0)
