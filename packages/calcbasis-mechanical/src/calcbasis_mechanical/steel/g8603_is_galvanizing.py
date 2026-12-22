"""mechanical/G-8603 — hot-dip zinc coating: least mass, thickness and service life, IS 4759:1996."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8603"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
FACTOR = 7.047  # g/m² per µm, clause 9.2.1
CASTING = 610.0
FABRICATED = ((5.0, 610.0), (2.0, 460.0), (1.2, 340.0))  # from this thickness in mm, table 1
THREADED = ((10.0, 300.0), (0.0, 270.0))  # from this diameter in mm
# table 2: largest lot, units in the sample, failed units allowed
SAMPLES = ((25, 3, 0), (100, 5, 0), (150, 8, 1), (500, 13, 1), (1000, 20, 2), (10000, 32, 3), (float("inf"), 50, 5))

IS_4759 = Source(
    title="IS 4759:1996, Hot-dip zinc coatings on structural steel and other allied products — Specification",
    publisher="Bureau of Indian Standards",
    license_status="method_cited",
    section="6.1 and table 1; 8.1.2, 8.3.2 and table 2; 9.2.1; A-3",
    note="Edition 4.1 with amendment 1 (2002). Read from a public copy on 2026-12-22. Clause 9.2.1 turns thickness into "
    "mass with 7047 g/m² per mm. A-3 says that the time of protection is about proportional to the thickness. Text not "
    "reproduced.",
)


def least_mass(product: str, size: float | None) -> float:
    """Least average mass of zinc in g/m²."""
    if product == "casting":
        return CASTING
    if size is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the size of the part is needed. No result is returned.",
            hint="Give size: the steel thickness of a fabricated part, or the diameter of a threaded part.",
        )
    for start, mass in FABRICATED if product == "fabricated" else THREADED:
        if size >= start * (1.0 - 1e-9):
            return mass
    raise CalcError(
        "out_of_scope",
        f"{CALC_ID}: table 1 starts at 1.2 mm of steel thickness. No result is returned.",
        hint="Galvanized sheet has its own standards.",
    )


def _formula(v, ctx):
    mass = least_mass(v["product"], v["size"])
    out = {"least_mass": mass, "least_thickness": mass / FACTOR}
    actual = out["least_thickness"]
    if v["measured_thickness"] is not None:
        actual = v["measured_thickness"]
        out["measured_mass"] = actual * FACTOR
        out["utilization"] = mass / out["measured_mass"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("coating_too_thin", "The measured coating is below the least mass of table 1.")
    rate = v["corrosion_rate"]
    if rate is not None:
        out["service_life"] = actual / rate
        if v["target_life"] is not None:
            need = rate * v["target_life"]
            out |= {"thickness_for_life": need, "mass_for_life": need * FACTOR}
            if need > actual * (1.0 + 1e-9):
                ctx.warn(
                    "life_not_reached",
                    f"The coating lasts about {actual / rate:.0f} years. Agree a thicker coating or add paint.",
                )
    elif v["target_life"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a target life needs the corrosion rate of zinc at the site. No result is returned.",
            hint="Give corrosion_rate in µm per year from a corrosion standard or local data.",
        )
    if v["surface_area"] is not None:
        out["zinc_weight"] = actual * FACTOR * v["surface_area"] / 1e3
    if v["lot_size"] is not None:
        _, sample, allowed = next(row for row in SAMPLES if v["lot_size"] <= row[0])
        if v["lot_size"] < sample:
            sample = v["lot_size"]
        out |= {"sample_size": float(sample), "acceptance_number": float(allowed)}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hot-dip galvanizing: zinc thickness and service life (IS 4759)",
        version="1.0.0",
        summary=(
            "Least zinc coating mass and thickness on structural steel, castings and threaded parts by IS 4759:1996, with "
            "the service life at a given corrosion rate, the weight of zinc and the test sample of a lot."
        ),
        keywords=(
            "hot dip galvanizing thickness",
            "zinc coating mass",
            "galvanized steel service life",
            "zinc coating life",
            "g/m2 to micron zinc",
            "热浸镀锌 厚度",
            "镀锌层 寿命",
            "镀锌量",
        ),
        inputs=(
            Param(
                "product",
                "Fabricated steel, threaded part, or iron casting.",
                kind="choice",
                choices=("fabricated", "threaded", "casting"),
            ),
            Param(
                "size",
                "Steel thickness of a fabricated part, or diameter of a threaded part.",
                unit="mm",
                symbol="t",
                required=False,
                **_POS,
            ),
            Param(
                "measured_thickness",
                "Measured average thickness of the coating. Used for the life instead of the least value.",
                unit="um",
                symbol="s_m",
                required=False,
                **_POS,
            ),
            Param(
                "corrosion_rate",
                "Loss of zinc in µm per year at the site.",
                symbol="r",
                required=False,
                **_POS,
            ),
            Param("target_life", "Years that the coating should last.", symbol="T_r", required=False, **_POS),
            Param(
                "surface_area",
                "Surface to be coated, for the weight of zinc.",
                unit="m^2",
                symbol="A",
                required=False,
                **_POS,
            ),
            Param("lot_size", "Parts in the lot, for the test sample.", whole=True, required=False, hard_min=1),
        ),
        outputs=(
            Output("least_thickness", "Least average thickness of the coating.", "um", "s_min"),
            Output("least_mass", "Least average mass of the coating.", "g/m**2", "m_min"),
            Output("utilization", "Least mass over measured mass.", "1", "U"),
            Output("service_life", "Years until the zinc is used up.", "1", "T"),
            Output("thickness_for_life", "Thickness that the target life needs.", "um", "s_r"),
            Output("mass_for_life", "Mass that the target life needs.", "g/m**2", "m_r"),
            Output("zinc_weight", "Weight of zinc on the surface.", "kg", "W_z"),
            Output("sample_size", "Parts to test from the lot.", "1"),
            Output("acceptance_number", "Failed parts allowed in the sample.", "1"),
            Output("measured_mass", "Mass from the measured thickness.", "g/m**2", "m_m", intermediate=True),
        ),
        formulas=(
            "m_min = table 1 (product, t)",
            "s = m/7047   (mm, g/m²)",
            "T = s/r",
            "s_r = r·T_r",
            "W_z = m·A",
        ),
        assumptions=(
            "Zinc is lost evenly, so the life is the thickness over the yearly loss.",
            "The least values of table 1 are for normal or rural air.",
        ),
        limitations=(
            "The corrosion rate is yours to choose; the standard has none. Marine and industrial air need thicker coatings "
            "by agreement.",
            "ISO 1461 and ASTM A123 have other thickness classes. They were not read and are not used.",
            "Not for sheet, wire, tubes and their fittings.",
            "The sample is not taken larger than the lot; this is an own rule.",
        ),
        sources=(IS_4759,),
        related=("mechanical/G-8601", "mechanical/G-8602", "mechanical/G-8605"),
        formula=_formula,
    )
)
