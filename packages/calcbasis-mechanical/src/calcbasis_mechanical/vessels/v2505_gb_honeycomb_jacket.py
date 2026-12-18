"""mechanical/V-2505 — stay-tube (honeycomb) jacket: inner shell and jacket plate thickness (GB/T 150.3 annex G)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2505"
STAY_CONSTANT = 2.2
PRESSURE_LIMIT = 1.6
PITCH_DIAMETERS = 15.0
THICK_PLATE = 19.0
THICK_PLATE_PITCH = 500.0
STAY_PLATE_LIMIT = 12.0
RATIO_MIN, RATIO_MAX = 0.8, 1.25
TOL = 1e-9

GB1503_G = Source(
    title="GB/T 150.3-2024, Pressure vessels, Part 3: Design, annex G clause G.5 (stay-tube jackets) and "
    "clause 7.12 (stayed structures)",
    publisher="SAC (Standardization Administration of China)",
    license_status="method_cited",
    note="Read from the standard: clauses G.5.1 to G.5.3 with formulas (G.3) and (G.4), and clause 7.12.3 with "
    "formula (7-58) and the constant 2.2 of table 7-13 for stay tubes welded to the jacket. The verification "
    "cases are separate arithmetic on these formulas; no published worked example was found to compare with. "
    "ASME VIII-1 appendix 17 (dimpled and embossed assemblies) and HG/T 20582 were not read and are not "
    "covered. The standard's text is not reproduced here.",
)


def inner_shell_constant(tube_diameter: float, pitch: float) -> float:
    """K_1 of formula (G.4)."""
    ratio = tube_diameter / pitch
    return math.pi / 2.0 * (1.0 + 1.3 * (1.8 + 2.3 * ratio) / math.log(1.0 / ratio))


def _formula(v, ctx):
    lc, la, ld = v["circumferential_pitch"], v["axial_pitch"], v["diagonal_pitch"]
    d_o, d_i = v["tube_outside_diameter"], v["inner_diameter"]
    p2, p1 = v["jacket_pressure"], v["inner_pressure"]
    s_i, s_j = v["allowable_stress_inner"], v["allowable_stress_jacket"]
    pitch = max(lc, la, ld if ld is not None else 0.0)
    if pitch <= d_o * (1.0 + TOL):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the pitch {pitch:g} mm is not larger than the stay "
            f"tube diameter {d_o:g} mm.",
            hint="Check the pitch and the tube diameter.",
        )
    k1 = inner_shell_constant(d_o, pitch)
    t_inner = pitch * math.sqrt(p2 / (s_i * k1) + (p1 * d_i / (2.0 * s_i * pitch)) ** 2)
    t_jacket = pitch * math.sqrt(p2 / (s_j * STAY_CONSTANT))
    ratio = lc / la
    out = {
        "inner_shell_thickness": t_inner,
        "jacket_plate_thickness": t_jacket,
        "calculation_pitch": pitch,
        "inner_shell_constant": k1,
        "pitch_ratio": ratio,
        "pitch_to_diameter": pitch / d_o,
    }
    if pitch > PITCH_DIAMETERS * d_o * (1.0 + TOL):
        ctx.warn(
            "pitch_above_limit",
            f"The pitch {pitch:g} mm is above {PITCH_DIAMETERS:g} tube diameters ({PITCH_DIAMETERS * d_o:g} mm).",
        )
    if ratio < RATIO_MIN * (1.0 - TOL) or ratio > RATIO_MAX * (1.0 + TOL):
        ctx.warn(
            "pitch_ratio_out_of_range",
            f"Circumferential over axial pitch is {ratio:.3g}; the standard wants {RATIO_MIN:g} to {RATIO_MAX:g}.",
        )
    if t_jacket > STAY_PLATE_LIMIT * (1.0 + TOL):
        ctx.warn(
            "jacket_plate_above_stay_limit",
            f"The jacket plate comes out at {t_jacket:.3g} mm; the constant {STAY_CONSTANT:g} for welded stay "
            f"tubes is given for jacket plates up to {STAY_PLATE_LIMIT:g} mm.",
        )
    t_used = v["jacket_plate_nominal"]
    if t_used is not None and t_used > THICK_PLATE and pitch > THICK_PLATE_PITCH * (1.0 + TOL):
        ctx.warn(
            "pitch_above_thick_plate_limit",
            f"With a jacket plate above {THICK_PLATE:g} mm the pitch may not exceed {THICK_PLATE_PITCH:g} mm.",
        )
    return out


def _len(name, text, symbol, required=True):
    return Param(name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


def _stress(name, text, symbol):
    return Param(name, text, unit="MPa", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Stay-tube (honeycomb) jacket thickness (GB/T 150.3 annex G)",
        version="1.0.0",
        summary=(
            "Required thickness of the inner shell and of the jacket plate in the stayed zone of a honeycomb "
            "jacket whose jacket is tied to the vessel by short stay tubes, to GB/T 150.3-2024 annex G.5 and "
            "clause 7.12, with the standard's limits on the tube pitch."
        ),
        keywords=(
            "honeycomb jacket",
            "stay tube jacket",
            "stayed jacket",
            "dimple jacket",
            "GB/T 150.3 annex G",
            "蜂窝夹套",
            "蜂窝短管夹套",
            "短管支撑夹套",
            "拉撑夹套",
            "蜂窝短管节距",
        ),
        inputs=(
            Param(
                "jacket_pressure",
                "Calculation pressure of the jacket.",
                unit="MPa",
                symbol="p_c2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=PRESSURE_LIMIT,
            ),
            Param(
                "inner_pressure",
                "Calculation pressure inside the inner vessel; 0 when it is unpressurised. No default.",
                unit="MPa",
                symbol="p_c1",
                hard_min=0.0,
            ),
            _len("inner_diameter", "Inside diameter of the inner vessel.", "D_i"),
            _len("tube_outside_diameter", "Outside diameter of the stay tubes.", "d_o"),
            _len("circumferential_pitch", "Centre distance of the stay tubes around the shell.", "L_1"),
            _len("axial_pitch", "Centre distance of the stay tubes along the shell.", "L_2"),
            _len(
                "diagonal_pitch",
                "Diagonal centre distance, for a staggered pattern (optional).",
                "L_3",
                required=False,
            ),
            _stress(
                "allowable_stress_inner",
                "Allowable stress of the inner shell material at design temperature.",
                "[σ]^t",
            ),
            _stress(
                "allowable_stress_jacket",
                "Allowable stress of the jacket plate material at design temperature.",
                "[σ]_j^t",
            ),
            _len(
                "jacket_plate_nominal",
                "Nominal thickness of the jacket plate (optional), for the pitch limit of thick plates.",
                "t_j",
                required=False,
            ),
        ),
        outputs=(
            Output(
                "inner_shell_thickness",
                "Required thickness of the inner shell in the stayed zone, without allowances.",
                "mm",
                "t_sc",
            ),
            Output(
                "jacket_plate_thickness",
                "Required thickness of the jacket plate in the stayed zone, without allowances.",
                "mm",
                "δ_p",
            ),
            Output("calculation_pitch", "Largest of the pitches given.", "mm", "L", True),
            Output("inner_shell_constant", "Stay constant of the inner shell.", "1", "K_1", True),
            Output("pitch_ratio", "Circumferential over axial pitch; 0.8 to 1.25 allowed.", "1", "L_1/L_2", True),
            Output("pitch_to_diameter", "Pitch over tube diameter; at most 15.", "1", "L/d_o", True),
        ),  # fmt: skip
        formulas=(
            "L = max(L_1, L_2, L_3)",
            "K_1 = (π/2)·[1 + 1.3·(1.8 + 2.3·d_o/L)/ln(L/d_o)]",
            "t_sc = L·√(p_c2/([σ]^t·K_1) + (p_c1·D_i/(2·[σ]^t·L))²)",
            "δ_p = L·√(p_c2/([σ]_j^t·K)),   K = 2.2",
        ),
        assumptions=(
            "The stay tubes are fillet welded to the jacket with full root fusion and a leg at least the "
            "jacket thickness, which is the condition for K = 2.2.",
            "A regular pattern: the pitch used is the largest of the circumferential, axial and diagonal "
            "centre distances.",
        ),
        limitations=(
            "Jacket design pressure up to 1.6 MPa; the standard also advises a design temperature of at most "
            "200 °C, which is not checked here.",
            "Only the stayed zone. Unstayed parts of the inner vessel and the jacket follow the ordinary "
            "internal-pressure and external-pressure rules, and the closure follows the full-jacket rules.",
            "The stay tubes themselves and their welds are not sized here; the distance from the jacket edge "
            "to the first row of tubes may not exceed the pitch.",
            "Thicknesses are without corrosion allowance and forming allowance.",
        ),
        sources=(GB1503_G,),
        related=("mechanical/V-2501", "mechanical/V-2502", "mechanical/V-2406"),
        formula=_formula,
    )
)
