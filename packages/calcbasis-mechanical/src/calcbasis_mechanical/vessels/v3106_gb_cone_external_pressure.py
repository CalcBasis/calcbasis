"""mechanical/V-3106 — conical shells under external pressure, GB/T 150.3-2024 clauses 7.6.6.1 and 7.6.6.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v3010_gb_sphere_external_pressure import E_MOD, FACTOR_B, PRESSURE

CALC_ID = "mechanical/V-3106"

GB_7_6_6 = Source(
    title="GB/T 150.3-2024 Pressure vessels, Part 3: Design, clauses 7.6.6.1, 7.6.6.2 and 6.3.2",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition and restated here in our own words. The cone is checked as a "
    "cylinder (clause 6.3) with L_e/D_L in place of L/D_o and D_L/δ_ec in place of D_o/δ_e, where "
    "δ_ec = (δ_nc − C)·cos α. Equivalent length: formula (7-26) for a cone without knuckles or between two "
    "stiffening rings, (7-27) with a knuckle at the large end, (7-28) at the small end, (7-29) at both. "
    "Factor A is read from figure 6-2 (or its table) at those two ratios and is an input with no default; "
    "B is read from the chart of the material at A, or B = 2·A·E/3 to the left of the material line, formula "
    "(6-1), and [p] = B/(D_L/δ_ec), formula (6-2). Only D_L/δ_ec of at least 20 is covered; the rules for "
    "thicker cones (6.3.3) are not included. The reinforcement of the cone-to-cylinder junctions under "
    "external pressure (7.6.6.3 to 7.6.6.5) is not part of this calculation, and a cone under external "
    "pressure first has to meet the internal-pressure rules for its design conditions (7.6.1.3). The charts "
    "are not reproduced. The 2011 edition was not read.",
)


def equivalent_length(lx, d_large, d_small, alpha, r_large=0.0, t_knuckle=0.0, r_small=0.0) -> float:
    """Formulas (7-26) to (7-29); alpha in radians, a radius of zero means no knuckle at that end."""
    length = lx / 2.0 * (1.0 + d_small / d_large)
    if r_large:
        length += (r_large + t_knuckle) * math.sin(alpha)
    if r_small:
        length += r_small * d_small / d_large * math.sin(alpha)
    return length


def _formula(v, ctx):
    d_large, d_small, alpha = v["large_diameter"], v["small_diameter"], math.radians(v["half_apex_angle"])
    if d_small >= d_large:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the small diameter is not smaller than the large one. "
            "No result is returned.",
            hint="Check the two diameters.",
        )
    net = v["nominal_thickness"] - v["thickness_allowance"]
    if net <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the allowance C is not below the nominal thickness. No "
            "result is returned.",
            hint="Check the thickness and the allowance.",
        )
    r_large, r_small = v["large_knuckle_radius"] or 0.0, v["small_knuckle_radius"] or 0.0
    t_knuckle = 0.0
    if r_large:
        if v["large_knuckle_thickness"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a knuckle at the large end needs large_knuckle_thickness.",
                hint="Give the thickness δ_r of the large-end knuckle.",
            )
        t_knuckle = v["large_knuckle_thickness"]
    length = equivalent_length(v["axial_length"], d_large, d_small, alpha, r_large, t_knuckle, r_small)
    effective = net * math.cos(alpha)
    ratio = d_large / effective
    if ratio < 20.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: D_L/δ_ec = {ratio:.1f} is below 20, where clause 6.3.3 "
            "applies and is not covered here. No result is returned.",
            hint="This calculation covers thin cones only.",
        )
    a, e_mod = v["factor_a"], v["elastic_modulus"]
    elastic = 2.0 * a * e_mod / 3.0
    if v["factor_b"] is None:
        b = elastic
        ctx.warn(
            "elastic_range_assumed",
            f"No factor B was given, so B = 2·A·E/3 is used. That holds only where A = {a:.3g} lies to the left "
            "of the material's temperature line; otherwise read B from the chart and give it as an input.",
        )
    else:
        b = v["factor_b"]
        if b > elastic * (1.0 + 1.0e-6):
            ctx.warn(
                "factor_b_above_elastic_line",
                f"B = {b:.1f} MPa is above 2·A·E/3 = {elastic:.1f} MPa, the elastic line that bounds every "
                "chart: check the chart readings or the modulus.",
            )
    allowable = b / ratio
    out = {
        "allowable_external_pressure": allowable,
        "equivalent_length": length,
        "effective_thickness": effective,
        "length_ratio": length / d_large,
        "diameter_thickness_ratio": ratio,
    }
    if v["external_pressure"] is not None:
        out["pressure_ratio"] = v["external_pressure"] / allowable
        if v["external_pressure"] > allowable * (1.0 + 1.0e-9):
            ctx.warn(
                "external_pressure_exceeds_allowable",
                f"p_c = {v['external_pressure']:g} MPa is above [p] = {allowable:.4g} MPa: increase the "
                "thickness or shorten the cone with a stiffening ring, and repeat.",
            )
    return out


def _mm(name: str, text: str, symbol: str, required: bool = True, zero: bool = False) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=not zero)


register(
    Calculation(
        id=CALC_ID,
        name="Conical shell under external pressure (GB/T 150.3)",
        version="1.0.0",
        summary=(
            "Equivalent length and effective thickness of a conical shell under external pressure by GB/T "
            "150.3-2024 clause 7.6.6, the two ratios for reading factor A, and the allowable external pressure "
            "from A and the chart factor B."
        ),
        keywords=(
            "cone external pressure",
            "GB/T 150.3",
            "conical shell vacuum",
            "equivalent length of cone",
            "factor A",
            "factor B",
            "国标外压锥壳",
            "外压锥壳",
            "锥壳当量长度",
            "当量厚度",
            "许用外压力",
        ),
        inputs=(
            _mm("large_diameter", "Outside diameter D_L of the cone section at its large end.", "D_L"),
            _mm("small_diameter", "Outside diameter D_s of the cone section at its small end.", "D_s"),
            _mm("axial_length", "Axial length L_x of the cone section.", "L_x"),
            Param(
                "half_apex_angle",
                "Half apex angle α of the cone.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            _mm("nominal_thickness", "Nominal thickness δ_nc of the cone.", "δ_nc"),
            _mm("thickness_allowance", "Thickness allowance C (corrosion plus negative tolerance).", "C", zero=True),
            Param(
                "factor_a",
                "Factor A read from figure 6-2 at L_e/D_L and D_L/δ_ec; both ratios are in the result, so a first "
                "run with a trial value gives them.",
                unit="1",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.1,
            ),
            E_MOD,
            FACTOR_B,
            PRESSURE,
            _mm(
                "large_knuckle_radius", "Inside radius r of a knuckle at the large end (optional).", "r", required=False
            ),
            _mm(
                "large_knuckle_thickness",
                "Thickness δ_r of the large-end knuckle (with large_knuckle_radius).",
                "δ_r",
                required=False,
            ),
            _mm("small_knuckle_radius", "Radius r_s of a knuckle at the small end (optional).", "r_s", required=False),
        ),
        outputs=(
            Output("allowable_external_pressure", "Allowable external pressure.", "MPa", "[p]"),
            Output("equivalent_length", "Equivalent length of the cone.", "mm", "L_e"),
            Output("effective_thickness", "Equivalent effective thickness of the cone.", "mm", "δ_ec"),
            Output("length_ratio", "L_e/D_L, for reading A.", "1", "L_e/D_L"),
            Output("diameter_thickness_ratio", "D_L/δ_ec, for reading A.", "1", "D_L/δ_ec"),
            Output("pressure_ratio", "p_c over [p]; not above 1.", "1", "p_c/[p]"),
        ),
        formulas=(
            "L_e = (L_x/2)·(1 + D_s/D_L) + (r + δ_r)·sin α + r_s·(D_s/D_L)·sin α (knuckle terms where present)",
            "δ_ec = (δ_nc − C)·cos α",
            "[p] = B / (D_L/δ_ec), with B = 2·A·E^t/3 in the elastic range",
        ),
        assumptions=(
            "The cone section runs between two lines of support (junctions with cylinders or stiffening rings).",
            "Uniform external pressure; no added axial load.",
        ),
        limitations=(
            "Factor A and, outside the elastic range, factor B come from the charts of the standard, which are "
            "not included.",
            "D_L/δ_ec below 20 is not covered.",
            "The reinforcement of the junctions with the cylinders is not checked.",
        ),
        sources=(GB_7_6_6,),
        related=("mechanical/V-3010", "mechanical/V-3105", "mechanical/V-2207", "mechanical/V-3001"),
        formula=_formula,
    )
)
