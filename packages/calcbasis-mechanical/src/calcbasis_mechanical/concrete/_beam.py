"""Rules of GB/T 50010 and small helpers that the calculations of concrete members share (IDs R-xxxx)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ..foundations._concrete import (  # noqa: F401  (used by the calculations)
    CONCRETE,
    SCOPE_CONCRETE,
    STEEL,
    above_c50,
    cube,
    gb50010,
    limit_depth,
    stress_block,
    weak_concrete,
)
from ..foundations._gb import _LIBRARY, _MOHURD, _read, positive

SCOPE = SCOPE_CONCRETE
statics = Source(
    title="Own derivation from statics",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Equilibrium and beam theory; no coefficient of a code is used.",
)
gb50011 = _read(
    "GB/T 50011-2010 (2024 edition), Standard for seismic design of buildings",
    _MOHURD,
    2024,
    _LIBRARY + "2d595270e2.html",
)
gb55008 = _read("GB 55008-2021, General code for concrete structures", _MOHURD, 2021, _LIBRARY + "f79ac9fc89.html")
jgj3 = _read(
    "JGJ 3-2010, Technical specification for concrete structures of tall building",
    _MOHURD,
    2010,
    _LIBRARY + "15d1501d.html",
)
GRADES = Param(
    "seismic_grade",
    "Seismic grade of the frame, one is the strictest (mechanical/L-8116).",
    kind="choice",
    choices=("one", "two", "three", "four"),
)
CONCRETE_GRADE = Param("concrete", "Strength grade of the concrete.", kind="choice", choices=tuple(CONCRETE))
BARS = Param(
    "steel",
    "Grade of the bars along the beam. HRB400 also stands for HRBF400 and RRB400, HRB500 for HRBF500.",
    kind="choice",
    choices=tuple(STEEL),
)
STIRRUP_STEEL = Param(
    "stirrup_steel",
    "Grade of the stirrups. At most 360 MPa count (4.2.3).",
    kind="choice",
    choices=tuple(STEEL),
    default="HRB400",
    default_reason="the usual grade of stirrups",
)
TOP_FLANGE = (
    positive(
        "flange_width",
        "Width of the flange on the compressed side that counts (R-1409). Leave out for a rectangle.",
        "mm",
        "b'_f",
        False,
    ),
    positive("flange_height", "Thickness of the flange on the compressed side.", "mm", "h'_f", False),
)
BOTTOM_FLANGE = (
    positive("tension_flange_width", "Width of the flange on the tension side, for an I-section.", "mm", "b_f", False),
    positive("tension_flange_height", "Thickness of the flange on the tension side.", "mm", "h_f", False),
)
LOAD_KIND = (
    Param(
        "load_kind",
        "concentrated: a separate beam where point loads cause at least 75 % of the shear at the support. general: all other beams.",
        kind="choice",
        choices=("general", "concentrated"),
        default="general",
        default_reason="floor beams that are cast with their slab",
    ),
    positive(
        "shear_span",
        "Distance from the point load to the support, for load_kind concentrated.",
        "mm",
        "a",
        False,
    ),
)
ALONG = "Plane sections stay plane, and concrete carries no tension."


def need_together(calc_id: str, hint: str, **pair) -> bool:
    """True if all values are given, False if none is. Anything else is an error."""
    given = [value is not None for value in pair.values()]
    if any(given) and not all(given):
        raise CalcError("missing_input", f"{calc_id}: {' and '.join(pair)} belong together.", hint=hint)
    return all(given)


def flanges(v: dict, calc_id: str) -> tuple[float, float, float, float]:
    """Width and thickness of the compressed flange and of the tension flange. A missing flange is (b, 0)."""
    b, h = v["width"], v["height"]
    found = []
    for name in ("flange", "tension_flange"):
        wide, thick = v.get(f"{name}_width"), v.get(f"{name}_height")
        if need_together(
            calc_id, "Give both sizes of the flange or none.", **{f"{name}_width": wide, f"{name}_height": thick}
        ):
            if wide < b:
                raise CalcError(
                    "invalid_value",
                    f"{calc_id}: {name}_width must not be below the width of the web.",
                    hint="Enter the whole width of the flange with the web in it.",
                )
            found += [wide, thick]
        else:
            found += [b, 0.0]
    if found[1] + found[3] >= h:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the flanges are thicker than the beam is high.",
            hint="Check height and the thickness of the flanges.",
        )
    return tuple(found)


def modulus_of_concrete(grade: str) -> float:
    """E_c of Table 4.1.5 in MPa: 1e5/(2.2 + 34.7/f_cu,k), rounded to 500 as in the table."""
    return 500.0 * round(1e5 / (2.2 + 34.7 / cube(grade)) / 500.0)


def stirrup_strength(steel: str) -> float:
    """f_yv for shear and torsion (4.2.3)."""
    return min(STEEL[steel][1], 360.0)


def crushing(grade: str) -> float:
    """β_c of 6.3.1."""
    return above_c50(grade, 1.0, 0.8)


def web_factor(ratio: float, thick: float = 0.25, thin: float = 0.20) -> float:
    """Factor of 6.3.1 and 6.4.1 for h_w/b: thick up to 4, thin from 6, linear between."""
    return thick + (thin - thick) * (min(max(ratio, 4.0), 6.0) - 4.0) / 2.0


def section_factor(h0: float, top: float, bottom: float, h: float, b: float) -> tuple[float, float]:
    """Height of the web (6.3.1) and the factor of the section limit."""
    web = h - top - bottom if bottom > 0.0 else h0 - top
    return web, web_factor(web / b)


def shear_share(kind: str, span: float | None, h0: float, calc_id: str) -> tuple[float, float]:
    """α_cv of 6.3.4 and the shear span ratio λ (0 for general beams)."""
    if kind == "general":
        return 0.7, 0.0
    if span is None:
        raise CalcError(
            "missing_input",
            f"{calc_id}: load_kind concentrated needs shear_span.",
            hint="Distance from the point load to the face of the support.",
        )
    ratio = min(max(span / h0, 1.5), 3.0)
    return 1.75 / (ratio + 1.0), ratio


def stirrup_spacing(h: float, high: bool) -> float:
    """Largest spacing of stirrups in mm (Table 9.2.9). high: V > 0.7·f_t·b·h0."""
    for limit, close, wide in ((300.0, 150.0, 200.0), (500.0, 200.0, 300.0), (800.0, 250.0, 350.0)):
        if h <= limit:
            return close if high else wide
    return 300.0 if high else 400.0


def least_ratio(grade: str, steel: str) -> float:
    """Smallest ratio of the tension steel of a beam (Table 8.5.1)."""
    return max(0.0020, 0.45 * CONCRETE[grade][1] / STEEL[steel][1])


def strain_factor(grade: str, ratio: float, stress: float, repeated: bool = False) -> float:
    """ψ of equation 7.1.2-2."""
    if repeated or stress <= 0.0:
        return 1.0 if repeated else 0.2
    return min(max(1.1 - 0.65 * CONCRETE[grade][2] / (ratio * stress), 0.2), 1.0)


def compressed(x: float, b: float, wide: float, thick: float) -> tuple[float, float]:
    """Area of a compressed zone of depth x and its first moment about the compressed edge."""
    top, rest = min(x, thick), max(x - thick, 0.0)
    return wide * top + b * rest, wide * top**2 / 2.0 + b * rest * (thick + rest / 2.0)


def bending_steel(
    moment: float,
    b: float,
    h0: float,
    wide: float,
    thick: float,
    stress: float,
    strength: float,
    limit: float,
    top: float | None,
    calc_id: str,
) -> dict[str, float]:
    """Steel of a rectangle or T-section for a moment in N·mm (6.2.10, 6.2.11). stress is α1·fc."""
    flange = stress * wide * thick * (h0 - thick / 2.0)
    deepest = limit * h0
    area, first = compressed(deepest, b, wide, thick)
    largest = stress * (area * h0 - first)
    extra = 0.0
    if moment > largest * (1.0 + 1e-12):
        if top is None:
            raise CalcError(
                "out_of_scope",
                f"{calc_id}: the moment is above {largest / 1e6:.4g} kN·m, the most without compression steel.",
                hint="Make the beam deeper or wider, use stronger concrete, or give compression_cover to add compression steel.",
            )
        if deepest < 2.0 * top or top >= h0:
            raise CalcError(
                "out_of_scope",
                f"{calc_id}: the compression steel lies too deep to yield (6.2.10-4 needs a stress block of {2.0 * top:.4g} mm).",
                hint="Reduce compression_cover or make the beam deeper.",
            )
        x = deepest
        extra = (moment - largest) / (strength * (h0 - top))
    else:
        within = moment <= flange
        width = wide if within else b
        rest = moment if within else moment - stress * (wide - b) * thick * (h0 - thick / 2.0)
        x = h0 * (1.0 - math.sqrt(max(1.0 - 2.0 * rest / (stress * width * h0**2), 0.0)))
        area, _ = compressed(x, b, wide, thick)
    return {
        "tension": stress * area / strength + extra,
        "compression": extra,
        "depth": x,
        "largest": largest,
        "flange": flange,
    }


def plastic_torsion(b: float, h: float) -> float:
    """W_t of a rectangle (6.4.3-1)."""
    low, high = min(b, h), max(b, h)
    return low**2 / 6.0 * (3.0 * high - low)


def beam_torsion(b: float, h: float, sizes: tuple[float, float, float, float]) -> list[tuple[str, float, float, float]]:
    """Web and flanges as (name, W_t, length, thickness) of 6.4.3. The flanges count up to six thicknesses beyond the web."""
    wide, thick, low_wide, low_thick = sizes
    parts = [("web", plastic_torsion(b, h), h, b)]
    for name, width, height in (("flange", wide, thick), ("tension_flange", low_wide, low_thick)):
        if height > 0.0 and width > b:
            out = min(width, b + 6.0 * height) - b
            parts.append((name, height**2 / 2.0 * out, out, height))
    return parts


def torsion_factor(shear: float, torsion: float, plastic: float, b: float, h0: float, ratio: float) -> float:
    """β_t of equations 6.4.8-2 and 6.4.8-5. ratio is λ, 0 for general beams."""
    if torsion <= 0.0:
        return 0.5
    factor = 0.2 * (ratio + 1.0) if ratio > 0.0 else 0.5
    return min(max(1.5 / (1.0 + factor * shear * plastic / (torsion * b * h0)), 0.5), 1.0)


def core(length: float, thickness: float, cover: float, calc_id: str) -> tuple[float, float]:
    """Area and perimeter inside the stirrup of one rectangle."""
    one, two = length - 2.0 * cover, thickness - 2.0 * cover
    if one <= 0.0 or two <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: core_cover leaves no core inside the stirrups.",
            hint="It is the concrete cover of the stirrup plus the diameter of the stirrup.",
        )
    return one * two, 2.0 * (one + two)


def part_steel(
    torsion: float, share: float, area: float, perimeter: float, ratio: float, strength: float, stirrup: float
) -> tuple[float, float]:
    """One stirrup leg per length and all bars along the beam for a torsion moment in N·mm (6.4.4). share: part of the concrete."""
    leg = max(torsion - share, 0.0) / (1.2 * math.sqrt(ratio) * stirrup * area)
    return leg, ratio * stirrup * leg * perimeter / strength


def side_share(b: float, core_width: float, core_height: float) -> tuple[int, float, float]:
    """Levels of torsion bars over the height (9.2.5) and the shares of the steel at the bottom and at one level between."""
    gaps = max(math.ceil(core_height / min(200.0, b) * (1.0 - 1e-9)), 1)
    around = 2.0 * (core_width + core_height)
    return gaps + 1, (core_width + core_height / gaps) / around, 2.0 * core_height / gaps / around


def one_side_steel(moment: float, b: float, h0: float, stress: float, strength: float) -> tuple[float, float] | None:
    """Steel area and block depth of a rectangle without compression steel, moment in N·mm. None if it crushes."""
    rest = 1.0 - 2.0 * moment / (stress * b * h0**2)
    if rest < 0.0:
        return None
    x = h0 * (1.0 - math.sqrt(rest))
    return stress * b * x / strength, x
