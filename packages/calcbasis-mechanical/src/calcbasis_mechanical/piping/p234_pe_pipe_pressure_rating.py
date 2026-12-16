"""mechanical/P-234 — pressure rating of polyethylene pipe with temperature and fluid derating (PPI method)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import OUTSIDE_DIAMETER

CALC_ID = "mechanical/P-234"
PSI = 0.006894757293168361  # MPa

PPI = Source(
    title="Plastics Pipe Institute, Handbook of Polyethylene Pipe, 2nd edition, chapter 6 'Design of PE Piping "
    "Systems', equations 1-1 and 1-2 and Tables 1-1 and 1-2",
    license_status="method_cited",
    note="PR = 2·HDS·F_T·A_F/(DR − 1) for outside-diameter controlled pipe; HDS at 73 °F of 800 psi for PE 2708, "
    "PE 3608, PE 3708 and PE 4608 and 1000 psi for PE 3710 and PE 4710; maximum temperature for pressure service "
    "140 °F; environmental application factor 1.0 for water, aqueous solutions and non-reactive gases and 0.5 "
    "for solvating or permeating hydrocarbons at 2 % or more. Read on 2026-12-15 and restated in our own words.",
    url="https://conduitcalc.plasticpipe.org/pdf/chapter06.pdf",
)
CPCHEM = Source(
    title="Chevron Phillips Chemical (Performance Pipe), Technical Note PP 816-TN, 'PE3608 & PE4710 Materials "
    "Designation Codes and Pipe Pressure Ratings'",
    license_status="method_cited",
    note="Gives the same equation (after ASTM F714 Appendix X5), the temperature design factors used here "
    "(1.00 up to 80 °F, 0.90 at 90, 0.78 at 100, 0.75 at 110, 0.63 at 120, 0.60 at 130, 0.50 at 140 °F, straight-"
    "line interpolation between them) and ratings for water at 80 °F, for example DR 11: 160 psi for PE3608 and "
    "200 psi for PE4710, DR 17: 100 and 125 psi. Read on 2026-12-15; the calculation reproduces the table. The "
    "note mentions that AWWA M55 uses slightly different factors (0.9 up to 90 °F, 0.8 up to 100 °F).",
    url="https://www.cpchem.com/sites/default/files/2020-04/PP816-TN%20PE3608%20PE4710%20Designation%20Code%20and%20Pressure%20Rating.pdf",
)

HDS_PSI = {"pe2708": 800.0, "pe3608": 800.0, "pe4710": 1000.0}
MATERIALS = tuple(HDS_PSI)
FACTOR_TEMPERATURES_F = (80.0, 90.0, 100.0, 110.0, 120.0, 130.0, 140.0)
FACTORS = (1.00, 0.90, 0.78, 0.75, 0.63, 0.60, 0.50)


def pe_temperature_factor(temp_c: float, calc_id: str = CALC_ID) -> float:
    """Temperature design factor of PE pressure pipe, interpolated between the tabulated temperatures."""
    temp_f = temp_c * 1.8 + 32.0
    if temp_f > FACTOR_TEMPERATURES_F[-1] + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: {temp_c:g} °C is above 60 °C (140 °F), the maximum "
            "temperature for pressure service of polyethylene pipe. No result is returned.",
            hint="Use a material rated for the temperature (PE-RT, PEX, CPVC, metal).",
        )
    if temp_f <= FACTOR_TEMPERATURES_F[0]:
        return 1.0
    pairs = list(zip(FACTOR_TEMPERATURES_F, FACTORS, strict=True))
    for (t0, f0), (t1, f1) in zip(pairs, pairs[1:], strict=False):
        if temp_f <= t1:
            return f0 + (f1 - f0) * (temp_f - t0) / (t1 - t0)
    return FACTORS[-1]


def _formula(v, ctx):
    od, wall = v["outside_diameter"], v["wall_thickness"]
    if od <= 2.0 * wall:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: twice the wall is not less than the outside diameter. No "
            "result is returned.",
            hint="Check the diameter and the wall thickness.",
        )
    hds = v["hydrostatic_design_stress"]
    if hds is None:
        hds = HDS_PSI[v["material"]] * PSI
    if v["temperature_factor"] is not None:
        f_t = v["temperature_factor"]
    else:
        if v["temperature"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give temperature (for the polyethylene temperature factor) or temperature_factor.",
                hint="For example temperature 23 °C.",
            )
        f_t = pe_temperature_factor(v["temperature"])
    a_f = v["environment_factor"]
    dr = od / wall
    rating = 2.0 * hds * f_t * a_f / (dr - 1.0)
    out = {
        "pressure_rating": rating * 10.0,
        "dimension_ratio": dr,
        "design_stress": hds,
        "temperature_factor_used": f_t,
    }
    if v["design_pressure"] is not None:
        out["pressure_ratio"] = v["design_pressure"] / (rating * 10.0)
        if v["design_pressure"] > rating * 10.0:
            ctx.warn(
                "pressure_exceeds_rating",
                f"The design pressure ({v['design_pressure']:g} bar) is above the pressure rating "
                f"({rating * 10.0:.2f} bar).",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure rating of polyethylene pipe with temperature and fluid derating (PPI)",
        version="1.0.0",
        summary=(
            "Static pressure rating of outside-diameter controlled plastic pipe in the North American system: "
            "PR = 2·HDS·F_T·A_F/(DR − 1), with the hydrostatic design stress HDS of PE 2708, PE 3608 or PE 4710, "
            "the temperature design factor F_T looked up for the service temperature (up to 60 °C) and the "
            "environmental application factor A_F for the fluid."
        ),
        keywords=(
            "HDPE pressure rating",
            "PE4710 pressure class",
            "hydrostatic design stress",
            "HDS",
            "dimension ratio DR",
            "plastic pipe pressure rating",
            "temperature derating polyethylene",
            "塑料管许用压力",
            "聚乙烯管压力等级",
            "聚乙烯管温度折减",
            "非金属管道",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            Param(
                "wall_thickness",
                "Minimum wall thickness of the pipe; DR = D/t.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "material",
                "Pipe compound: pe2708, pe3608 or pe4710 (HDS 800, 800 and 1000 psi at 73 °F).",
                kind="choice",
                choices=MATERIALS,
            ),
            Param(
                "temperature",
                "Service temperature, for the polyethylene temperature factor (1.0 up to 80 °F = 26.7 °C, 0.5 at 140 °F = 60 °C, "
                "the maximum). Not needed when temperature_factor is given.",
                unit="degC",
                symbol="T",
                required=False,
            ),
            Param(
                "environment_factor",
                "Environmental application factor A_F: 1.0 for water, aqueous solutions, sewage and "
                "non-reactive gases; 0.5 for liquid hydrocarbons, wet gas and multiphase oilfield fluids. No "
                "default; regulated gas distribution has its own design factors.",
                symbol="A_F",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "hydrostatic_design_stress",
                "HDS at 23 °C (73 °F) to use instead of the built-in value of the compound. Optional.",
                unit="MPa",
                symbol="HDS",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature_factor",
                "Temperature design factor F_T to use instead of the built-in table (for example the AWWA M55 "
                "values). Optional.",
                symbol="F_T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=1.0,
            ),
            Param(
                "design_pressure",
                "Design gauge pressure to compare with the rating. Optional.",
                unit="bar",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("pressure_rating", "Pressure rating for continuous static pressure.", "bar", "PR"),
            Output("pressure_ratio", "Design pressure over rating; only with a design pressure.", "1"),
            Output("dimension_ratio", "DR = D/t.", "1", "DR"),
            Output("design_stress", "Hydrostatic design stress at 23 °C.", "MPa", "HDS", intermediate=True),
            Output("temperature_factor_used", "Temperature design factor.", "1", "F_T", intermediate=True),
        ),
        formulas=("DR = D/t", "PR = 2·HDS·F_T·A_F/(DR − 1)"),
        assumptions=(
            "Thin-wall hoop stress on the mean diameter, which is what 2/(DR − 1) expresses; identical to "
            "P = 2·S·t/(D − t).",
            "Polyethylene temperature factors: 1.00 up to 80 °F, 0.90 at 90, 0.78 at 100, 0.75 at 110, 0.63 at "
            "120, 0.60 at 130, 0.50 at 140 °F, interpolated linearly.",
        ),
        limitations=(
            "Continuous static pressure only. Surge allowances (recurring and occasional), vacuum and external "
            "load are separate checks.",
            "Fittings, flanges and valves may have lower ratings than the pipe.",
            "Other thermoplastics and reinforced thermosetting resin (fibreglass) pipe: use mechanical/P-233 "
            "with the hydrostatic design basis, design factor and temperature factor of the product. The "
            "allowable stress tables of ASME B31.3 Appendix B are not included.",
        ),
        sources=(PPI, CPCHEM),
        related=("mechanical/P-233", "mechanical/P-121"),
        formula=_formula,
    )
)
