"""mechanical/G-1320 — mass of steel plate, ribbed plate, perforated plate and bar grating."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1320"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
TYPES = ("flat", "ribbed", "perforated", "grating")
NEEDS = {
    "flat": ("thickness",),
    "ribbed": ("thickness", "pattern_mass"),
    "perforated": ("thickness", "open_area"),
    "grating": ("bar_depth", "bar_thickness", "bar_pitch", "cross_bar_area", "cross_bar_pitch"),
}

MASS = Source(
    title="Mass from volume and density, own derivation",
    license_status="own_derivation",
    note="Plate: density times thickness. Grating: volume of the bearing bars and cross bars per unit of area, plus the "
    "banding bars of a panel.",
)
EN_1991 = Source(
    title="EN 1991-1-1:2002, Eurocode 1: Actions on structures, part 1-1",
    publisher="CEN",
    license_status="method_cited",
    section="Annex A, table A.4",
    note="Steel weighs 77.0 to 78.5 kN/m³; 7850 kg/m³ is the usual value within this range. Method cited; text not "
    "reproduced.",
)


def _formula(v, ctx):
    kind = v["plate_type"]
    missing = [name for name in NEEDS[kind] if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a {kind} plate needs {', '.join(missing)}. No result is returned.",
            hint="Give the listed inputs, or choose another plate_type.",
        )
    rho = v["density"]
    open_ratio = 0.0
    band = 0.0
    if kind == "grating":
        d, t, s = v["bar_depth"], v["bar_thickness"], v["bar_pitch"]
        if t >= s:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bearing bars are as thick as their pitch. No result is returned.",
                hint="bar_pitch is the distance between the centres of the bars.",
            )
        per_area = rho * (d * t / s + v["cross_bar_area"] / v["cross_bar_pitch"]) / 1e3
        open_ratio = 1.0 - t / s
        if v["banded"] == "yes" and v["width"] is not None:
            band = 2.0 * rho * d * t * v["width"] / 1e9
    else:
        per_area = rho * v["thickness"] / 1e3
        if kind == "ribbed":
            per_area += v["pattern_mass"]
        elif kind == "perforated":
            open_ratio = v["open_area"]
            per_area *= 1.0 - open_ratio
    out = {"mass_per_area": per_area, "weight_per_area": per_area * 9.80665 / 1e3, "open_ratio": open_ratio}
    if v["length"] is not None and v["width"] is not None:
        area = v["length"] * v["width"] / 1e6
        piece = per_area * area + band
        out |= {"piece_area": area, "piece_mass": piece, "total_mass": piece * v["count"]}
        if piece > 25.0:
            ctx.warn("lifting_aid", "One piece is heavier than 25 kg. Plan a lifting aid.")
    elif v["length"] is not None or v["width"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the mass of a piece needs both length and width. No result is returned.",
            hint="Give both, or neither for the mass per square metre only.",
        )
    return out


def _mm(name, text, symbol):
    return Param(name, text, unit="mm", symbol=symbol, required=False, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Mass of steel plate, chequered plate, perforated plate and bar grating",
        version="1.0.0",
        summary=(
            "Mass per square metre and per piece of a flat, ribbed (chequered) or perforated steel plate or of a bar "
            "grating, from its dimensions."
        ),
        keywords=(
            "steel plate weight calculator",
            "chequered plate weight",
            "checker plate mass per square metre",
            "perforated sheet weight",
            "steel grating weight",
            "钢板 理论重量",
            "花纹板 重量",
            "钢格栅板 重量",
            "冲孔板 重量",
        ),
        inputs=(
            Param(
                "plate_type",
                "flat, ribbed (chequered or tear plate), perforated, or grating (bearing bars with cross bars).",
                kind="choice",
                choices=TYPES,
            ),
            _mm("thickness", "Plate thickness; for a ribbed plate the base thickness without the pattern.", "t"),
            Param(
                "pattern_mass",
                "Mass of the raised pattern of a ribbed plate, from the product table: listed mass less 7.85 kg/m² per mm of "
                "base thickness.",
                unit="kg/m^2",
                symbol="m_p",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "open_area",
                "Open share of a perforated plate, holes over total area.",
                unit="1",
                symbol="φ_o",
                required=False,
                hard_min=0.0,
                hard_max=0.95,
            ),
            _mm("bar_depth", "Depth of a bearing bar of the grating.", "d_b"),
            _mm("bar_thickness", "Thickness of a bearing bar.", "t_b"),
            _mm("bar_pitch", "Pitch of the bearing bars, centre to centre.", "s_b"),
            Param(
                "cross_bar_area",
                "Section area of a cross bar.",
                unit="mm^2",
                symbol="A_c",
                required=False,
                hard_min=0.0,
            ),
            _mm("cross_bar_pitch", "Pitch of the cross bars, centre to centre.", "s_c"),
            _mm("length", "Length of a piece; for a grating along the bearing bars.", "L"),
            _mm("width", "Width of a piece.", "B"),
            Param(
                "count",
                "Number of pieces.",
                symbol="n",
                whole=True,
                default=1,
                default_reason="One piece.",
                hard_min=1,
            ),
            Param(
                "banded",
                "yes if both ends of a grating panel are closed with a bar like the bearing bars.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="Banding is counted only when you ask for it.",
            ),
            Param(
                "density",
                "Density of the material.",
                unit="kg/m^3",
                symbol="ρ",
                default=7850.0,
                default_reason="Structural steel.",
                **_POS,
            ),
        ),
        outputs=(
            Output("mass_per_area", "Mass per square metre.", "kg/m^2", "m_A"),
            Output("weight_per_area", "Dead load per square metre.", "kN/m^2", "g_A"),
            Output("piece_area", "Area of one piece.", "m^2", "A"),
            Output("piece_mass", "Mass of one piece.", "kg", "m_1"),
            Output("total_mass", "Mass of all pieces.", "kg", "m_n"),
            Output(
                "open_ratio", "Open share of the area seen from above; cross bars not counted.", "1", intermediate=True
            ),
        ),
        formulas=(
            "m_A = ρ·t (flat), ρ·t + m_p (ribbed), ρ·t·(1 − φ_o) (perforated)",
            "m_A = ρ·(d_b·t_b/s_b + A_c/s_c) (grating)",
            "m_1 = m_A·L·B + 2·ρ·d_b·t_b·B (second term only for a banded grating)",
            "m_n = n·m_1",
        ),
        assumptions=(
            "Nominal dimensions. Rolling tolerance, zinc and paint are not included.",
            "The outer bearing bar of a grating panel counts with half a pitch on each side.",
        ),
        limitations=(
            "The mass of the raised pattern depends on the product, so it is an input.",
            "Cross bars that are pressed into notches of the bearing bars are counted in full, which is slightly high.",
        ),
        sources=(MASS, EN_1991),
        related=("mechanical/G-9201", "mechanical/G-9202", "mechanical/G-9601", "mechanical/G-8603"),
        formula=_formula,
    )
)
