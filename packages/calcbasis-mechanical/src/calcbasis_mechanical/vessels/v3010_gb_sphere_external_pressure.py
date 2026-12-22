"""mechanical/V-3010 — spherical shell under external pressure, GB/T 150.3-2024 clause 6.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-3010"

GB_6_4 = Source(
    title="GB/T 150.3-2024 Pressure vessels, Part 3: Design, clause 6.4 (spherical shells under external "
    "pressure) with formula (6-1) of clause 6.3.2.2",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition and restated here in our own words. Factor "
    "A = 0.125/(R_o/δ_e), formula (6-5); factor B is read at A from the chart of the material (figures 6-3 to "
    "6-14, chosen by table 6-1), taking the right-hand end of the temperature line where A lies beyond it and "
    "B = 2·A·E^t/3, formula (6-1), where A lies to the left of the line; the allowable pressure is "
    "[p] = B/(R_o/δ_e), formula (6-6), and must be at least p_c. The charts and their tables of values are "
    "not reproduced: B is an input, and without it formula (6-1) is used and a note says so. The 2011 "
    "edition (clause 4.4) was not read, so differences between the editions are not known.",
)


def evaluate(radius: float, t: float, e_mod: float, factor_b: float | None, pressure: float | None, ctx) -> dict:
    """Shared with the head calculation (V-3105): radius and t in mm, E, B and pressure in MPa."""
    if t >= radius:
        raise CalcError(
            "invalid_value",
            f"The thickness ({t:g} mm) is not less than the outside radius ({radius:g} mm): no such shell "
            "exists. No result is returned.",
            hint="Check the units, and whether a diameter was given as the radius.",
        )
    ratio = radius / t
    factor_a = 0.125 / ratio
    elastic = 2.0 * factor_a * e_mod / 3.0 / ratio
    out = {"factor_a": factor_a, "radius_thickness_ratio": ratio, "elastic_pressure": elastic}
    if factor_b is None:
        allowable = elastic
        ctx.warn(
            "elastic_range_assumed",
            f"No factor B was given, so B = 2·A·E/3 is used. That holds only where A = {factor_a:.3g} lies to "
            "the left of the material's temperature line; otherwise read B from the chart and give it as an "
            "input.",
        )
    else:
        allowable = factor_b / ratio
        if factor_b > 2.0 * factor_a * e_mod / 3.0 * (1.0 + 1.0e-6):
            ctx.warn(
                "factor_b_above_elastic_line",
                f"B = {factor_b:.1f} MPa is above 2·A·E/3 = {2.0 * factor_a * e_mod / 3.0:.1f} MPa, the "
                "elastic line that bounds every chart: check the chart reading or the modulus.",
            )
    out["allowable_external_pressure"] = allowable
    if pressure is not None:
        out["pressure_ratio"] = pressure / allowable
        if pressure > allowable * (1.0 + 1.0e-9):
            ctx.warn(
                "external_pressure_exceeds_allowable",
                f"p_c = {pressure:g} MPa is above [p] = {allowable:.4g} MPa: increase the thickness and repeat.",
            )
    return out


E_MOD = Param(
    "elastic_modulus",
    "Modulus of elasticity E^t at the design temperature.",
    unit="MPa",
    symbol="E^t",
    hard_min=1000.0,
    hard_max=500000.0,
)
FACTOR_B = Param(
    "factor_b",
    "Factor B read from the chart of the material at A and the design temperature (optional; without it "
    "B = 2·A·E/3 is used).",
    unit="MPa",
    symbol="B",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
THICKNESS = Param(
    "effective_thickness",
    "Effective thickness δ_e (nominal less corrosion allowance and negative tolerance).",
    unit="mm",
    symbol="δ_e",
    hard_min=0.0,
    hard_min_exclusive=True,
)
PRESSURE = Param(
    "external_pressure",
    "Calculation external pressure p_c, for the check against [p] (optional).",
    unit="MPa",
    symbol="p_c",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
OUTPUTS = (
    Output("allowable_external_pressure", "Allowable external pressure.", "MPa", "[p]"),
    Output("factor_a", "External pressure strain factor A.", "1", "A"),
    Output("pressure_ratio", "p_c over [p]; not above 1.", "1", "p_c/[p]"),
    Output("elastic_pressure", "[p] with B = 2·A·E/3.", "MPa", "[p]_e", intermediate=True),
    Output("radius_thickness_ratio", "R_o/δ_e.", "1", "R_o/δ_e", intermediate=True),
)


def _formula(v, ctx):
    return evaluate(
        v["outside_radius"], v["effective_thickness"], v["elastic_modulus"], v["factor_b"], v["external_pressure"], ctx
    )


register(
    Calculation(
        id=CALC_ID,
        name="Spherical shell under external pressure (GB/T 150.3)",
        version="1.1.0",
        summary=(
            "Factor A and the allowable external pressure of a spherical shell by GB/T 150.3-2024 clause 6.4, "
            "from the chart factor B or, to the left of the material line, from B = 2·A·E/3, with the check "
            "against the calculation pressure."
        ),
        keywords=(
            "external pressure sphere",
            "GB/T 150.3",
            "GB 150 external pressure",
            "factor A",
            "factor B",
            "vacuum sphere",
            "国标外压球壳",
            "外压球壳",
            "许用外压力",
            "外压应变系数",
            "外压应力系数",
        ),
        inputs=(
            Param(
                "outside_radius",
                "Outside radius of the spherical shell.",
                unit="mm",
                symbol="R_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            THICKNESS,
            E_MOD,
            FACTOR_B,
            PRESSURE,
        ),
        outputs=OUTPUTS,
        formulas=("A = 0.125/(R_o/δ_e)", "[p] = B/(R_o/δ_e);  B = 2·A·E^t/3 to the left of the material line"),
        assumptions=("The shell meets the fabrication tolerances of GB/T 150.4 for vessels under external pressure.",),
        limitations=(
            "The material charts are not included; B beyond the elastic line must be read from the standard.",
            "Heads under external pressure use an equivalent radius (V-3105).",
        ),
        sources=(GB_6_4,),
        related=("mechanical/V-3105", "mechanical/V-3003", "mechanical/V-2007", "mechanical/V-3013"),
        formula=_formula,
    )
)
