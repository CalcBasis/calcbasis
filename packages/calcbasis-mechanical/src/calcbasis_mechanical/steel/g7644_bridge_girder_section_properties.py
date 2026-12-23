"""mechanical/G-7644 — elastic section properties of a composite bridge girder, after the FHWA superstructure manual 6.4.2.3."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7644"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _section(parts, top, bottom):
    """Axis height, inertia and the moduli of parts (area, height, own inertia) at the heights top and bottom."""
    area = sum(a for a, _, _ in parts)
    axis = sum(a * y for a, y, _ in parts) / area
    inertia = sum(own + a * (y - axis) ** 2 for a, y, own in parts)
    return axis, inertia, inertia / (top - axis), inertia / (axis - bottom)


def _formula(v, ctx):
    btf, ttf, d = v["top_flange_width"], v["top_flange_thickness"], v["web_depth"]
    bbf, tbf = v["bottom_flange_width"], v["bottom_flange_thickness"]
    lean = 1.0 if v["web_slope"] is None else sqrt(1.0 + 1.0 / v["web_slope"] ** 2)
    web = v["web_count"] * v["web_thickness"] * d * lean
    height = tbf + d + ttf
    steel = [
        (bbf * tbf, tbf / 2.0, bbf * tbf**3 / 12.0),
        (web, tbf + d / 2.0, web * d**2 / 12.0),
        (btf * ttf, height - ttf / 2.0, btf * ttf**3 / 12.0),
    ]
    width, slab = v["deck_width"], v["deck_thickness"]
    level = height + v["deck_gap"]
    out = {}

    def add(name, parts):
        axis, inertia, top, bottom = _section(parts, height, 0.0)
        out[f"{name}_inertia"] = inertia / 1e4
        # the axis can lie in the deck: then the top flange is on the tension side
        out[f"{name}_top_modulus"] = abs(top) / 1e3
        out[f"{name}_bottom_modulus"] = bottom / 1e3
        out[f"{name}_axis"] = axis
        return axis, inertia

    axis, _ = add("steel", steel)
    out["steel_area"] = sum(a for a, _, _ in steel)
    out["steel_web_compression"] = max(0.0, height - ttf - axis)
    ratio = v["modular_ratio"]
    for name, n in (("long", v["creep_multiple"] * ratio), ("short", ratio)):
        area = width * slab / n
        axis, inertia = add(name, [*steel, (area, level + slab / 2.0, area * slab**2 / 12.0)])
    if axis >= height:
        ctx.warn("axis_in_deck", "The neutral axis lies above the steel. Then part of the deck is in tension.")
    out["deck_modulus"] = inertia * ratio / (level + slab - axis) / 1e3
    out["least_reinforcement"] = 0.01 * width * slab
    if v["bar_area"] is not None:
        if v["bar_height"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the cracked section needs bar_height. No result is returned.",
                hint="Enter the height of the bars above the underside of the deck.",
            )
        axis, _ = add("cracked", [*steel, (v["bar_area"], level + v["bar_height"], 0.0)])
        out["cracked_web_compression"] = max(0.0, axis - tbf)
        if v["bar_area"] < out["least_reinforcement"] * (1.0 - 1e-9):
            ctx.warn(
                "little_reinforcement",
                "The bars are below 1 % of the deck area that AASHTO LRFD asks for over the piers.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Elastic section properties of a composite steel bridge girder: steel, 3n, n and cracked section (AASHTO LRFD)",
        version="1.0.0",
        summary="Moment of inertia, section moduli and neutral axis of a plate or tub girder: bare steel, long-term and short-term composite section with the deck, and steel with the deck bars over a pier.",
        keywords=(
            "composite bridge girder section properties 3n and n",
            "long-term short-term composite section modulus plate girder deck",
            "steel girder plus longitudinal reinforcement negative flexure section properties",
            "transformed section modular ratio bridge girder",
            "钢桥 组合梁 截面特性 3n",
            "组合梁 换算截面 惯性矩 长期 短期",
            "负弯矩区 钢梁加钢筋 截面模量",
        ),
        inputs=(
            Param(
                "top_flange_width",
                "Width of the top flange. Both flanges together in a tub girder.",
                unit="mm",
                symbol="b_t",
                **_POS,
            ),
            Param("top_flange_thickness", "Thickness of the top flange.", unit="mm", symbol="t_t", **_POS),
            Param("web_depth", "Vertical depth of the web.", unit="mm", symbol="D", **_POS),
            Param("web_thickness", "Thickness of one web.", unit="mm", symbol="t_w", **_POS),
            Param("bottom_flange_width", "Width of the bottom flange.", unit="mm", symbol="b_b", **_POS),
            Param("bottom_flange_thickness", "Thickness of the bottom flange.", unit="mm", symbol="t_b", **_POS),
            Param(
                "web_count",
                "Number of webs.",
                unit="1",
                symbol="n_w",
                whole=True,
                hard_min=1,
                hard_max=4,
                default=1,
                default_reason="Plate girder.",
            ),
            Param(
                "web_slope",
                "Slope of inclined webs, vertical for 1 horizontal. Leave out for vertical webs.",
                unit="1",
                symbol="s_w",
                required=False,
                **_POS,
            ),
            Param("deck_width", "Effective width of the deck.", unit="mm", symbol="b_s", **_POS),
            Param("deck_thickness", "Structural thickness of the deck.", unit="mm", symbol="t_s", **_POS),
            Param(
                "deck_gap",
                "Height from the top of the steel to the underside of the deck.",
                unit="mm",
                symbol="g",
                hard_min=0.0,
            ),
            Param("modular_ratio", "Short-term modular ratio.", unit="1", symbol="n", **_POS),
            Param(
                "creep_multiple",
                "Factor on the modular ratio for long-term loads.",
                unit="1",
                symbol="k_c",
                default=3.0,
                default_reason="AASHTO LRFD uses 3n.",
                hard_max=6.0,
                **_POS,
            ),
            Param(
                "bar_area",
                "Area of the deck bars over the effective width.",
                unit="mm^2",
                symbol="A_r",
                required=False,
                **_POS,
            ),
            Param(
                "bar_height",
                "Height of the bars above the underside of the deck.",
                unit="mm",
                symbol="h_r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("steel_inertia", "Moment of inertia, bare steel section.", "cm^4", "I_s"),
            Output(
                "steel_top_modulus", "Section modulus at the top of the steel, bare steel section.", "cm^3", "S_t,s"
            ),
            Output(
                "steel_bottom_modulus",
                "Section modulus at the bottom of the steel, bare steel section.",
                "cm^3",
                "S_b,s",
            ),
            Output(
                "steel_axis",
                "Height of the neutral axis above the bottom of the steel, bare steel section.",
                "mm",
                "y_s",
                intermediate=True,
            ),
            Output("long_inertia", "Moment of inertia, long-term composite section.", "cm^4", "I_3n"),
            Output(
                "long_top_modulus",
                "Section modulus at the top of the steel, long-term composite section.",
                "cm^3",
                "S_t,3n",
            ),
            Output(
                "long_bottom_modulus",
                "Section modulus at the bottom of the steel, long-term composite section.",
                "cm^3",
                "S_b,3n",
            ),
            Output(
                "long_axis",
                "Height of the neutral axis above the bottom of the steel, long-term composite section.",
                "mm",
                "y_3n",
                intermediate=True,
            ),
            Output("short_inertia", "Moment of inertia, short-term composite section.", "cm^4", "I_n"),
            Output(
                "short_top_modulus",
                "Section modulus at the top of the steel, short-term composite section.",
                "cm^3",
                "S_t,n",
            ),
            Output(
                "short_bottom_modulus",
                "Section modulus at the bottom of the steel, short-term composite section.",
                "cm^3",
                "S_b,n",
            ),
            Output(
                "short_axis",
                "Height of the neutral axis above the bottom of the steel, short-term composite section.",
                "mm",
                "y_n",
                intermediate=True,
            ),
            Output("cracked_inertia", "Moment of inertia, steel section with the deck bars.", "cm^4", "I_r"),
            Output(
                "cracked_top_modulus",
                "Section modulus at the top of the steel, steel section with the deck bars.",
                "cm^3",
                "S_t,r",
            ),
            Output(
                "cracked_bottom_modulus",
                "Section modulus at the bottom of the steel, steel section with the deck bars.",
                "cm^3",
                "S_b,r",
            ),
            Output(
                "cracked_axis",
                "Height of the neutral axis above the bottom of the steel, steel section with the deck bars.",
                "mm",
                "y_r",
                intermediate=True,
            ),
            Output(
                "deck_modulus",
                "Section modulus for the stress in the top of the deck concrete, short-term section.",
                "cm^3",
                "S_d",
            ),
            Output(
                "steel_web_compression", "Depth of the web in compression of the bare steel in sagging.", "mm", "D_c"
            ),
            Output(
                "cracked_web_compression",
                "Depth of the web in compression over a pier, steel with bars.",
                "mm",
                "D_c,r",
            ),
            Output("least_reinforcement", "1 % of the deck area over the effective width.", "mm^2", "A_r,min"),
            Output("steel_area", "Area of the steel girder.", "mm^2", "A_s", intermediate=True),
        ),
        formulas=(
            "y = ΣA_i·y_i/ΣA_i, I = Σ[I_oi + A_i·(y_i − y)²]",
            "Deck: A = b_s·t_s/n (short-term) or b_s·t_s/(k_c·n) (long-term)",
            "S_t = I/(h − y), S_b = I/y",
            "S_d = I_n·n/(h + g + t_s − y_n)",
            "Inclined web: A = t_w·D·√(1 + 1/s_w²), I_o = A·D²/12",
            "A_r,min = 0.01·b_s·t_s",
        ),
        assumptions=(
            "Plane sections stay plane and the deck does not slip on the steel.",
            "The haunch counts for height, not for area. Over a pier the deck concrete is cracked.",
        ),
        limitations=(
            "Uneven strips, longitudinal stiffeners and lateral bracing are not included.",
            "Use 3n for permanent loads on the composite section and n for live load. Use n for stresses in the deck concrete.",
            "The 1 % rule applies to the whole deck area. Tapered overhangs add to it.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "6.4.2.3 (pages 6.189 to 6.207)",
                "The positive section gives I = 62,658, 122,232 and 166,612 in⁴. The pier section with bars gives 129,636 in⁴.",
            ),
        ),
        related=(
            "mechanical/G-7188",
            "mechanical/G-7616",
        ),
        formula=_formula,
    )
)
