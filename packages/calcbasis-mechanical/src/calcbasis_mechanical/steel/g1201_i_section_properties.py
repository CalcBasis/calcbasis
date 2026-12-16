"""mechanical/G-1201 — section properties of a doubly symmetric welded I or H section."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1201"
STEEL_DENSITY = 7850.0  # kg/m³

MECHANICS = Source(
    title="Section properties of thin-walled open sections (strength of materials; Vlasov torsion theory)",
    license_status="public_domain",
    note="Area and second moments by subtraction of rectangles; plastic moduli from the equal-area axis; "
    "St Venant constant as the sum of b·t³/3 over the three plates; warping constant of a doubly symmetric "
    "I section, I_w = t_f·b³·h_0²/24.",
)


def properties(h: float, b: float, tf: float, tw: float) -> dict[str, float]:
    hw, h0 = h - 2.0 * tf, h - tf
    area = 2.0 * b * tf + hw * tw
    ix = (b * h**3 - (b - tw) * hw**3) / 12.0
    iy = (2.0 * tf * b**3 + hw * tw**3) / 12.0
    return {
        "area": area,
        "mass_per_length": area * STEEL_DENSITY / 1.0e6,
        "moment_of_inertia_x": ix,
        "moment_of_inertia_y": iy,
        "elastic_modulus_x": ix / (h / 2.0),
        "elastic_modulus_y": iy / (b / 2.0),
        "radius_of_gyration_x": math.sqrt(ix / area),
        "radius_of_gyration_y": math.sqrt(iy / area),
        "plastic_modulus_x": b * tf * h0 + tw * hw**2 / 4.0,
        "plastic_modulus_y": tf * b**2 / 2.0 + hw * tw**2 / 4.0,
        "torsion_constant": (2.0 * b * tf**3 + h0 * tw**3) / 3.0,
        "warping_constant": tf * b**3 * h0**2 / 24.0,
        "web_clear_depth": hw,
        "flange_centre_distance": h0,
    }


def _formula(v, ctx):
    h, b, tf, tw = v["depth"], v["flange_width"], v["flange_thickness"], v["web_thickness"]
    if 2.0 * tf >= h:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the two flanges ({tf:g} mm each) fill the whole depth "
            f"({h:g} mm), so there is no web. No result is returned.",
            hint="depth is the overall depth over both flanges; check it and the flange thickness.",
        )
    if tw > b:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the web ({tw:g} mm) is thicker than the flange is wide "
            f"({b:g} mm). No result is returned.",
            hint="Check that flange_width and web_thickness are not swapped.",
        )
    out = properties(h, b, tf, tw)
    if max(tf / b, tw / out["web_clear_depth"]) > 0.25:
        ctx.warn(
            "stocky_plates",
            "A plate is thicker than a quarter of its width. The torsion and warping constants use thin-wall "
            "formulas and lose accuracy for such stocky plates; the other properties are exact.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Welded I and H section properties",
        version="1.0.0",
        summary=(
            "Geometric properties of a doubly symmetric I or H section built from three plates: area and mass, "
            "second moments of area, elastic and plastic section moduli and radii of gyration about both axes, "
            "the St Venant torsion constant and the warping constant. Use it for welded plate girders and "
            "columns, or as a first estimate for a rolled shape; the root fillets of rolled shapes are not "
            "included, so tabulated values of rolled sections are a few percent larger."
        ),
        keywords=(
            "I section properties",
            "H section",
            "welded plate girder",
            "moment of inertia",
            "second moment of area",
            "section modulus",
            "plastic modulus",
            "radius of gyration",
            "torsion constant",
            "warping constant",
            "工字形截面",
            "H形截面",
            "截面特性",
            "惯性矩",
            "截面模量",
            "塑性截面模量",
            "回转半径",
            "扭转常数",
            "翘曲常数",
        ),
        inputs=(
            Param(
                "depth",
                "Overall depth over both flanges.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_width", "Width of each flange.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "flange_thickness",
                "Thickness of each flange.",
                unit="mm",
                symbol="t_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", hard_min=0.0, hard_min_exclusive=True),
        ),  # fmt: skip
        outputs=(
            Output("area", "Cross-sectional area.", "mm**2", "A"),
            Output("mass_per_length", "Mass per metre at 7850 kg/m³.", "kg/m", "m"),
            Output("moment_of_inertia_x", "Second moment of area about the strong axis.", "mm**4", "I_x"),
            Output("moment_of_inertia_y", "Second moment of area about the weak axis.", "mm**4", "I_y"),
            Output("elastic_modulus_x", "Elastic section modulus, strong axis.", "mm**3", "W_x"),
            Output("elastic_modulus_y", "Elastic section modulus, weak axis.", "mm**3", "W_y"),
            Output("plastic_modulus_x", "Plastic section modulus, strong axis.", "mm**3", "W_pl,x"),
            Output("plastic_modulus_y", "Plastic section modulus, weak axis.", "mm**3", "W_pl,y"),
            Output("radius_of_gyration_x", "Radius of gyration, strong axis.", "mm", "i_x"),
            Output("radius_of_gyration_y", "Radius of gyration, weak axis.", "mm", "i_y"),
            Output("torsion_constant", "St Venant torsion constant.", "mm**4", "I_t"),
            Output("warping_constant", "Warping constant.", "mm**6", "I_w"),
            Output(
                "web_clear_depth", "Depth of the web between the flanges, h − 2·t_f.", "mm", "h_w", intermediate=True
            ),
            Output(
                "flange_centre_distance",
                "Distance between the flange centre lines, h − t_f.",
                "mm",
                "h_0",
                intermediate=True,
            ),
        ),  # fmt: skip
        formulas=(
            "h_w = h − 2·t_f;   h_0 = h − t_f",
            "A = 2·b·t_f + h_w·t_w",
            "I_x = (b·h³ − (b − t_w)·h_w³)/12",
            "I_y = (2·t_f·b³ + h_w·t_w³)/12",
            "W_x = I_x/(h/2);   W_y = I_y/(b/2)",
            "W_pl,x = b·t_f·h_0 + t_w·h_w²/4",
            "W_pl,y = t_f·b²/2 + h_w·t_w²/4",
            "i_x = √(I_x/A);   i_y = √(I_y/A)",
            "I_t = (2·b·t_f³ + h_0·t_w³)/3",
            "I_w = t_f·b³·h_0²/24",
        ),
        assumptions=(
            "Two equal flanges and a centred web, all rectangular plates; welds and root fillets are ignored.",
            "The torsion and warping constants treat the plates as thin.",
        ),
        limitations=(
            "Doubly symmetric sections only: unequal flanges, tapered flanges and channels are not covered.",
            "Gross properties: no deduction for holes and no effective widths for slender plates.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-1202", "mechanical/G-2101", "mechanical/G-2202", "mechanical/G-2302"),
        formula=_formula,
    )
)
