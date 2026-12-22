"""mechanical/V-2406 — thickness and stay pitch of stayed flat plates (ASME VIII-1 UG-47)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2406"

UG47 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 1, UG-47: braced and stayed surfaces "
    "(the same rule as Section I, PG-46)",
    license_status="method_cited",
    note="t = p·√(P/(S·C)) with C depending on how the stays are attached. The code text was not read. The "
    "formula for UG-47 was read in an Eng-Tips discussion of its derivation (thread 204070: "
    "t = pitch·√(P/S/C), with 3.2 ≈ 32/(3·(3 + ν)) from the centre stress of a simply supported circular "
    "plate and the lower factors as added margin); the five values of C and their conditions, and the 8 mm "
    "(5/16 in.) minimum plate thickness, were read in a public study page on PG-46 of Section I "
    "(powerengineering101.com), and a published summary of UG-47 (Pressure Vessels: The ASME Code "
    "Simplified, as excerpted by GlobalSpec) gives the same symbols and the same minimum thickness. The "
    "pitch limits of the code are not reproduced.",
)

# attachment -> C; the first entry depends on the plate thickness (2.1 up to 11 mm, 2.2 above)
FACTORS = {
    "welded_or_screwed_with_riveted_ends": None,
    "screwed_with_nuts_no_washers": 2.5,
    "headed_stays": 2.8,
    "nuts_inside_and_outside_with_washers": 3.2,
}
THIN_LIMIT = 11.0
MINIMUM = 8.0


def factor(attachment: str, thickness: float) -> float:
    fixed = FACTORS[attachment]
    if fixed is not None:
        return fixed
    return 2.1 if thickness <= THIN_LIMIT else 2.2


def required_thickness(pitch: float, pressure: float, stress: float, attachment: str) -> tuple[float, float]:
    """(thickness, C used)."""
    fixed = FACTORS[attachment]
    if fixed is not None:
        return pitch * math.sqrt(pressure / (stress * fixed)), fixed
    thin = pitch * math.sqrt(pressure / (stress * 2.1))
    if thin <= THIN_LIMIT:
        return thin, 2.1
    # above 11 mm the factor is 2.2, but the plate must then really be thicker than 11 mm
    return max(pitch * math.sqrt(pressure / (stress * 2.2)), THIN_LIMIT), 2.2


def _formula(v, ctx):
    pitch, p, s = v["stay_pitch"], v["design_pressure"], v["allowable_stress"]
    t_req, c = required_thickness(pitch, p, s, v["stay_attachment"])
    out = {"required_thickness": t_req, "stay_factor": c}
    t = v["plate_thickness"]
    if t is not None:
        c_t = factor(v["stay_attachment"], t)
        out["allowable_pressure"] = t * t * s * c_t / pitch**2
        out["maximum_pitch"] = t * math.sqrt(s * c_t / p)
        out["thickness_ratio"] = t / t_req
        if out["allowable_pressure"] < p * (1.0 - 1.0e-9):
            ctx.warn(
                "plate_too_thin",
                f"The {t:g} mm plate is below the {t_req:.2f} mm required at this pitch: thicken it or bring "
                f"the stays closer than {out['maximum_pitch']:.0f} mm.",
            )
    if (t if t is not None else t_req) < MINIMUM:
        ctx.warn(
            "below_minimum_stayed_thickness",
            "Stayed plates are to be at least 8 mm (5/16 in.) thick, except in welded construction and for "
            "cylindrical or spherical outer shell plates.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stayed flat plate thickness and stay pitch (ASME VIII-1 UG-47)",
        version="1.0.0",
        summary=(
            "Required thickness of a flat plate braced by stays at a given pitch, by ASME VIII-1 UG-47, with the "
            "factor C for the way the stays are attached; for a chosen plate, the allowable pressure and the "
            "largest pitch."
        ),
        keywords=(
            "stayed flat plate",
            "staybolt pitch",
            "UG-47",
            "braced surface",
            "stayed jacket",
            "拉撑平板",
            "拉撑间距",
            "拉杆间距",
            "拉撑结构",
        ),
        inputs=(
            Param(
                "stay_pitch",
                "Largest pitch between the centres of adjacent stays (horizontal, vertical or diagonal rows).",
                unit="mm",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_pressure",
                "Design pressure on the plate.",
                unit="MPa",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress",
                "Allowable stress of the plate at the design temperature.",
                unit="MPa",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stay_attachment",
                "How the stays are attached: welded, or screwed through with riveted ends (C = 2.1 up to 11 mm "
                "plate, 2.2 above); screwed with nuts, no washers (2.5); headed stays (2.8); nuts inside and "
                "outside with outside washers (3.2).",
                kind="choice",
                choices=tuple(FACTORS),
            ),
            Param(
                "plate_thickness",
                "Thickness of the chosen plate, corroded (optional).",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("required_thickness", "Required plate thickness, before corrosion allowance.", "mm", "t_r"),
            Output(
                "allowable_pressure",
                "Pressure the chosen plate allows at this pitch, with C for the chosen thickness (for welded "
                "stays 2.2 above 11 mm, so it can differ from the C of the required thickness).",
                "MPa",
                "P_max",
            ),
            Output("maximum_pitch", "Largest pitch for the chosen plate at the design pressure.", "mm", "p_max"),
            Output("thickness_ratio", "Chosen thickness over the required one.", "1", "t/t_r"),
            Output(
                "stay_factor",
                "Factor C used for the required thickness; the chosen plate uses C for its own thickness.",
                "1",
                "C",
                intermediate=True,
            ),
        ),
        formulas=("t_r = p·√(P/(S·C))", "P_max = t²·S·C/p², p_max = t·√(S·C/P)"),
        assumptions=("Stays of equal size on a regular pattern; the plate is flat between them.",),
        limitations=(
            "The stays themselves, their welds and the pitch limits of the code are separate checks.",
            "Headed stays count only with heads at least 1.3 stay diameters; washers only at 0.4·p diameter "
            "and plate thickness.",
        ),
        sources=(UG47,),
        related=("mechanical/V-2301", "mechanical/V-2311", "mechanical/V-2508"),
        formula=_formula,
    )
)
