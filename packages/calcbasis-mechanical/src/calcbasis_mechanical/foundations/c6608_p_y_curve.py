"""mechanical/C-6608 — p-y curve of a laterally loaded pile (FHWA GEC 9)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec9, positive
from ._ground import _between as between

CALC_ID = "mechanical/C-6608"

_PCI = 271.4471375  # kN/m3
_TSF = 95.76051796  # kPa
# Factors read from Figures A-6, A-10 and A-11 at the depth over the diameter.
_CLAY_STATIC = (0.0, 0.4, 1.0, 2.0, 3.0, 4.0), (0.20, 0.31, 0.445, 0.545, 0.58, 0.60)
_CLAY_CYCLIC = (0.0, 0.5, 1.0, 2.0), (0.20, 0.27, 0.30, 0.31)
_SAND_A = {
    "static": (
        (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0),
        (2.90, 2.48, 2.12, 1.73, 1.48, 1.26, 1.06, 0.95, 0.90, 0.88),
    ),
    "cyclic": ((0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0), (0.71, 0.93, 1.07, 1.10, 1.03, 0.99, 0.96, 0.90, 0.88)),
}
_SAND_B = {
    "static": (
        (0.0, 0.6, 1.05, 1.55, 2.05, 2.55, 3.0, 3.5, 4.0, 5.0),
        (2.22, 1.85, 1.56, 1.25, 1.04, 0.88, 0.70, 0.59, 0.53, 0.50),
    ),
    "cyclic": (
        (0.0, 0.55, 1.05, 1.55, 2.05, 2.55, 3.0, 3.5, 4.0),
        (0.52, 0.715, 0.845, 0.857, 0.82, 0.776, 0.70, 0.60, 0.55),
    ),
}
_SAND_K = {"loose": (20.0, 25.0), "medium": (60.0, 90.0), "dense": (125.0, 225.0)}
SCOPE = "Follows a manual of the FHWA. The AASHTO specifications decide for a bridge in the United States."


def _need(v, *names):
    lost = [n for n in names if v[n] is None]
    if lost:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: this ground needs {', '.join(lost)}.",
            hint="The text of each input says for which ground it counts.",
        )
    return [v[n] for n in names]


def _wedge(strength, weight, depth, size, slope):
    # Equations A-1 and A-2.
    return min(3.0 + weight * depth / strength + slope * depth / size, 9.0) * strength * size


def _soft_clay(v, size, z, y, cyclic):
    strength, weight, strain = _need(v, "undrained_strength", "unit_weight", "strain_50")
    most, half = _wedge(strength, weight, z, size, v["wedge_factor"]), 2.5 * strain * size
    ratio = y / half
    if not cyclic:
        return most, min(0.5 * ratio ** (1.0 / 3.0), 1.0) * most, half
    critical = 6.0 * strength * size / (weight * size + v["wedge_factor"] * strength)
    last = 0.72 * min(z / critical, 1.0)
    share = 0.5 * ratio ** (1.0 / 3.0) if ratio <= 3.0 else 0.72 + (last - 0.72) * min((ratio - 3.0) / 12.0, 1.0)
    return most, share * most, half


def _strain(v):
    if v["strain_50"] is not None:
        return v["strain_50"]
    mean = (v["mean_strength"] or v["undrained_strength"]) / _TSF
    if not 0.5 <= mean <= 4.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: this clay is outside the table for strain_50.",
            hint="The table runs from 48 to 383 kPa. Give strain_50 from a triaxial test.",
        )
    return 0.007 if mean < 1.0 else 0.005 if mean < 2.0 else 0.004


def _stiff_clay(v, size, z, y, cyclic):
    strength, weight = _need(v, "undrained_strength", "unit_weight")
    mean = v["mean_strength"] or strength
    most = min(_wedge(mean, weight, z, size, 0.5), 9.0 * strength * size)
    half = 2.5 * _strain(v) * size
    # A-19 to A-21: y = 16·r⁴·y_50 + 9.6·r⁴·y_50·log N, with r = p/p_u.
    cycles = 9.6 * math.log10(v["cycles"]) if cyclic else 0.0
    return most, min((y / half / (16.0 + cycles)) ** 0.25, 1.0) * most, half


def _stiff_clay_water(v, size, z, y, cyclic):
    strength, weight = _need(v, "undrained_strength", "unit_weight")
    mean = v["mean_strength"] or strength
    most = min(2.0 * mean * size + weight * size * z + 2.83 * mean * z, 11.0 * strength * size)
    half = _strain(v) * size
    growth = v["modulus_growth"]
    if growth is None:
        tsf = mean / _TSF
        if not 0.5 <= tsf <= 4.0:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this clay is outside the table for modulus_growth.",
                hint="The table runs from 48 to 383 kPa.",
            )
        growth = (200.0 if cyclic else 500.0) * _PCI * (1.0 if tsf < 1.0 else 2.0 if tsf < 2.0 else 4.0)
    line = growth * z
    a = between(z / size, *_CLAY_STATIC)
    if not cyclic:
        edge = a * half
        if y <= edge:
            meet = (0.5 * most / line) ** 2 / half if line > 0.0 else math.inf
            curve = 0.5 * most * math.sqrt(y / half)
            return most, min(line * y, curve) if meet <= edge else curve, half
        if y <= 6.0 * edge:
            return most, most * (0.5 * math.sqrt(y / half) - 0.055 * ((y - edge) / edge) ** 1.25), half
        fall = 0.0625 * (min(y, 18.0 * edge) - 6.0 * edge) / half
        return most, most * max(0.5 * math.sqrt(6.0 * a) - 0.411 - fall, 0.0), half
    top, peak = between(z / size, *_CLAY_CYCLIC), 4.1 * a * half
    if y <= 0.6 * peak:
        curve = top * most * (1.0 - abs((y - 0.45 * peak) / (0.45 * peak)) ** 2.5)
        meets = line * 0.6 * peak > 0.936 * top * most
        return most, min(line * y, curve) if meets else curve, half
    return most, most * max(0.936 * top - 0.085 * (min(y, 1.8 * peak) - 0.6 * peak) / half, 0.0), half


def _sand(v, size, z, y, cyclic):
    angle, weight = _need(v, "friction_angle", "unit_weight")
    phi = math.radians(angle)
    alpha, beta, rest = phi / 2.0, math.pi / 4.0 + phi / 2.0, 0.4
    active, tb = math.tan(math.pi / 4.0 - phi / 2.0) ** 2, math.tan(beta)
    shear = math.tan(phi) * math.sin(beta)
    wedge = rest * z * shear / (math.tan(beta - phi) * math.cos(alpha))
    wedge += tb / math.tan(beta - phi) * (size + z * tb * math.tan(alpha))
    wedge += rest * z * tb * (shear - math.tan(alpha)) - active * size
    deep = active * size * (tb**8 - 1.0) + rest * size * math.tan(phi) * tb**4
    base = weight * z * min(wedge, deep)
    kind = "cyclic" if cyclic else "static"
    most, middle = between(z / size, *_SAND_A[kind]) * base, between(z / size, *_SAND_B[kind]) * base
    growth = v["modulus_growth"]
    if growth is None:
        _need(v, "density")
        growth = _SAND_K[v["density"]][v["water"] == "above"] * _PCI
    y_m, y_u = size / 60.0, 3.0 * size / 80.0
    slope = (most - middle) / (y_u - y_m)
    if y >= y_u:
        curve = most
    elif y >= y_m:
        curve = middle + slope * (y - y_m)
    else:
        curve = middle * (y / y_m) ** (slope * y_m / middle) if y > 0.0 else 0.0
    return most, min(growth * z * y, curve), y_m


def _weak_rock(v, size, z, y, ctx):
    strength, modulus, rqd = _need(v, "rock_strength", "rock_modulus", "rqd")
    if not 0.5 <= strength <= 5.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the curve is for rock with a strength of 0.5 to 5 MPa.",
            hint="Treat weaker ground as stiff clay. For stronger rock use tests.",
        )
    near = min(z / size, 3.0)
    reduction = 1.0 - 2.0 / 3.0 * rqd / 100.0
    most = reduction * 1000.0 * strength * size * (1.0 + 1.4 * near)
    first = (100.0 + 400.0 * near / 3.0) * 1000.0 * modulus
    half = v["rock_strain"] * size
    edge = (most / (2.0 * half**0.25 * first)) ** (4.0 / 3.0)
    return most, first * y if y <= edge else min(most / 2.0 * (y / half) ** 0.25, most), half


def _liquefied(size, z, y, ctx):
    if z > 6.1 or y > 0.1525 or not 0.3 <= size <= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the curve for liquefied sand is for depths to 6 m, movements to 150 mm and diameters of 0.3 to 1 m.",
            hint="Outside these limits take no resistance from the liquefied sand.",
        )
    a, b, c = 3e-7 * (z + 1.0) ** 6.05, 2.80 * (z + 1.0) ** 0.11, 2.85 * (z + 1.0) ** -0.41
    plain = a * (b * 1000.0 * y) ** c
    if plain > 15.0:
        ctx.warn("limited", "The tests reached about 15 kN/m on a pile of 324 mm. The curve stops there.")
    return 15.0 * (3.81 * math.log(size) + 5.6), min(plain, 15.0) * (3.81 * math.log(size) + 5.6), None


def _formula(v, ctx):
    soil, size, z, y = v["soil"], v["pile_diameter"], v["depth"], v["movement"] / 1000.0
    cyclic = v["loading"] == "cyclic"
    if soil == "weak_rock":
        most, now, half = _weak_rock(v, size, z, y, ctx)
    elif soil == "liquefied_sand":
        most, now, half = _liquefied(size, z, y, ctx)
    else:
        if cyclic and soil == "stiff_clay" and v["cycles"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: stiff clay under cyclic load needs cycles.", hint="Number of load cycles."
            )
        find = {
            "soft_clay": _soft_clay,
            "stiff_clay": _stiff_clay,
            "stiff_clay_water": _stiff_clay_water,
            "sand": _sand,
        }[soil]
        most, now, half = find(v, size, z, y, cyclic)
    share = v["p_multiplier"]
    result = {
        "resistance": share * now,
        "ultimate_resistance": share * most,
        "secant_stiffness": share * now / y,
        "pressure": share * now / size,
    }
    if most > 0.0:
        result["mobilized"] = 100.0 * now / most
    if half is not None:
        result["reference_movement"] = 1000.0 * half
    return result


register(
    Calculation(
        id=CALC_ID,
        name="p-y curve of a laterally loaded pile (FHWA GEC 9)",
        version="1.0.0",
        summary="Soil resistance per metre of pile at a given lateral movement and depth, for soft clay, stiff clay, sand, weak rock and liquefied sand, by the p-y curves in FHWA GEC 9.",
        keywords=(
            "p-y curve",
            "lateral pile",
            "soil spring",
            "Matlock",
            "Reese",
            "soft clay",
            "stiff clay",
            "sand",
            "weak rock",
            "liquefied sand",
            "p-y 曲线",
            "水平受荷桩",
            "土弹簧",
            "侧向土抗力",
            "软黏土",
            "液化砂土",
            "弱岩",
        ),
        inputs=(
            Param(
                "soil",
                "soft_clay (Matlock); stiff_clay without free water; stiff_clay_water with free water at the surface; sand (Reese); weak_rock; liquefied_sand.",
                kind="choice",
                choices=("soft_clay", "stiff_clay", "stiff_clay_water", "sand", "weak_rock", "liquefied_sand"),
            ),
            positive("pile_diameter", "Diameter or width of the pile.", "m", "D"),
            positive("depth", "Depth below the ground or rock surface.", "m", "z"),
            positive("movement", "Lateral movement of the pile at this depth.", "mm", "y"),
            Param(
                "loading",
                "Static or cyclic load, for clay and sand.",
                kind="choice",
                choices=("static", "cyclic"),
                default="cyclic",
                default_reason="it gives the lower resistance",
            ),
            positive("cycles", "stiff_clay, cyclic: number of load cycles.", "1", "N", False),
            positive("undrained_strength", "Clay: undrained shear strength at this depth.", "kPa", "s_u", False),
            positive(
                "mean_strength",
                "Stiff clay: mean undrained strength from the surface down to this depth. Without it, the strength at this depth.",
                "kPa",
                "s_a",
                False,
            ),
            positive(
                "unit_weight", "Clay and sand: mean effective unit weight above this depth.", "kN/m**3", "γ", False
            ),
            positive(
                "strain_50",
                "Clay: strain at half the strength in a triaxial test. For stiff clay the table fills it in.",
                "1",
                "ε_50",
                False,
            ),
            positive(
                "wedge_factor",
                "soft_clay: Matlock's factor, 0.5 for soft and 0.25 for medium clay.",
                "1",
                "J",
                default=0.25,
                default_reason="the lower value",
            ),
            Param(
                "friction_angle",
                "Sand: friction angle.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=20.0,
                hard_max=45.0,
            ),
            Param(
                "density",
                "Sand: density, for the growth of the modulus with depth.",
                kind="choice",
                choices=("loose", "medium", "dense"),
                required=False,
            ),
            Param(
                "water",
                "Sand: below or above the water table.",
                kind="choice",
                choices=("submerged", "above"),
                default="submerged",
                default_reason="the lower modulus",
            ),
            positive(
                "modulus_growth",
                "Sand and stiff_clay_water: growth of the soil modulus with depth, instead of the table.",
                "kN/m**3",
                "k",
                False,
            ),
            positive("rock_strength", "Rock: unconfined compressive strength of intact rock.", "MPa", "q_u", False),
            positive("rock_modulus", "Rock: deformation modulus of the rock mass.", "MPa", "E_m", False),
            Param(
                "rqd",
                "Rock: rock quality designation.",
                unit="percent",
                symbol="RQD",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "rock_strain",
                "Rock: strain factor, 0.00005 to 0.0005.",
                unit="1",
                symbol="k_rm",
                default=0.0005,
                default_reason="it gives the softest curve",
                hard_min=5e-05,
                hard_max=0.0005,
            ),
            Param(
                "p_multiplier",
                "Factor for a pile in a group (C-6610).",
                unit="1",
                symbol="P_m",
                default=1.0,
                default_reason="a single pile",
                hard_min=0.05,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("resistance", "Soil resistance per metre of pile.", "kN/m", "p"),
            Output("ultimate_resistance", "Largest soil resistance per metre of pile.", "kN/m", "p_u"),
            Output("mobilized", "Resistance over the largest one.", "percent", "p/p_u"),
            Output("secant_stiffness", "Resistance over the movement, for a spring model.", "kN/m**2", "E_s"),
            Output("pressure", "Resistance over the width of the pile.", "kPa", "q"),
            Output(
                "reference_movement",
                "Movement at half the resistance for clay and rock; end of the curved part for sand.",
                "mm",
                "y_r",
            ),
        ),
        formulas=(
            "soft clay: p_u = min(3 + γ·z/s_u + J·z/D, 9)·s_u·D",
            "soft clay: p = 0.5·p_u·(y/y_r)^(1/3) ≤ p_u, y_r = 2.5·ε_50·D",
            "stiff clay: p = p_u·(y/(y_r·(16 + 9.6·log₁₀N)))^(1/4)",
            "stiff clay, water: p_c = min((2·D + 2.83·z)·s_a + γ·D·z, 11·s_u·D)",
            "stiff clay, water: p = min(k·z·y, 0.5·p_c·√(y/y_r)), then equations A-12 to A-18",
            "sand: p = min(k·z·y, C·y^(1/n)) up to D/60, straight on to p_u = A·p_s at 3·D/80",
            "rock: p_u = (1 − RQD/150 %)·q_u·D·(1 + 1.4·z/D), z ≤ 3·D",
            "rock: p = K·y, then 0.5·p_u·(y/y_r)^(1/4); K = (100 + 400·z/(3·D))·E_m",
            "liquefied: p = 3·10⁻⁷·(z + 1)^6.05·(B·y)^C·(3.81·ln D + 5.6)",
            "all results are multiplied by P_m",
        ),
        assumptions=(
            "The pile is vertical, and the ground is level.",
            "Equations A-23 and A-24 give p_s for sand as the smaller of a wedge near the surface and flow around the pile.",
            "For stiff clay under cyclic load, equations A-20 and A-21 are solved for the resistance.",
        ),
        limitations=(
            SCOPE,
            "A p-y curve is an input for the analysis of the whole pile. One point alone does not prove the pile.",
            "The factors of Figures A-6, A-10 and A-11 were read from the drawings, to about 2 to 3 %.",
            "Layered ground, slopes, and large or very rigid piles need corrections that are not included.",
            "For stiff clay with free water under cyclic load the manual finds y_p with the factor for static load; the same is done here.",
        ),
        sources=(gec9("6.3 and Appendix A, equations A-1 to A-44", "Curves, factors and tables."),),
        related=(
            "mechanical/C-6610",
            "mechanical/C-6606",
            "mechanical/C-6607",
            "mechanical/C-6612",
        ),
        formula=_formula,
    )
)
