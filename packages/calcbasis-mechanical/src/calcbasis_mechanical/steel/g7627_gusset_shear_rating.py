"""mechanical/G-7627 — load rating of a gusset plate along a shear plane, FHWA guidance of 2009."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7627"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    gross = v["plane_length"] * v["plate_thickness"]
    net = gross - v["holes"] * (v["hole_diameter"] or 0.0) * v["plate_thickness"]
    if net <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the holes take up the whole plane. No result is returned.",
            hint="Check holes and hole_diameter.",
        )
    yielding = 0.95 * 0.58 * v["yield_strength"] * gross * v["shear_reduction"] / 1000.0
    fracture = 0.8 * 0.58 * v["tensile_strength"] * net / 1000.0
    resistance = min(yielding, fracture)
    rest = v["condition_factor"] * v["system_factor"] * resistance - 1.25 * v["dead_load"] - 1.5 * v["wearing_load"]
    if rest < 1.75 * v["live_load"]:
        ctx.warn("inventory", "The inventory rating factor is below 1.")
    return {
        "inventory_rating": rest / (1.75 * v["live_load"]),
        "operating_rating": rest / (1.35 * v["live_load"]),
        "resistance": resistance,
        "yield_resistance": yielding,
        "fracture_resistance": fracture,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Load rating of a gusset plate along a shear plane (FHWA guidance, LRFR)",
        version="1.0.0",
        summary="Inventory and operating rating factors of a truss bridge gusset plate for shear along a horizontal or vertical plane, from yielding of the gross and fracture of the net plane.",
        keywords=(
            "gusset plate shear plane rating",
            "gusset plate horizontal shear truss bridge",
            "shear reduction factor 0.74 gusset",
            "既有桁架桥 节点板 剪切面 评定",
            "节点板 水平剪力 竖向剪力 评定",
        ),
        inputs=(
            Param("plane_length", "Length of the shear plane.", unit="mm", symbol="L_v", **_POS),
            Param("plate_thickness", "Thickness of one gusset plate, less corrosion.", unit="mm", symbol="t", **_POS),
            Param("yield_strength", "Yield strength of the gusset plate.", unit="MPa", symbol="F_y", **_POS),
            Param("tensile_strength", "Tensile strength of the gusset plate.", unit="MPa", symbol="F_u", **_POS),
            Param(
                "holes",
                "Holes on the plane.",
                unit="1",
                symbol="n_h",
                default=0.0,
                default_reason="No holes on the plane.",
                whole=True,
                hard_min=0.0,
                hard_max=300.0,
            ),
            Param("hole_diameter", "Hole diameter to take off.", unit="mm", symbol="d_h", required=False, **_POS),
            Param(
                "shear_reduction",
                "Reduction Ω: 0.74, or 1.0 when the plate is stiff enough to reach the plastic shear force.",
                unit="1",
                symbol="Ω",
                default=0.74,
                default_reason="Value without a more exact analysis.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "dead_load", "Shear from the dead load DC on one gusset plate.", unit="kN", symbol="DC", hard_min=0.0
            ),
            Param(
                "wearing_load",
                "Shear from the wearing surface DW on one gusset plate.",
                unit="kN",
                symbol="DW",
                default=0.0,
                default_reason="No wearing surface.",
                hard_min=0.0,
            ),
            Param(
                "live_load", "Shear from the live load with impact on one gusset plate.", unit="kN", symbol="LL", **_POS
            ),
            Param(
                "condition_factor",
                "Resistance factor for the condition of the bridge.",
                unit="1",
                symbol="φ_c",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "system_factor",
                "Resistance factor for the lack of other load paths.",
                unit="1",
                symbol="φ_s",
                default=0.9,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("inventory_rating", "Inventory rating factor.", "1", "RF_i"),
            Output("operating_rating", "Operating rating factor.", "1", "RF_o"),
            Output("resistance", "Shear resistance, one plate.", "kN", "V_r"),
            Output("yield_resistance", "Shear yielding of the gross plane.", "kN", "V_y", intermediate=True),
            Output("fracture_resistance", "Shear fracture of the net plane.", "kN", "V_u", intermediate=True),
        ),
        formulas=(
            "V_y = 0.95·0.58·F_y·L_v·t·Ω",
            "V_u = 0.8·0.58·F_u·(L_v − n_h·d_h)·t",
            "V_r = min(V_y, V_u)",
            "RF_i = (φ_c·φ_s·V_r − 1.25·DC − 1.5·DW)/(1.75·LL)",
            "RF_o = (φ_c·φ_s·V_r − 1.25·DC − 1.5·DW)/(1.35·LL)",
        ),
        assumptions=(
            "The shear on the plane is the sum of the parts of the member forces along it, for one gusset plate.",
            "Bending of the gusset plate is not checked, as the guidance says.",
        ),
        limitations=(
            "Check each horizontal and vertical plane that a crack or a yield line can follow without cutting a continuous member.",
            "The guidance is from 2009. AASHTO LRFD 2014 uses other factors (mechanical/G-7624).",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "gusset_rating",
                "Part A, 3.2 (page 6) and example 2.3, 2.4 and 4 (pages 25 to 31)",
                "The example gives 999 and 1,592 kip for the vertical plane and rating factors of 1.67 and 2.16.",
            ),
        ),
        related=(
            "mechanical/G-7626",
            "mechanical/G-7624",
        ),
        formula=_formula,
    )
)
