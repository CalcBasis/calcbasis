"""mechanical/G-8402 — section factor A_m/V (A_p/V) and shadow factor k_sh, EN 1993-1-2 4.2.5, tables 4.2 and 4.3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8402"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN = Source(
    title="EN 1993-1-2:2005, Eurocode 3: Design of steel structures, Part 1-2: Structural fire design",
    publisher="CEN",
    license_status="method_cited",
    section="4.2.5.1 (2), (4.26a), (4.26b) and NOTE 1; table 4.2; table 4.3",
    note="Unprotected: A_m/V = perimeter/area (all sides) or surface exposed/area (three sides); box value 2(b + h)/A "
    "(three sides 2h + b). I-sections under nominal fire: k_sh = 0.9[A_m/V]_b/[A_m/V]; other cases k_sh = [A_m/V]_b/"
    "[A_m/V]; convex sections fully embedded in fire k_sh = 1. Protected (table 4.3): contour encasement A_p/V = "
    "steel perimeter/area (three sides: perimeter − b); hollow encasement 2(b + h)/area (three sides: 2h + b)/area. "
    "Method cited; text not reproduced. Checked against the public copy on 2026-12-19.",
)


def i_section(h, b, tw, tf, r):
    """Area (mm²) and perimeter (mm) of a doubly symmetric I section with root radius r (own geometry)."""
    area = 2.0 * b * tf + (h - 2.0 * tf) * tw + (4.0 - math.pi) * r * r
    perimeter = 2.0 * h + 4.0 * b - 2.0 * tw + (2.0 * math.pi - 8.0) * r
    return area, perimeter


def _formula(v, ctx):
    shape, exposure, sides = v["shape"], v["exposure"], v["sides_exposed"]
    if shape == "i_section":
        missing = [n for n in ("height", "width", "web_thickness", "flange_thickness") if v[n] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: an I section needs {', '.join(missing)}. No result is returned.",
                hint="Give h, b, t_w, t_f (and the root radius r if known).",
            )
        h, b, tw, tf, r = v["height"], v["width"], v["web_thickness"], v["flange_thickness"], v["root_radius"]
        if 2.0 * tf >= h or tw >= b:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the plates do not form an I section (2t_f ≥ h or t_w ≥ b). No result is returned.",
                hint="Check h, b, t_w and t_f.",
            )
        if r > min((b - tw) / 2.0, h / 2.0 - tf):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: root radius r = {r:g} mm does not fit between web and flange. No result is returned.",
                hint="r must not exceed (b − t_w)/2 or h/2 − t_f.",
            )
        area, perimeter = i_section(h, b, tw, tf, r)
        box_w, box_h = b, h
    else:
        missing = [n for n in ("width", "wall_thickness") if v[n] is None]
        if shape == "rhs" and v["height"] is None:
            missing.append("height")
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a hollow section needs {', '.join(missing)}. No result is returned.",
                hint="CHS: width = outside diameter D and wall thickness t; RHS: b, h and t.",
            )
        t = v["wall_thickness"]
        if shape == "chs":
            d = v["width"]
            if 2.0 * t >= d:
                raise CalcError("invalid_value", f"{CALC_ID}: 2t ≥ D. No result is returned.", hint="Check D and t.")
            area = math.pi * (d * d - (d - 2.0 * t) ** 2) / 4.0
            perimeter = math.pi * d
            box_w = box_h = d
        else:
            b, h = v["width"], v["height"]
            if 2.0 * t >= min(b, h):
                raise CalcError(
                    "invalid_value", f"{CALC_ID}: 2t ≥ b or h. No result is returned.", hint="Check b, h and t."
                )
            area = b * h - (b - 2.0 * t) * (h - 2.0 * t)
            perimeter = 2.0 * (b + h)
            box_w, box_h = b, h
        if sides == 3:
            ctx.warn(
                "hollow_three_sides", "Three-sided exposure of a hollow section: the top face is taken as covered."
            )
    if sides == 4:
        surface, box = perimeter, 2.0 * (box_w + box_h)
    else:
        surface, box = perimeter - box_w, 2.0 * box_h + box_w
    contour = surface / area * 1000.0
    box_factor = box / area * 1000.0
    out = {"area": area, "perimeter": perimeter, "box_factor": box_factor}
    if exposure == "unprotected":
        out["section_factor"] = contour
        if shape == "i_section":
            out["shadow_factor"] = 0.9 * box_factor / contour
        else:
            out["shadow_factor"] = 1.0 if sides == 4 else box_factor / contour
    elif exposure == "contour_protection":
        out["section_factor"] = contour
    else:
        out["section_factor"] = box_factor
    if out["section_factor"] < 10.0:
        ctx.warn("below_10", "A_m/V is below 10 m⁻¹; (4.25) uses no less than 10 m⁻¹.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Section factor A_m/V, A_p/V and shadow factor k_sh of steel members in fire (EN 1993-1-2 tables 4.2, 4.3)",
        version="1.0.0",
        summary=(
            "Section factor of a steel I section or hollow section for fire heating to EN 1993-1-2 4.2.5: A_m/V for "
            "unprotected members exposed on four or three sides with the box value and the shadow factor k_sh, or "
            "A_p/V for contour or hollow (box) fire protection, from the cross-section dimensions."
        ),
        keywords=(
            "section factor Am/V",
            "Hp/A massivity factor",
            "shadow effect ksh",
            "EN 1993-1-2 table 4.2",
            "box encasement Ap/V",
            "欧标",
            "火灾",
            "截面形状系数",
            "阴影系数",
        ),
        inputs=(
            Param("shape", "i_section, rhs or chs.", kind="choice", choices=("i_section", "rhs", "chs")),
            Param(
                "exposure",
                "unprotected, contour_protection or hollow_protection (board box).",
                kind="choice",
                choices=("unprotected", "contour_protection", "hollow_protection"),
            ),
            Param(
                "sides_exposed",
                "4 = exposed on all sides, 3 = top face against a slab.",
                symbol="n",
                whole=True,
                hard_min=3.0,
                hard_max=4.0,
                default=4.0,
                default_reason="exposed on all four sides",
            ),
            Param("height", "Depth h (I section, RHS).", unit="mm", symbol="h", required=False, **_POS),
            Param(
                "width",
                "Width b (I section, RHS) or outside diameter D (CHS).",
                unit="mm",
                symbol="b",
                required=False,
                **_POS,
            ),
            Param("web_thickness", "Web thickness t_w (I section).", unit="mm", symbol="t_w", required=False, **_POS),
            Param(
                "flange_thickness", "Flange thickness t_f (I section).", unit="mm", symbol="t_f", required=False, **_POS
            ),
            Param(
                "root_radius",
                "Root radius r (rolled I section).",
                unit="mm",
                symbol="r",
                default=0.0,
                default_reason="welded section without fillets",
                hard_min=0.0,
            ),
            Param("wall_thickness", "Wall thickness t (RHS, CHS).", unit="mm", symbol="t", required=False, **_POS),
        ),
        outputs=(
            Output("section_factor", "A_m/V (unprotected) or A_p/V (protected).", "1/m", "A_m/V"),
            Output("shadow_factor", "k_sh (unprotected only).", "1", "k_sh"),
            Output("box_factor", "Box value [A_m/V]_b.", "1/m", "[A_m/V]_b"),
            Output("area", "Steel cross-section area A.", "mm**2", "A", intermediate=True),
            Output("perimeter", "Steel perimeter.", "mm", "P", intermediate=True),
        ),
        formulas=(
            "A_m/V = exposed perimeter/A   (3 sides: P − b)",
            "[A_m/V]_b = 2(b + h)/A   (3 sides: (2h + b)/A)",
            "I section: k_sh = 0.9[A_m/V]_b/[A_m/V]",
            "other: k_sh = [A_m/V]_b/[A_m/V];   convex, all sides: k_sh = 1",
            "contour protection: A_p/V = A_m/V;   hollow protection: A_p/V = [A_m/V]_b",
            "I section: A = 2bt_f + (h − 2t_f)t_w + (4 − π)r²",
            "I section: P = 2h + 4b − 2t_w + (2π − 8)r",
        ),
        assumptions=(
            "I-section area and perimeter include four root fillets of radius r (own geometry); flange tips are square.",
            "RHS corners are taken as square (no corner radii); CHS uses the outside perimeter πD.",
            "k_sh = 0.9[A_m/V]_b/[A_m/V] applies to I sections under nominal fire actions.",
        ),
        limitations=(
            "Angles, channels, flat bars and built-up sections are not covered; use perimeter/area directly.",
            "Hollow encasement clearances c_1, c_2 should not normally exceed h/4 (table 4.3 footnote).",
        ),
        sources=(EN,),
        related=("mechanical/G-8405", "mechanical/G-8408"),
        formula=_formula,
    )
)
