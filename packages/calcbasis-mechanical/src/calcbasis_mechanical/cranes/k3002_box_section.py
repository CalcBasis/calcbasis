"""mechanical/K-3002 — section properties of a crane box girder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import positive

CALC_ID = "mechanical/K-3002"


def _formula(v, ctx):
    b, hw = v["web_distance"], v["web_height"]
    t1, t2 = v["rail_web"], v["other_web"]
    top_w, top_t, low_w, low_t = v["top_width"], v["top_thickness"], v["bottom_width"], v["bottom_thickness"]
    top_out = v["top_overhang"] if v["top_overhang"] is not None else (top_w - b) / 2.0
    low_out = (low_w - b) / 2.0
    for width, out, name in ((top_w, top_out, "top"), (low_w, low_out, "bottom")):
        if out < t1 / 2.0 - 1e-9 or width - out - b < t2 / 2.0 - 1e-9:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the {name} flange does not cover both webs.",
                hint="Check the flange width, web_distance and top_overhang.",
            )
    height = top_t + hw + low_t
    # area, x from the rail web, y from the top edge, own second moments (vertical bending, side bending)
    parts = [
        (top_w * top_t, top_w / 2.0 - top_out, top_t / 2.0, top_w * top_t**3 / 12.0, top_t * top_w**3 / 12.0),
        (low_w * low_t, low_w / 2.0 - low_out, height - low_t / 2.0, low_w * low_t**3 / 12.0, low_t * low_w**3 / 12.0),
        (hw * t1, 0.0, top_t + hw / 2.0, t1 * hw**3 / 12.0, hw * t1**3 / 12.0),
        (hw * t2, b, top_t + hw / 2.0, t2 * hw**3 / 12.0, hw * t2**3 / 12.0),
    ]
    for row in v["stiffeners"] or ():
        if row["depth"] > height or not -top_out <= row["side"] <= top_w - top_out:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a stiffener lies outside the girder.",
                hint="depth runs from the top edge, side from the middle of the rail web.",
            )
        parts.append((row["area"] * 100.0, row["side"], row["depth"], row["own_inertia"] * 1e4, 0.0))
    area = sum(p[0] for p in parts)
    x0 = sum(p[0] * p[1] for p in parts) / area
    y0 = sum(p[0] * p[2] for p in parts) / area
    ix = sum(p[3] + p[0] * (p[2] - y0) ** 2 for p in parts)
    iy = sum(p[4] + p[0] * (p[1] - x0) ** 2 for p in parts)
    mixed = sum(p[0] * (p[1] - x0) * (p[2] - y0) for p in parts)
    left = x0 + max(top_out, low_out)
    right = max(top_w - top_out, low_w - low_out) - x0
    middle = hw + (top_t + low_t) / 2.0
    cell = b * middle
    torsion = 4.0 * cell**2 / (middle / t1 + middle / t2 + b / top_t + b / low_t)
    result = {
        "area": area / 100.0,
        "center_depth": y0,
        "center_side": x0,
        "inertia_vertical": ix / 1e4,
        "inertia_side": iy / 1e4,
        "modulus_top": ix / y0 / 1e3,
        "modulus_bottom": ix / (height - y0) / 1e3,
        "modulus_rail_side": iy / left / 1e3,
        "modulus_other_side": iy / right / 1e3,
        "mixed_moment": mixed / 1e4,
        "axis_angle": math.degrees(0.5 * math.atan2(-2.0 * mixed, ix - iy)),
        "torsion_constant": torsion / 1e4,
        "enclosed_area": cell / 100.0,
        "mass_per_length": area * 1e-6 * v["density"],
    }
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crane box girder: section properties",
        version="1.0.0",
        summary="Area, center, second moments of area, section moduli and torsion constant of a crane box girder with unequal flanges and webs, an offset rail and longitudinal stiffeners.",
        keywords=(
            "box girder section properties",
            "crane girder second moment of area",
            "unequal flange box girder",
            "offset rail box section modulus",
            "箱形主梁 截面性质",
            "偏轨箱形梁 惯性矩 截面模量",
            "箱形梁 纵向加劲肋 惯性矩",
        ),
        inputs=(
            positive("web_distance", "Distance between the middles of both webs.", "mm", "b"),
            positive("web_height", "Height of the webs between the flanges.", "mm", "h_w"),
            positive("rail_web", "Thickness of the web at the rail.", "mm", "t_1"),
            positive("other_web", "Thickness of the other web.", "mm", "t_2"),
            positive("top_width", "Width of the top flange.", "mm", "B_o"),
            positive("top_thickness", "Thickness of the top flange.", "mm", "t_o"),
            Param(
                "top_overhang",
                "Overhang of the top flange outside the middle of the rail web. Empty: the flange sits in the middle.",
                unit="mm",
                symbol="c_o",
                required=False,
                hard_min=0.0,
            ),
            positive("bottom_width", "Width of the bottom flange. It sits in the middle.", "mm", "B_u"),
            positive("bottom_thickness", "Thickness of the bottom flange.", "mm", "t_u"),
            Param(
                "stiffeners",
                "Longitudinal stiffeners and the rail, if it is welded on over its whole length.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=20,
                fields=(
                    Param(
                        "area",
                        "Area of one stiffener.",
                        unit="cm**2",
                        symbol="A_s",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "depth", "Its center below the top edge. Negative for a rail on top.", unit="mm", symbol="y_s"
                    ),
                    Param(
                        "side",
                        "Its center from the middle of the rail web, toward the other web.",
                        unit="mm",
                        symbol="x_s",
                    ),
                    Param(
                        "own_inertia",
                        "Its own second moment of area for vertical bending, or zero.",
                        unit="cm**4",
                        symbol="I_s",
                        hard_min=0.0,
                    ),
                ),
            ),
            positive(
                "density",
                "Density of the steel.",
                "kg/m**3",
                "ρ",
                required=False,
                default=7850.0,
                default_reason="steel",
            ),
        ),
        outputs=(
            Output("area", "Area.", "cm**2", "A"),
            Output("center_depth", "Center below the top edge of the top flange.", "mm", "y_c"),
            Output("center_side", "Center from the middle of the rail web.", "mm", "x_c"),
            Output("inertia_vertical", "Second moment of area for vertical bending.", "cm**4", "I_x"),
            Output("inertia_side", "Second moment of area for sideways bending.", "cm**4", "I_y"),
            Output("modulus_top", "Section modulus at the top edge of the flange.", "cm**3", "W_o"),
            Output("modulus_bottom", "Section modulus at the bottom edge.", "cm**3", "W_u"),
            Output("modulus_rail_side", "Section modulus for sideways bending, edge at the rail side.", "cm**3", "W_1"),
            Output("modulus_other_side", "The same for the other edge.", "cm**3", "W_2"),
            Output("mixed_moment", "Product moment of area.", "cm**4", "I_xy"),
            Output("axis_angle", "Angle of the main axes. Small: the axes can count as upright.", "deg", "α"),
            Output("torsion_constant", "Torsion constant.", "cm**4", "I_t"),
            Output("enclosed_area", "Area enclosed by the mid-lines of the plates.", "cm**2", "A_0"),
            Output("mass_per_length", "Mass per length.", "kg/m", "m"),
        ),
        formulas=(
            "A = Σ A_i, y_c = Σ A_i·y_i/A, x_c = Σ A_i·x_i/A",
            "I_x = Σ [I_xi + A_i·(y_i − y_c)²], I_y = Σ [I_yi + A_i·(x_i − x_c)²]",
            "W_o = I_x/y_c, W_u = I_x/(H − y_c), W_1 = I_y/e_1, W_2 = I_y/e_2",
            "I_xy = Σ A_i·(x_i − x_c)·(y_i − y_c), tan 2α = −2·I_xy/(I_x − I_y)",
            "h_m = h_w + (t_o + t_u)/2, I_t = 4·(b·h_m)²/(h_m/t_1 + h_m/t_2 + b/t_o + b/t_u)",
            "m = ρ·A",
        ),
        assumptions=(
            "The whole section carries. Plates that may buckle need stiffeners or an effective width.",
            "Stiffeners run over the whole length. Short ones only stiffen the plates and are left out.",
        ),
        limitations=(
            "Diaphragms, short stiffeners and welds are not in the mass.",
            "When the main axes lean by more than a few degrees, bend the girder about them.",
        ),
        sources=(
            Source(
                title="Section properties of a composed section",
                license_status="own_derivation",
                note="Sum over rectangles with their distance from the common center, derived for this page.",
            ),
        ),
        related=(
            "mechanical/K-3004",
            "mechanical/K-3007",
            "mechanical/K-3011",
            "mechanical/K-2309",
            "mechanical/K-2501",
        ),
        formula=_formula,
    )
)
