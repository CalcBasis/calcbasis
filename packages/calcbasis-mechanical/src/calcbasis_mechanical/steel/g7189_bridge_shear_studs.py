"""mechanical/G-7189 — shear studs of a composite bridge girder, AASHTO LRFD 6.10.10."""

from __future__ import annotations

from math import ceil, hypot, pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7189"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    diameter, height, row = v["stud_diameter"], v["stud_height"], v["studs_per_row"]
    if height / diameter < 4.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the stud height is below four diameters. No result is returned.",
            hint="Use a longer stud.",
        )
    shear, radial = v["shear_range"], v["radial_range"]
    fatigue = 5.5 * 6.894757293168361 * diameter**2 / 1000.0
    flow = hypot(shear * v["deck_first_moment"] / v["inertia"] / 10.0, radial)
    if flow == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the fatigue shear range is zero. No result is returned.",
            hint="Enter the range of vertical shear from the fatigue truck.",
        )
    fatigue_pitch = row * fatigue / flow
    area = pi * diameter**2 / 4.0
    concrete = 0.5 * area * sqrt(v["concrete_strength"] * v["concrete_modulus"]) / 1000.0
    steel = area * v["stud_strength"] / 1000.0
    qr = v["connector_factor"] * min(concrete, steel)
    deck = v["effective_width"] * v["slab_thickness"] * v["concrete_strength"] / 1000.0
    force = min(0.85 * deck, v["steel_force"])
    negative = 0.0
    if v["region"] == "to_pier":
        negative = min(0.45 * deck, v["pier_steel_force"] or v["steel_force"])
    total = hypot(force + negative, v["radial_force"])
    rows = ceil(total / qr / row - 1e-9)
    strength_pitch = v["region_length"] * 1000.0 / max(rows - 1, 1)
    minimum, maximum = 6.0 * diameter, 609.6
    pitch = min(fatigue_pitch, strength_pitch, maximum)
    if pitch < minimum:
        ctx.warn("too_close", "The pitch is below six diameters: use more studs in a row or larger studs.")
    return {
        "design_pitch": pitch,
        "fatigue_pitch": fatigue_pitch,
        "strength_pitch": strength_pitch,
        "stud_count": total / qr,
        "row_count": rows,
        "stud_resistance": qr,
        "fatigue_resistance": fatigue,
        "fatigue_shear_flow": flow,
        "shear_force": total,
        "minimum_pitch": minimum,
        "maximum_pitch": maximum,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear studs of a composite bridge girder: fatigue pitch and strength (AASHTO LRFD)",
        version="1.0.0",
        summary="Pitch of the shear studs on a composite steel bridge girder for unlimited fatigue life, and the number of studs for the strength limit state between the largest positive moment and a support.",
        keywords=(
            "AASHTO 6.10.10 shear connector pitch",
            "bridge girder shear stud fatigue",
            "stud shear connector spacing composite bridge",
            "number of shear studs strength limit state bridge",
            "horizontal fatigue shear range VQ/I",
            "桥梁组合梁 栓钉 间距 疲劳 AASHTO",
            "剪力钉 数量 组合梁桥",
            "剪力连接件 疲劳 桥梁",
        ),
        inputs=(
            Param("stud_diameter", "Diameter of the stud.", unit="mm", symbol="d", **_POS),
            Param("stud_height", "Height of the stud.", unit="mm", symbol="h", **_POS),
            Param(
                "studs_per_row",
                "Studs in one row across the flange.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1.0,
                hard_max=20.0,
            ),
            Param(
                "shear_range",
                "Range of vertical shear from the fatigue truck, with the Fatigue I load factor.",
                unit="kN",
                symbol="V_f",
                hard_min=0.0,
            ),
            Param(
                "deck_first_moment",
                "First moment of the transformed deck about the neutral axis of the short-term section.",
                unit="cm^3",
                symbol="Q",
                **_POS,
            ),
            Param("inertia", "Moment of inertia of the short-term composite section.", unit="cm^4", symbol="I", **_POS),
            Param(
                "radial_range",
                "Radial fatigue shear range per length.",
                unit="kN/mm",
                symbol="F_fat",
                default=0.0,
                default_reason="Straight girder with a skew of at most 20 degrees.",
                hard_min=0.0,
            ),
            Param(
                "region",
                "to_end: from the largest positive moment to an end support. to_pier: to an inner support.",
                kind="choice",
                choices=("to_end", "to_pier"),
            ),
            Param("region_length", "Length of that region.", unit="m", symbol="L", **_POS),
            Param("effective_width", "Effective width of the deck.", unit="mm", symbol="b_s", **_POS),
            Param("slab_thickness", "Thickness of the deck.", unit="mm", symbol="t_s", **_POS),
            Param("concrete_strength", "Compressive strength of the deck concrete.", unit="MPa", symbol="f'_c", **_POS),
            Param("concrete_modulus", "Modulus of elasticity of the deck concrete.", unit="MPa", symbol="E_c", **_POS),
            Param(
                "steel_force",
                "Yield force of the steel section at the largest positive moment, ΣF_y·A.",
                unit="kN",
                symbol="P_2p",
                **_POS,
            ),
            Param(
                "pier_steel_force",
                "Yield force of the steel section at the inner support. Left out: as in the span.",
                unit="kN",
                symbol="P_1n",
                required=False,
                **_POS,
            ),
            Param(
                "radial_force",
                "Total radial force of the deck in the region.",
                unit="kN",
                symbol="F",
                default=0.0,
                default_reason="Straight girder.",
                hard_min=0.0,
            ),
            Param(
                "stud_strength",
                "Tensile strength of the stud.",
                unit="MPa",
                symbol="F_u",
                default=413.7,
                default_reason="60 ksi, the value in the example.",
                **_POS,
            ),
            Param(
                "connector_factor",
                "Resistance factor for shear connectors.",
                unit="1",
                symbol="φ_sc",
                default=0.85,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("design_pitch", "Largest allowed pitch of the rows.", "mm", "p"),
            Output("fatigue_pitch", "Pitch for fatigue.", "mm", "p_f"),
            Output("strength_pitch", "Pitch for strength, evenly spaced.", "mm", "p_s"),
            Output("stud_count", "Studs needed for strength.", "1", "N"),
            Output("row_count", "Rows needed for strength.", "1", "n_r"),
            Output("stud_resistance", "Design shear resistance of one stud.", "kN", "Q_r"),
            Output("fatigue_resistance", "Fatigue resistance of one stud.", "kN", "Z_r", intermediate=True),
            Output("fatigue_shear_flow", "Fatigue shear range per length.", "kN/mm", "V_sr", intermediate=True),
            Output("shear_force", "Total shear force in the region.", "kN", "P", intermediate=True),
            Output("minimum_pitch", "Smallest allowed pitch.", "mm", "p_min", intermediate=True),
            Output("maximum_pitch", "Largest allowed pitch by detailing.", "mm", "p_max", intermediate=True),
        ),
        formulas=(
            "Z_r = 5.5·d² (kip, inches) = 37.92 MPa·d²",
            "V_sr = √((V_f·Q/I)² + F_fat²), p_f = n·Z_r/V_sr",
            "Q_r = φ_sc·0.5·A_sc·√(f'_c·E_c) ≤ φ_sc·A_sc·F_u, A_sc = π·d²/4",
            "P_p = min(0.85·f'_c·b_s·t_s, P_2p)",
            "P_n = min(0.45·f'_c·b_s·t_s, P_1n) for to_pier, 0 for to_end",
            "P = √((P_p + P_n)² + F²), N = P/Q_r",
            "n_r = N/n rounded up, p_s = L/(n_r − 1)",
            "p = min(p_f, p_s, 610 mm) ≥ 6·d",
        ),
        assumptions=(
            "Infinite fatigue life (Fatigue I): for 960 trucks a day or more in one lane.",
            "The girder is composite over its full length.",
            "Studs with h/d of at least 4 in normal-weight concrete.",
        ),
        limitations=(
            "Finite fatigue life for light traffic is not covered.",
            "Cover, penetration and transverse spacing of the studs are to be checked on the drawing.",
            "Welding of the studs lowers the fatigue class of the flange. That is not checked here.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("i_girder", "10.4 (AASHTO LRFD 6.10.10)"),),
        related=(
            "mechanical/G-7188",
            "mechanical/G-7506",
        ),
        formula=_formula,
    )
)
