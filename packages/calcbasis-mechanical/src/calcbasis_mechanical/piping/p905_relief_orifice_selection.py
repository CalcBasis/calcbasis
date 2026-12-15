"""mechanical/P-905 — standard relief valve orifice (API 526 letter) for a required effective area."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-905"

API_526 = Source(
    title="API Standard 526, Flanged Steel Pressure-relief Valves: standard effective orifice areas and letter "
    "designations D to T",
    license_status="method_cited",
    note="The fourteen effective areas in square inches were compared with the list in the MIT-licensed "
    "'fluids' library (fluids.safety_valve.API526_A_sq_inch), which cites API 526; the standard itself was not "
    "read. The values are recorded here in this project's own layout.",
)

INCH2_MM2 = 645.16
# (letter, effective orifice area in square inches)
ORIFICES = (
    ("D", 0.110),
    ("E", 0.196),
    ("F", 0.307),
    ("G", 0.503),
    ("H", 0.785),
    ("J", 1.287),
    ("K", 1.838),
    ("L", 2.853),
    ("M", 3.60),
    ("N", 4.34),
    ("P", 6.38),
    ("Q", 11.05),
    ("R", 16.0),
    ("T", 26.0),
)


def _formula(v, ctx):
    required = v["required_area"]
    count = int(v["number_of_valves"])
    if count != v["number_of_valves"]:
        raise CalcError(
            "invalid_value",
            f"number_of_valves must be a whole number, got {v['number_of_valves']:g}.",
            hint="Give 1, 2, 3 and so on.",
        )
    each = required / count
    position = next((i for i, (_, inch2) in enumerate(ORIFICES) if inch2 * INCH2_MM2 >= each), None)
    if position is None:
        largest = ORIFICES[-1][1] * INCH2_MM2
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: {each:.0f} mm² per valve is more than the largest "
            f"standard orifice, T ({largest:.0f} mm²). No result is returned.",
            hint="Increase number_of_valves, or use a pilot-operated or full-bore valve from a maker's range.",
        )
    letter, inch2 = ORIFICES[position]
    area = inch2 * INCH2_MM2
    ctx.warn(
        "selected_orifice",
        f"Smallest standard orifice that is large enough: {letter} ({inch2:g} in², {area:.0f} mm²)"
        + (f", for each of {count} valves." if count > 1 else "."),
    )
    out = {
        "orifice_area": area,
        "total_area": area * count,
        "area_ratio": area * count / required,
        "required_area_per_valve": each,
    }
    if position > 0:
        out["next_smaller_area"] = ORIFICES[position - 1][1] * INCH2_MM2
    if out["area_ratio"] > 1.6 and position > 0:
        ctx.warn(
            "oversized_valve",
            f"The selected orifice has {out['area_ratio']:.2f} times the required area. A much oversized relief "
            "valve can chatter; check the inlet pressure loss and consider a different number of valves.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Relief valve orifice selection",
        version="1.0.0",
        summary=(
            "Picks the smallest standard relief valve orifice (letters D to T) whose effective area is at least "
            "the required area from P-901, P-902 or P-903, for one valve or several equal valves. The letter is "
            "returned in a note together with its area."
        ),
        keywords=(
            "relief valve orifice letter",
            "API 526 orifice",
            "orifice designation",
            "PSV orifice size",
            "安全阀喉径",
            "安全阀孔口代号",
            "API 526 孔口",
        ),
        inputs=(
            Param(
                "required_area",
                "Required effective discharge area in total, from the sizing calculation.",
                unit="mm**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "number_of_valves",
                "Number of equal valves sharing the relieving rate.",
                symbol="n",
                default=1.0,
                default_reason="a single relief valve",
                hard_min=1.0,
                soft_max=6.0,
                range_reason="more than a few valves in parallel is unusual; check the required area.",
            ),
        ),
        outputs=(
            Output("orifice_area", "Effective area of the selected standard orifice.", "mm**2", "A_o"),
            Output("total_area", "Selected area times the number of valves.", "mm**2"),
            Output("area_ratio", "Total selected area over the required area.", "1"),
            Output("required_area_per_valve", "Required area divided by the number of valves.", "mm**2"),
            Output("next_smaller_area", "Effective area of the next smaller standard orifice.", "mm**2"),
        ),
        formulas=("A_o = smallest standard effective area ≥ A/n",),
        assumptions=(
            "The required area is an API effective area, calculated with the API effective coefficient of discharge.",
            "All valves are the same size and open together; staggered set pressures are not considered.",
        ),
        limitations=(
            "Effective areas are for sizing only. The actual area and certified coefficient of the purchased "
            "valve differ, and the maker's certified capacity must cover the relieving rate.",
            "Does not give the inlet and outlet flange sizes or pressure classes that go with each letter.",
            "Small threaded valves and thermal relief valves often use orifices below D that are not in this list.",
        ),
        sources=(API_526,),
        related=("mechanical/P-901", "mechanical/P-902", "mechanical/P-903"),
        formula=_formula,
    )
)
