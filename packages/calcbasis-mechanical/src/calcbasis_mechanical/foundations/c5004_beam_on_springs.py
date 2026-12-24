"""mechanical/C-5004 — Beam of finite length on elastic ground with several loads (Winkler)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._gb import positive
from ._raft import SPRINGS, SpringBeam, on_the_beam

CALC_ID = "mechanical/C-5004"
SCOPE = "Theory of the beam on independent springs, without a code. The springs also pull where the beam lifts."
PLACE = {"unit": "m", "hard_min": 0.0}


def _peak(f, breaks, cell):
    """Largest value of f(x, right) on the beam and its place. breaks are the ends and all places with loads."""
    best = max(((f(x, right), x) for x in breaks for right in (False, True)), key=lambda t: t[0])
    for a, b in zip(breaks, breaks[1:], strict=False):
        n = max(4, math.ceil((b - a) / cell))
        xs = [a + (b - a) * i / n for i in range(n + 1)]
        ys = [f(x, i < n) for i, x in enumerate(xs)]
        i = max(range(n + 1), key=ys.__getitem__)
        low, high = xs[max(i - 1, 0)], xs[min(i + 1, n)]
        for _ in range(60):
            third = (high - low) / 3.0
            if f(low + third, True) < f(high - third, True):
                low += third
            else:
                high -= third
        x = (low + high) / 2.0
        inside = (f(x, True), x) if a < x < b else (ys[i], xs[i])
        best = max(best, inside, (ys[i], xs[i]), key=lambda t: t[0])
    return best


def _formula(v, ctx):
    length, width = v["length"], v["width"]
    points = [(r["position"], r["load"], r["moment"]) for r in v["columns"] or ()]
    strips = [(r["start"], r["end"], r["line_load"]) for r in v["line_loads"] or ()]
    if not points and not strips:
        raise CalcError("missing_input", f"{CALC_ID}: the beam has no load.", hint="Give columns, line_loads or both.")
    for x, _, _ in points:
        on_the_beam(x, length, "a column", CALC_ID)
    for a, b, _ in strips:
        on_the_beam(b, length, "the end of a line load", CALC_ID)
        if not a < b:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a line load must end to the right of its start.",
                hint="Give start below end.",
            )
    on_the_beam(v["place"] or 0.0, length, "place", CALC_ID)
    if (v["thickness"] is None) == (v["moment_of_inertia"] is None):
        raise CalcError(
            "missing_input" if v["thickness"] is None else "invalid_value",
            f"{CALC_ID}: give either thickness or moment_of_inertia.",
            hint="thickness stands for a rectangular section of the given width.",
        )
    if v["thickness"] is not None:
        inertia = width * (v["thickness"] / 1000.0) ** 3 / 12.0
    else:
        inertia = v["moment_of_inertia"] / 1e12
    soil = v["subgrade_modulus"] * 1000.0  # kN/m3
    beam = SpringBeam(length, v["concrete_modulus"] * 1000.0 * inertia, soil * width, points, strips)
    size = beam.lam * length
    if not 0.05 <= size <= 200.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: λ·L is {size:.3g}, outside 0.05 to 200.",
            hint="Check the units of the moduli and of the section.",
        )
    sizes = beam.factors()
    breaks = sorted({0.0, length, *(p[0] for p in points), *(x for s in strips for x in s[:2])})
    cell = min(0.2 / beam.lam, length / 20.0)

    def pick(i, sign=1.0):
        return lambda x, right: sign * beam.state(x, sizes, right and x < length)[i]

    down, down_at = _peak(pick(0), breaks, cell)
    up, up_at = _peak(pick(0, -1.0), breaks, cell)
    sag, sag_at = _peak(pick(1), breaks, cell)
    hog, hog_at = _peak(pick(1, -1.0), breaks, cell)
    shear, shear_at = max(_peak(pick(2), breaks, cell), _peak(pick(2, -1.0), breaks, cell), key=lambda t: t[0])
    if up > 1e-9 * abs(down):
        ctx.warn(
            "beam_lifts",
            f"The beam lifts by up to {up * 1000.0:.3g} mm at {up_at:.4g} m. Real soil cannot pull, so the results are not right there. Add load or make the beam stiffer or shorter.",
        )
    result = {
        "max_moment": max(sag, 0.0),
        "max_moment_place": sag_at,
        "min_moment": min(-hog, 0.0),
        "min_moment_place": hog_at,
        "max_shear": shear,
        "max_shear_place": shear_at,
        "max_settlement": down * 1000.0,
        "max_settlement_place": down_at,
        "min_settlement": -up * 1000.0,
        "max_pressure": soil * down,
        "characteristic_length": 1.0 / beam.lam,
        "relative_length": size,
    }
    if v["place"] is not None:
        y, moment, force = beam.state(v["place"], sizes, v["place"] < length)
        result.update(settlement=y * 1000.0, pressure=soil * y, moment=moment, shear=force)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam of finite length on elastic ground with several loads (Winkler)",
        version="1.0.0",
        summary="Settlement, soil pressure, bending moment and shear of a strip footing beam with two free ends on elastic ground, for any number of column loads, moments and line loads, by the exact solution of the beam on springs.",
        keywords=(
            "beam on elastic foundation",
            "Winkler foundation",
            "finite beam",
            "strip footing",
            "grade beam",
            "Hetenyi",
            "combined footing",
            "弹性地基梁",
            "文克勒地基梁",
            "有限长梁",
            "柱下条形基础",
            "基床系数法",
            "地基梁内力",
        ),
        inputs=(
            positive("length", "Length of the beam.", "m", "L"),
            positive("width", "Width of the base.", "m", "b"),
            positive("subgrade_modulus", "Modulus of subgrade reaction of the soil for this width.", "MPa/m", "k_s"),
            positive("concrete_modulus", "Elastic modulus of the beam.", "MPa", "E"),
            positive("thickness", "Height of a beam with a rectangular section of the given width.", "mm", "h", False),
            positive(
                "moment_of_inertia", "Second moment of area of the section, in place of thickness.", "mm**4", "I", False
            ),
            Param(
                "columns",
                "Column loads on the beam.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=20,
                fields=(
                    Param("position", "Distance of the column from the left end.", symbol="x_i", **PLACE),
                    Param("load", "Load of the column; negative when it pulls up.", unit="kN", symbol="N_i"),
                    Param(
                        "moment",
                        "Moment of the column. Positive when it presses the right side down.",
                        unit="kN*m",
                        symbol="M_i",
                        default=0.0,
                        default_reason="the column brings no moment",
                    ),
                ),
            ),
            Param(
                "line_loads",
                "Even line loads from walls.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=10,
                fields=(
                    Param("start", "Distance of its start from the left end.", symbol="a_j", **PLACE),
                    Param("end", "Distance of its end from the left end.", symbol="b_j", **PLACE),
                    Param("line_load", "Load per metre.", unit="kN/m", symbol="w_j"),
                ),
            ),
            Param(
                "place", "Distance from the left end at which you want all values.", symbol="x", required=False, **PLACE
            ),
        ),
        outputs=(
            Output("max_moment", "Largest moment with pull at the bottom.", "kN*m", "M_max"),
            Output("max_moment_place", "Its distance from the left end.", "m", "x_1"),
            Output("min_moment", "Largest moment with pull at the top, as a negative number.", "kN*m", "M_min"),
            Output("min_moment_place", "Its distance from the left end.", "m", "x_2"),
            Output("max_shear", "Largest shear force, without its sign.", "kN", "V_max"),
            Output("max_shear_place", "Its distance from the left end.", "m", "x_3"),
            Output("max_settlement", "Largest settlement.", "mm", "y_max"),
            Output("max_settlement_place", "Its distance from the left end.", "m", "x_4"),
            Output("min_settlement", "Smallest settlement. Negative where the beam lifts.", "mm", "y_min"),
            Output("max_pressure", "Largest soil pressure.", "kPa", "p_max"),
            Output("characteristic_length", "Length 1/λ that tells how far a load reaches.", "m", "L_e"),
            Output("relative_length", "Length of the beam over this length.", "1", "λ·L"),
            Output("settlement", "Settlement at the place x.", "mm", "y"),
            Output("pressure", "Soil pressure at the place x.", "kPa", "p"),
            Output("moment", "Bending moment at the place x.", "kN*m", "M"),
            Output("shear", "Shear force at the place x, just right of a load that stands there.", "kN", "V"),
        ),
        formulas=(
            "λ = (k_s·b/(4·E·I))^(1/4), L_e = 1/λ, I = b·h³/12",
            "E·I·y'''' + k_s·b·y = w(x)",
            "endless beam, load: y = N_i·λ/(2·k_s·b)·e^(−u)·(cos u + sin u), u = λ·|x − x_i|",
            "endless beam, moment: y = ±M_i·λ²/(k_s·b)·e^(−u)·sin u",
            "endless beam, line load: y = w_j·(2 − e^(−u_a)·cos u_a − e^(−u_b)·cos u_b)/(2·k_s·b)",
            "ends: + C_1·e^(−λ·x)·cos(λ·x) + C_2·e^(−λ·x)·sin(λ·x), the same from the right end",
            "C_1 to C_4 make M = V = 0 at x = 0 and x = L",
            "M = −E·I·y'', V = −E·I·y''', p = k_s·y",
        ),
        assumptions=(
            SPRINGS,
            "The beam has one section all along and keeps its elastic stiffness. Shear deformation is left out.",
            "The weight of the beam and an even soil load press it down evenly and cause no moment. Leave them out for the moments.",
        ),
        limitations=(
            SCOPE,
            "Ordinary bars and cracks lower the stiffness of the beam; try a lower modulus too.",
            "For a very long beam with one load mechanical/G-3610 is shorter.",
            "The answer depends on k_s. Try a low and a high value.",
        ),
        sources=(
            Source(
                title="Theory of the beam on independent springs (E. Winkler 1867; M. Hetényi, Beams on Elastic Foundation, 1946)",
                license_status="public_domain",
                note="Solved here from the differential equation: endless beam plus four fading terms that free both ends. Checked against a finite element model.",
            ),
        ),
        related=(
            "mechanical/G-3610",
            "mechanical/C-4404",
            "mechanical/C-5001",
            "mechanical/C-5003",
            "mechanical/C-5007",
        ),
        formula=_formula,
    )
)
