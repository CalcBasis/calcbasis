"""mechanical/G-7133 — shear wall of cold-formed steel studs with steel sheet, effective strip method, AISI S400-20 E2 and S240-20 B5.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import s240, s400

CALC_ID = "mechanical/G-7133"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def strip_ratio(slenderness):
    """ρ of E2.3.1.1.1: share of the greatest strip width that works."""
    if slenderness <= 0.0819:
        return 1.0
    return (1.0 - 0.55 * (slenderness - 0.08) ** 0.12) / slenderness**0.12


def _formula(v, ctx):
    h, w = v["wall_height"] * 1e3, v["wall_length"] * 1e3
    aspect = h / w
    if not 1.0 - 1e-9 <= aspect <= 4.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the height-to-length ratio {aspect:.2f} is not between 1 and 4. No result is returned.",
            hint="For a longer wall take the tabulated strength of AISI S400, or split the wall into panels.",
        )
    angle = math.atan(aspect)
    t, s = v["sheet_thickness"], v["screw_spacing"]
    slenderness = 1.736 * (v["sheet_tensile"] / 310.3) * (v["framing_tensile"] / 310.3)
    slenderness /= (t / 0.457) * (v["framing_thickness"] / 0.457) * (s / 152.4) ** 2 * aspect
    greatest = w / math.sin(angle)
    strip = strip_ratio(slenderness) * greatest
    if v["screw_count"] is not None:
        count = v["screw_count"]
    else:
        count = (
            1
            + math.floor(strip / (2.0 * math.sin(angle)) / s + 1e-9)
            + math.floor(strip / (2.0 * math.cos(angle)) / s + 1e-9)
        )
    seismic = v["load_type"] == "seismic"
    share, phi, omega = (1.33, 0.60, 2.50) if seismic else (1.23, 0.65, 2.00)
    by_screws = share * count * v["screw_strength"] * math.cos(angle) / w * 1e3
    by_yield = share * strip * t * v["sheet_yield"] * math.cos(angle) / w
    unit = min(by_screws, by_yield)
    nominal = unit * v["wall_length"] * min(1.0, 2.0 / aspect)
    available = nominal * phi if v["design_basis"] == "LRFD" else nominal / omega
    if by_yield < by_screws:
        ctx.warn("sheet_yield", "Yielding of the sheet strip governs, not the screws.")
    ctx.warn(
        "compare_table",
        "Compare with the tabulated strength in the standard for the same assembly (S400 table E2.3-1). "
        "The strip method can give more, most of all with close screws.",
    )
    out = {
        "nominal_unit_strength": unit,
        "nominal_strength": nominal,
        "available_strength": available,
        "strip_width": strip,
        "strip_slenderness": slenderness,
        "screws_in_strip": count,
        "strength_by_screws": by_screws,
        "strength_by_yield": by_yield,
    }
    if seismic:
        out["expected_factor"] = min(1.8, 1.1 + max(0.1, (v["finish_strength"] or 0.0) / unit))
        out["expected_strength"] = out["expected_factor"] * nominal
        out["chord_force"] = out["expected_strength"] * aspect
    elif v["shear_force"] is not None:
        out["chord_force"] = v["shear_force"] * aspect
    if v["shear_force"] is not None:
        out["utilisation"] = v["shear_force"] / available
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel shear wall with steel sheet: effective strip method (AISI S400, S240)",
        version="1.0.0",
        summary=(
            "Shear strength of a wall of cold-formed steel studs with thin steel sheet on one face, from the diagonal "
            "tension strip, for seismic, wind and other loads, with the force in the chords and hold-downs."
        ),
        keywords=(
            "cold-formed steel shear wall steel sheet sheathing",
            "effective strip method CFS shear wall",
            "AISI S400 E2 Type I shear wall",
            "light gauge steel shear wall strength hold-down force",
            "冷弯薄壁型钢 剪力墙 钢板 抗剪承载力",
            "轻钢龙骨 剪力墙 有效板带法",
            "AISI S400 薄钢板 剪力墙",
        ),
        inputs=(
            Param(
                "design_basis",
                "LRFD (factored loads) or ASD (service loads). The method is for the USA and Mexico only.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "load_type",
                "Seismic (AISI S400) or wind and other in-plane loads (AISI S240).",
                kind="choice",
                choices=("seismic", "wind_or_other"),
            ),
            Param("wall_height", "Height of the wall.", unit="m", symbol="h", **_POS),
            Param("wall_length", "Length of the wall.", unit="m", symbol="w", hard_min=0.61),
            Param(
                "sheet_thickness",
                "Design thickness of the steel sheet (18 to 33 mil sheet).",
                unit="mm",
                symbol="t",
                hard_min=0.457,
                hard_max=0.89,
            ),
            Param(
                "framing_thickness",
                "Smallest design thickness of studs, track and blocking.",
                unit="mm",
                symbol="t_f",
                hard_min=0.838,
            ),
            Param("sheet_yield", "Yield stress of the sheet.", unit="MPa", symbol="F_y", hard_max=345.0, **_POS),
            Param("sheet_tensile", "Tensile strength of the sheet.", unit="MPa", symbol="F_ush", **_POS),
            Param("framing_tensile", "Tensile strength of the framing.", unit="MPa", symbol="F_uf", **_POS),
            Param(
                "screw_spacing",
                "Spacing of the screws at the panel edges.",
                unit="mm",
                symbol="s",
                hard_min=50.0,
                hard_max=152.4,
            ),
            Param(
                "screw_strength",
                "Nominal shear strength of one sheathing screw (no. 8 or larger), from mechanical/G-7120.",
                unit="kN",
                symbol="P_ns",
                **_POS,
            ),
            Param(
                "screw_count",
                "Number of screws at one end of the strip. Left out: counted from the strip width around the corner.",
                unit="1",
                symbol="n",
                required=False,
                whole=True,
                hard_min=1.0,
            ),
            Param(
                "finish_strength",
                "Mean shear strength of the wall finish, for the expected strength (seismic).",
                unit="kN/m",
                symbol="v_fin",
                required=False,
                hard_min=0.0,
            ),
            Param("shear_force", "Shear force on the wall.", unit="kN", symbol="V", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("available_strength", "Available shear strength of the wall.", "kN", "V_a"),
            Output("utilisation", "Shear force over available strength.", "1", "U"),
            Output("nominal_strength", "Nominal shear strength of the wall.", "kN", "V_n"),
            Output("nominal_unit_strength", "Nominal shear strength per length.", "kN/m", "v_n"),
            Output("expected_strength", "Expected shear strength of the wall (seismic).", "kN", "V_E"),
            Output(
                "chord_force",
                "Force in the end stud and hold-down: at the expected strength (seismic) or at V.",
                "kN",
                "C_E",
            ),
            Output("strip_width", "Effective strip width.", "mm", "w_e", intermediate=True),
            Output("strip_slenderness", "Variable λ of the strip width.", "1", "λ", intermediate=True),
            Output("screws_in_strip", "Screws at one end of the strip.", "1", "n", intermediate=True),
            Output("strength_by_screws", "v_n from the screws.", "kN/m", "v_ns", intermediate=True),
            Output("strength_by_yield", "v_n from yielding of the strip.", "kN/m", "v_ny", intermediate=True),
            Output("expected_factor", "Expected strength factor.", "1", "Ω_E", intermediate=True),
        ),
        formulas=(
            "v_n = k·cos α/w·min(P_n, w_e·t·F_y), α = arctan(h/w), k = 1.33 (seismic) or 1.23",
            "w_e = ρ·w/sin α, ρ = 1 for λ ≤ 0.0819",
            "ρ = (1 − 0.55·(λ − 0.08)^0.12)/λ^0.12",
            "λ = 1.736·α_1·α_2/(β_1·β_2·β_3²·h/w)",
            "α_1 = F_ush/310.3, α_2 = F_uf/310.3, β_1 = t/0.457, β_2 = t_f/0.457, β_3 = s/152.4",
            "P_n = n·P_ns, n = 1 + ⌊w_e/(2·s·sin α)⌋ + ⌊w_e/(2·s·cos α)⌋",
            "V_n = v_n·w·min(1, 2·w/h)",
            "Seismic: V_a = 0.60·V_n (LRFD) or V_n/2.50 (ASD)",
            "Wind and other: V_a = 0.65·V_n (LRFD) or V_n/2.00 (ASD)",
            "Ω_E = (1.1·v_n + v_fin)/v_n ≤ 1.8, v_fin ≥ 0.1·v_n",
            "V_E = Ω_E·V_n, C_E = V_E·h/w (seismic) or V·h/w",
        ),
        assumptions=(
            "Sheet on one face, all edges on framing or blocking. The strip runs from corner to corner.",
            "The standard asks for the strength of the screws at one end of the strip. The count of those screws follows from "
            "geometry: the strip is centred on the corner, and one screw stands in the corner.",
            "The chord force is the overturning moment over the wall length, without gravity load.",
        ),
        limitations=(
            "h/w from 1 to 4, wall at least 610 mm long, screws no. 8 or larger at 50 to 152 mm.",
            "The seismic result can be above the tested values in S400 table E2.3-1: 7 % at 152 mm and 33 % at 51 mm screw spacing for "
            "33 mil sheet on 43 mil studs with no. 8 screws and h/w = 2.",
            "Studs of at least 33 mil, sheet of 18 to 33 mil, F_y of the sheet up to 345 MPa.",
            "Chords, hold-downs, collectors and anchors need their own check at the expected strength. Forces need not be "
            "above those with overstrength in the building code.",
            "Walls with openings (Type II) and sheet on both faces are not covered.",
        ),
        sources=(s400("E2.3.1.1, E2.3.1.1.1, E2.3.2, E2.3.3"), s240("B5.2.2.3.2.1, B5.2.3")),
        related=("mechanical/G-7120", "mechanical/G-7134", "mechanical/G-7135", "mechanical/G-7118"),
        formula=_formula,
    )
)
