"""mechanical/P-235 — rated internal working pressure of copper tube."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import OUTSIDE_DIAMETER

CALC_ID = "mechanical/P-235"
PSI = 0.006894757293168361  # MPa

CDA = Source(
    title="Copper Development Association, The Copper Tube Handbook: 'Pressure Ratings and Burst Strength' and "
    "Tables 14.3a to 14.3c, rated internal working pressures of Types K, L and M tube",
    license_status="method_cited",
    note="The formula P = 2·S·t_min/(D_max − 0.8·t_min) (the ASME B31 formula with no allowance) and the "
    "allowable stresses printed in the heading of Table 14.3a were read on 2026-12-15: annealed 6000, 5100, 4900, "
    "4800, 4700, 4000, 3000 psi and drawn 10300, 10300, 10300, 10300, 10000, 9700, 9400 psi at 100, 150, 200, "
    "250, 300, 350, 400 °F. With the ASTM B88 tolerances given by the Engineering ToolBox the calculation "
    "reproduces the table: 1/2 in Type K 891 psi annealed and 1534 psi drawn at 100 °F, 2 in Type K 435 psi "
    "annealed at 100 °F and 726 psi drawn at 300 °F. The handbook says drawn tube joined by brazing or welding "
    "takes the annealed rating. ASTM B88 and ASME B31 were not read.",
    url="https://copper.org/applications/plumbing/cth/technical-data/tables/cth_table3a.php",
)

TEMPERATURES_F = (100.0, 150.0, 200.0, 250.0, 300.0, 350.0, 400.0)
STRESS_PSI = {
    "annealed": (6000.0, 5100.0, 4900.0, 4800.0, 4700.0, 4000.0, 3000.0),
    "drawn": (10300.0, 10300.0, 10300.0, 10300.0, 10000.0, 9700.0, 9400.0),
}


def allowable_stress(temper: str, temp_c: float, calc_id: str = CALC_ID) -> float:
    """Allowable stress in MPa, interpolated linearly between the tabulated temperatures."""
    temp_f = temp_c * 1.8 + 32.0
    if temp_f > TEMPERATURES_F[-1] + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: {temp_c:g} °C is above 400 °F (204 °C), the highest "
            "temperature tabulated for copper tube. No result is returned.",
            hint="Give allowable_stress from the governing code for higher temperatures.",
        )
    values = STRESS_PSI[temper]
    if temp_f <= TEMPERATURES_F[0]:
        return values[0] * PSI
    for (t0, s0), (t1, s1) in zip(
        zip(TEMPERATURES_F, values, strict=True), zip(TEMPERATURES_F[1:], values[1:], strict=True), strict=False
    ):
        if temp_f <= t1:
            return (s0 + (s1 - s0) * (temp_f - t0) / (t1 - t0)) * PSI
    return values[-1] * PSI


def _formula(v, ctx):
    t_min = v["wall_thickness"] - v["wall_tolerance"]
    d_max = v["outside_diameter"] + v["diameter_tolerance"]
    if t_min <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the wall tolerance ({v['wall_tolerance']:g} mm) is not "
            f"less than the wall ({v['wall_thickness']:g} mm). No result is returned.",
            hint="The ASTM B88 wall tolerance is about a tenth of the nominal wall.",
        )
    if d_max <= 2.0 * t_min:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: twice the wall is not less than the outside diameter. No "
            "result is returned.",
            hint="Check the diameter and the wall thickness.",
        )
    temper = v["temper"]
    if temper == "drawn" and v["joint"] == "brazed_or_welded":
        temper = "annealed"
        ctx.warn(
            "annealed_rating_used",
            "Brazing or welding anneals the tube at the joint, so the annealed allowable stress is used for "
            "drawn tube.",
        )
    if v["allowable_stress"] is not None:
        stress = v["allowable_stress"]
    else:
        stress = allowable_stress(temper, v["temperature"])
    if v["wall_tolerance"] == 0.0:
        ctx.warn(
            "nominal_wall_used",
            "The wall tolerance is 0, so the rating is based on the nominal wall; published ratings use the "
            "minimum wall and are about 10 % lower.",
        )
    pressure = 2.0 * stress * t_min / (d_max - 0.8 * t_min)
    out = {
        "rated_pressure": pressure,
        "allowable_stress_used": stress,
        "minimum_wall": t_min,
        "maximum_diameter": d_max,
    }
    if v["design_pressure"] is not None:
        out["pressure_ratio"] = v["design_pressure"] / pressure
        if v["design_pressure"] > pressure:
            ctx.warn(
                "pressure_exceeds_rating",
                f"The design pressure ({v['design_pressure']:g} MPa) is above the rated pressure ({pressure:.3f} MPa).",
            )
    ctx.warn(
        "joint_may_govern",
        "This is the rating of the tube alone. Soldered joints, fittings and valves often have lower ratings "
        "and then govern the system.",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rated internal working pressure of copper tube",
        version="1.0.0",
        summary=(
            "Rated internal pressure of copper tube by the formula the Copper Development Association uses for "
            "its tables, P = 2·S·t_min/(D_max − 0.8·t_min), with the allowable stress of annealed or drawn "
            "copper at the service temperature (37.8 to 204 °C) and the minimum wall and maximum diameter from "
            "the tolerances."
        ),
        keywords=(
            "copper tube pressure rating",
            "copper pipe working pressure",
            "Type K L M pressure",
            "Copper Tube Handbook",
            "annealed drawn copper allowable stress",
            "ASTM B88 pressure",
            "铜管许用压力",
            "铜管工作压力",
            "铜管耐压",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            Param(
                "wall_thickness",
                "Nominal wall thickness (mechanical/P-120 gives it for Types K, L and M).",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_tolerance",
                "Minus tolerance on the wall, from the tube standard; t_min = t − tolerance. No default. ASTM "
                "B88 allows about a tenth of the wall (0.005 in on 0.049 in, 0.008 in on 0.083 in). Give 0 only "
                "if the thickness entered is already the minimum.",
                unit="mm",
                hard_min=0.0,
            ),
            Param(
                "diameter_tolerance",
                "Plus tolerance on the outside diameter; D_max = D + tolerance.",
                unit="mm",
                default=0.0,
                default_reason="the diameter tolerance of tube is a few hundredths of a millimetre and changes "
                "the rating by well under 1 %",
                hard_min=0.0,
            ),
            Param(
                "temper",
                "annealed (soft, coils) or drawn (hard, straight lengths).",
                kind="choice",
                choices=("annealed", "drawn"),
            ),
            Param(
                "joint",
                "soldered_or_mechanical, or brazed_or_welded. Brazing and welding anneal drawn tube at the "
                "joint, which then takes the annealed rating. No default.",
                kind="choice",
                choices=("soldered_or_mechanical", "brazed_or_welded"),
            ),
            Param(
                "temperature",
                "Service temperature. Up to 37.8 °C (100 °F) the 100 °F stress applies; the table ends at "
                "204 °C (400 °F).",
                unit="degC",
                symbol="T",
            ),
            Param(
                "allowable_stress",
                "Allowable stress to use instead of the tabulated value, for another alloy or code. Optional.",
                unit="MPa",
                symbol="S",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_pressure",
                "Design gauge pressure to compare with the rating. Optional.",
                unit="MPa",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("rated_pressure", "Rated internal working gauge pressure of the tube.", "MPa", "P"),
            Output("pressure_ratio", "Design pressure over rated pressure; only with a design pressure.", "1"),
            Output(
                "allowable_stress_used", "Allowable stress at the service temperature.", "MPa", "S", intermediate=True
            ),
            Output("minimum_wall", "t_min = t − wall tolerance.", "mm", "t_min", intermediate=True),
            Output("maximum_diameter", "D_max = D + diameter tolerance.", "mm", "D_max", intermediate=True),
        ),
        formulas=("P = 2·S·t_min/(D_max − 0.8·t_min)", "t_min = t − tolerance, D_max = D + tolerance"),
        assumptions=(
            "Allowable stress in psi at 100, 150, 200, 250, 300, 350, 400 °F: annealed 6000, 5100, 4900, 4800, "
            "4700, 4000, 3000; drawn 10300, 10300, 10300, 10300, 10000, 9700, 9400. Linear interpolation "
            "between them; the 100 °F value below 100 °F.",
            "No corrosion, threading or grooving allowance (C = 0 in the ASME B31 formula).",
            "Drawn tube with brazed or welded joints takes the annealed stress.",
        ),
        limitations=(
            "Rating of the tube only: solder joints (which depend on the solder alloy and temperature), "
            "fittings and valves have their own, often lower, ratings.",
            "The tabulated stresses are for copper water tube (UNS C12200); other copper alloys need their own "
            "allowable stress.",
            "Internal pressure only; no external pressure, bending or fatigue check.",
        ),
        sources=(CDA,),
        related=("mechanical/P-120", "mechanical/P-201", "mechanical/P-208"),
        formula=_formula,
    )
)
