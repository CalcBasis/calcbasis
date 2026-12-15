"""mechanical/P-226 — bolt loads to seat a gasket and to keep it tight (gasket factors m and y)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-226"

WIDTH_LIMIT = 6.35  # mm, 1/4 in

APPENDIX_2 = Source(
    title="ASME BPVC Section VIII Division 1, Mandatory Appendix 2, rules for bolted flange connections (2-5)",
    license_status="method_cited",
    note="W_m1 = π/4·G²·P + 2·b·π·G·m·P, W_m2 = π·b·G·y, A_m = max(W_m1/S_b, W_m2/S_a); b = b_0 for b_0 up to "
    "1/4 in and 0.5·√b_0 (inches) above, with G at the mean gasket contact diameter in the first case and "
    "the outside contact diameter less 2·b in the second. The effective-width rule and the structure of the "
    "two loads were checked against a published article of the Fluid Sealing Association; the code itself "
    "was not consulted. The tables of m, y and of the basic seating width b_0 by facing type are not "
    "reproduced: all three are inputs.",
    url="https://www.pumpsandsystems.com/what-are-m-and-y-gasket-design-constants-and-how-are-they-used",
)


def _formula(v, ctx):
    od, b0 = v["gasket_contact_outside_diameter"], v["basic_seating_width"]
    inside = v["gasket_contact_inside_diameter"]
    if inside >= od:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the inside contact diameter ({inside:g} mm) must be below the outside one ({od:g} mm).",
            hint="Give the diameters of the gasket face actually in contact.",
        )
    if b0 <= WIDTH_LIMIT:
        b = b0
        g = (od + inside) / 2.0
    else:
        b = 0.5 * 25.4 * math.sqrt(b0 / 25.4)
        g = od - 2.0 * b
    if g <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the seating width ({b0:g} mm) is too large for the gasket diameter.",
            hint="b_0 is at most half the contact width for a flat gasket.",
        )
    if b0 > (od - inside) / 2.0 * (1.0 + 1e-9):
        ctx.warn(
            "seating_width_exceeds_contact_width",
            f"b_0 = {b0:g} mm is larger than the contact width N = {(od - inside) / 2.0:g} mm. For most facings "
            "b_0 is N/2 or less.",
        )
    p, m, y = v["design_pressure"], v["gasket_factor"], v["seating_stress"]
    end_force = math.pi / 4.0 * g**2 * p
    gasket_force = 2.0 * b * math.pi * g * m * p
    wm1 = end_force + gasket_force
    wm2 = math.pi * b * g * y
    a_operating = wm1 / v["bolt_stress_operating"]
    a_seating = wm2 / v["bolt_stress_ambient"]
    return {
        "operating_bolt_load": wm1 / 1e3,
        "seating_bolt_load": wm2 / 1e3,
        "required_bolt_area": max(a_operating, a_seating),
        "effective_width": b,
        "reaction_diameter": g,
        "hydrostatic_end_force": end_force / 1e3,
        "gasket_compression_load": gasket_force / 1e3,
        "bolt_area_operating": a_operating,
        "bolt_area_seating": a_seating,
    }


def _stress(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Gasket seating and operating bolt loads (factors m and y)",
        version="1.0.0",
        summary=(
            "Minimum bolt load to keep a gasketed flange tight at the design pressure and to seat the gasket "
            "at assembly, with the effective gasket width, the load reaction diameter and the bolt root "
            "area the two loads call for, in the form of ASME VIII-1 Appendix 2."
        ),
        keywords=(
            "gasket seating load",
            "gasket factor m and y",
            "Wm1 Wm2 bolt load",
            "ASME Appendix 2 flange bolt load",
            "effective gasket width",
            "垫片压紧力",
            "垫片系数",
            "预紧比压",
            "法兰螺栓载荷",
        ),
        inputs=(
            Param(
                "gasket_contact_outside_diameter",
                "Outside diameter of the gasket contact face.",
                unit="mm",
                symbol="G_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gasket_contact_inside_diameter",
                "Inside diameter of the gasket contact face.",
                unit="mm",
                symbol="G_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "basic_seating_width",
                "Basic gasket seating width from the code table for the facing. For a flat gasket in full "
                "contact on a raised or flat face it is half the contact width, N/2. No default.",
                unit="mm",
                symbol="b_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gasket_factor",
                "Gasket factor m from the code table or the gasket maker. No default.",
                symbol="m",
                hard_min=0.0,
                soft_max=6.5,
                range_reason="Tabulated factors run from 0 for self-energising seals to 6.5 for solid metal.",
            ),
            Param(
                "seating_stress",
                "Minimum design seating stress y from the code table or the gasket maker. No default.",
                unit="MPa",
                symbol="y",
                hard_min=0.0,
                soft_max=180.0,
                range_reason="Tabulated values run from 0 to about 180 MPa.",
            ),
            Param(
                "design_pressure",
                "Internal design pressure, gauge.",
                unit="MPa",
                symbol="P",
                hard_min=0.0,
            ),
            _stress("bolt_stress_operating", "Allowable bolt stress at the design temperature.", "S_b"),
            _stress("bolt_stress_ambient", "Allowable bolt stress at ambient temperature.", "S_a"),
        ),
        outputs=(
            Output("operating_bolt_load", "Minimum bolt load for the operating condition.", "kN", "W_m1"),
            Output("seating_bolt_load", "Minimum bolt load to seat the gasket.", "kN", "W_m2"),
            Output("required_bolt_area", "Total bolt root area required, the larger of the two.", "mm**2", "A_m"),
            Output("effective_width", "Effective gasket seating width.", "mm", "b"),
            Output("reaction_diameter", "Diameter at the gasket load reaction.", "mm", "G"),
            Output("hydrostatic_end_force", "Pressure end force π/4·G²·P.", "kN", "H", intermediate=True),
            Output("gasket_compression_load", "Gasket load 2·b·π·G·m·P.", "kN", "H_p", intermediate=True),
            Output("bolt_area_operating", "W_m1/S_b.", "mm**2", "A_m1", intermediate=True),
            Output("bolt_area_seating", "W_m2/S_a.", "mm**2", "A_m2", intermediate=True),
        ),
        formulas=(
            "b = b_0 and G = (G_o + G_i)/2 for b_0 ≤ 6.35 mm; b = 2.52·√b_0 (mm) and G = G_o − 2·b above",
            "W_m1 = π/4·G²·P + 2·b·π·G·m·P",
            "W_m2 = π·b·G·y",
            "A_m = max(W_m1/S_b, W_m2/S_a)",
        ),
        assumptions=(
            "A gasket lying wholly inside the bolt circle, without self-energising action.",
            "Internal pressure only. External moments and forces can be added as an equivalent pressure "
            "(mechanical/P-222).",
        ),
        limitations=(
            "m and y are design constants for sizing bolts and flanges. They do not predict leak tightness, "
            "and assembly bolt loads are normally set higher from a target gasket stress (mechanical/P-225).",
            "The flange itself is not checked: flange stresses and rigidity follow the rest of Appendix 2.",
            "Full-face gaskets and ring-joint facings with their own b_0 rules must be entered through b_0 "
            "and the contact diameters; self-energising and pressure-energised seals are outside the scope.",
        ),
        sources=(APPENDIX_2,),
        related=("mechanical/P-225", "mechanical/P-222", "mechanical/P-113"),
        formula=_formula,
    )
)
