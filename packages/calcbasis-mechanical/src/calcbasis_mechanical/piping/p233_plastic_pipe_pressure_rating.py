"""mechanical/P-233 — pressure rating of thermoplastic pipe from SDR and MRS or HDB."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-233"
BASES = ("mrs", "hdb")

ISO_MRS = Source(
    title="ISO 12162, Thermoplastics materials for pipes and fittings for pressure applications — "
    "Classification, designation and design coefficient; ISO 161-1 (pipe series)",
    license_status="method_cited",
    note="Design stress σ_s = MRS/C and maximum operating pressure p = 2·σ_s/(SDR − 1), that is PN (bar) = "
    "20·MRS/(C·(SDR − 1)). The standards were not read; the relations were checked against the PE100+ "
    "Association's technical guidance, which also gives MRS = 10 MPa for PE100 and a minimum C of 1.25 for "
    "water.",
    url="https://www.pe100plus.com/PE-Pipes/Technical-guidance/model/Design/SDR/pressure-rating-i1047.html",
)
PPI_HDB = Source(
    title="Plastics Pipe Institute, TR-9: Recommended Design Factors and Design Coefficients for Thermoplastic "
    "Pressure Pipe",
    license_status="method_cited",
    note="HDS = HDB × DF and PR = 2·HDS/(DR − 1) for pipe with a controlled outside diameter. TR-9 lists a "
    "design factor of 0.50 for water at 73 °F for most materials and 0.63 for PE2708, PE3710 and PE4710. Read "
    "from the PPI web page of TR-9.",
    url="https://www.plasticpipe.org/TR-9",
)


def _formula(v, ctx):
    basis, sdr = v["strength_basis"], v["sdr"]
    if basis == "mrs":
        names = ("minimum_required_strength", "design_coefficient")
        other = ("hydrostatic_design_basis", "design_factor")
    else:
        names = ("hydrostatic_design_basis", "design_factor")
        other = ("minimum_required_strength", "design_coefficient")
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: strength_basis {basis} needs {', '.join(missing)}.",
            hint="mrs needs minimum_required_strength and design_coefficient; hdb needs "
            "hydrostatic_design_basis and design_factor.",
        )
    extra = [n for n in other if v[n] is not None]
    if extra:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {', '.join(extra)} does not belong to strength_basis {basis}.",
            hint="Give only the pair of inputs that belongs to the chosen strength basis.",
        )
    if basis == "mrs":
        stress = v["minimum_required_strength"] / v["design_coefficient"]
    else:
        stress = v["hydrostatic_design_basis"] * v["design_factor"]
    factor = v["temperature_factor"]
    rating = 2.0 * stress * factor / (sdr - 1.0)
    out = {"pressure_rating": rating, "design_stress": stress}
    if v["outside_diameter"] is not None:
        out["minimum_wall_thickness"] = v["outside_diameter"] / sdr
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Plastic pipe pressure rating from SDR and MRS or HDB",
        version="1.0.0",
        summary=(
            "Pressure rating of thermoplastic pipe (PE, PVC, PP and similar) from its standard dimension "
            "ratio: design stress from MRS and the design coefficient C (ISO) or from HDB and the design "
            "factor (North American practice), then p = 2·σ/(SDR − 1), with a temperature reduction factor."
        ),
        keywords=(
            "plastic pipe pressure rating",
            "SDR PN relation",
            "MRS design coefficient",
            "HDB design factor",
            "PE100 SDR11 PN16",
            "塑料管压力等级",
            "SDR 公称压力",
            "PE 管 MRS",
        ),
        inputs=(
            Param(
                "strength_basis",
                "mrs: ISO practice, design stress = MRS/C. hdb: North American practice, design stress = "
                "HDB × design factor. No default.",
                kind="choice",
                choices=BASES,
            ),
            Param(
                "sdr",
                "Standard dimension ratio: outside diameter over minimum wall thickness (DR for hdb).",
                symbol="SDR",
                hard_min=1.0,
                hard_min_exclusive=True,
                soft_min=5.0,
                soft_max=51.0,
                range_reason="standard pipe series run from about SDR 6 to SDR 41.",
            ),
            Param(
                "minimum_required_strength",
                "mrs basis: minimum required strength of the material at 20 °C for 50 years (PE100: 10 MPa, "
                "PE80: 8 MPa).",
                unit="MPa",
                symbol="MRS",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_coefficient",
                "mrs basis: overall service (design) coefficient C, at least the minimum the material standard "
                "allows (1.25 for PE in water service; higher for gas and for other materials). No default.",
                symbol="C",
                required=False,
                hard_min=1.0,
            ),
            Param(
                "hydrostatic_design_basis",
                "hdb basis: hydrostatic design basis of the material at 23 °C (73 °F), from its listing.",
                unit="MPa",
                symbol="HDB",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_factor",
                "hdb basis: design factor for the service (water at 23 °C: 0.50 for most materials, 0.63 for "
                "PE4710 and similar; lower values are set by codes for gas). No default.",
                symbol="DF",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "temperature_factor",
                "Reduction factor for operating temperatures above the reference temperature.",
                symbol="f_T",
                default=1.0,
                default_reason="the rating refers to 20 °C (MRS) or 23 °C (HDB); for warmer service take the "
                "reduction factor from the pipe standard or the manufacturer",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "outside_diameter",
                "Outside diameter, to get the minimum wall thickness. Optional.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pressure_rating", "Maximum continuous operating pressure at the stated conditions.", "MPa", "p"),
            Output("design_stress", "Hydrostatic design stress at the reference temperature.", "MPa", "σ_s"),
            Output("minimum_wall_thickness", "Outside diameter over SDR, when a diameter is given.", "mm", "e_min"),
        ),
        formulas=(
            "σ_s = MRS/C   or   σ_s = HDB·DF",
            "p = 2·σ_s·f_T/(SDR − 1)",
            "e_min = D/SDR",
        ),
        assumptions=(
            "Pipe with a controlled outside diameter; hoop stress at the mean diameter.",
            "Continuous internal pressure with water or a fluid that does not attack the material, for the "
            "design life behind the MRS or HDB (50 years for MRS).",
        ),
        limitations=(
            "Does not hold the MRS, HDB or temperature factors of specific materials; take them from the "
            "material listing and the pipe standard.",
            "Surge, cyclic fatigue, external load, chemical resistance and the rating of fittings are not covered.",
            "Inside-diameter-controlled pipe uses SIDR + 1 in place of SDR − 1.",
        ),
        sources=(ISO_MRS, PPI_HDB),
        related=("mechanical/P-121", "mechanical/P-208", "mechanical/P-715", "mechanical/P-502"),
        formula=_formula,
    )
)
