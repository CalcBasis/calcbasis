"""mechanical/V-2109 — spherical cap heads (end and intermediate), GB/T 150.3-2024 clause 7.5."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2109"

GB_7_5 = Source(
    title="GB/T 150.3-2024 Pressure vessels, Part 3: Design, clause 7.5 (spherical cap heads)",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition and restated here in our own words. The cap itself is "
    "designed as a sphere of radius R_i (clause 5.4 for pressure on the concave side, clause 6.4 on the "
    "convex side). The reinforced edge of the head and the cylinder next to it have the thickness "
    "δ_r = Q·δ, formula (7-13), with δ the calculation thickness of the cylinder by formula (5-1) and Q read "
    "from figure 7-7 (end head), 7-8 (intermediate head, concave side) or 7-9 (intermediate head, convex "
    "side) at p_c/([σ]^t·φ) and R_i/D_i; where 2·δ/D_i is below 0.002, δ is taken as 0.001·D_i and Q is read "
    "at 0.002 (7.5.5). The reinforced lengths of head and cylinder are each at least √(2·D_i·δ_r). The "
    "figures are not reproduced: Q is an input with no default. For an intermediate head the governing "
    "combination of the pressures on the two sides applies. The 2011 edition (clause 5.5) was not read.",
)


def _formula(v, ctx):
    p, di, crown = v["design_pressure"], v["inside_diameter"], v["crown_radius"]
    f_head = v["head_allowable_stress"] * v["joint_efficiency"]
    f_shell = v["shell_allowable_stress"] * v["joint_efficiency"]
    if p > 0.4 * f_shell * (1.0 + 1.0e-12) or p > 0.6 * f_head * (1.0 + 1.0e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the pressure is above 0.4·[σ]^t·φ of the cylinder or "
            "0.6·[σ]^t·φ of the head, the limits of the shell formulas. No result is returned.",
            hint="Check the units of pressure and stress.",
        )
    if crown < 0.5 * di * (1.0 - 1.0e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a spherical cap of inside radius {crown:g} mm cannot span an inside diameter of {di:g} mm; "
            "the crown radius must be at least half the diameter. No result is returned.",
            hint="Check crown_radius and inside_diameter, and their units.",
        )
    ratio = crown / di
    if not 0.7 * (1.0 - 1.0e-9) <= ratio <= 1.0 + 1.0e-9:
        ctx.warn(
            "crown_radius_outside_charts",
            f"R_i/D_i = {ratio:.3g} is outside 0.7 to 1.0, the range of the curves for Q.",
        )
    shell = p * di / (2.0 * f_shell - p)
    abscissa = p / f_shell
    basis = shell
    if 2.0 * shell / di < 0.002:
        basis, abscissa = 0.001 * di, 0.002
        ctx.warn(
            "thin_shell_rule_applied",
            "2·δ/D_i is below 0.002: δ is taken as 0.001·D_i, and Q is to be read at an abscissa of 0.002.",
        )
    reinforced = v["factor_q"] * basis
    return {
        "reinforced_thickness": reinforced,
        "head_thickness": p * 2.0 * crown / (4.0 * f_head - p),
        "minimum_reinforced_length": math.sqrt(2.0 * di * reinforced),
        "shell_thickness": shell,
        "chart_abscissa": abscissa,
        "radius_ratio": ratio,
    }


def _positive(name: str, text: str, unit: str, symbol: str, **more) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Spherical cap head and its reinforced edge (GB/T 150.3)",
        version="1.1.0",
        summary=(
            "Thickness of a spherical cap head used as an end head or as an intermediate head between two "
            "chambers, by GB/T 150.3-2024 clause 7.5: the cap as a sphere, the reinforced edge δ_r = Q·δ with "
            "Q from the figures of the standard, and the minimum reinforced length."
        ),
        keywords=(
            "spherical cap head",
            "dished cover without knuckle",
            "intermediate head",
            "GB/T 150.3",
            "reinforced edge factor Q",
            "球冠形封头",
            "无折边球形封头",
            "中间封头",
            "加强段厚度",
            "系数Q",
        ),
        inputs=(
            _positive("design_pressure", "Calculation pressure p_c on the governing side.", "MPa", "p_c"),
            _positive("inside_diameter", "Inside diameter of the cylinder.", "mm", "D_i"),
            _positive("crown_radius", "Inside radius of the spherical cap, usually 0.7 to 1.0 times D_i.", "mm", "R_i"),
            _positive("head_allowable_stress", "Allowable stress [σ]^t of the head material.", "MPa", "[σ]^t"),
            _positive("shell_allowable_stress", "Allowable stress [σ]_c^t of the cylinder material.", "MPa", "[σ]_c^t"),
            _positive("joint_efficiency", "Welded joint coefficient φ.", "1", "φ", hard_max=1.0),
            Param(
                "factor_q",
                "Factor Q read from figure 7-7, 7-8 or 7-9 of the standard at the chart abscissa and R_i/D_i. No "
                "default.",
                unit="1",
                symbol="Q",
                hard_min=1.0,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("reinforced_thickness", "Calculation thickness of the reinforced edge.", "mm", "δ_r"),
            Output("head_thickness", "Calculation thickness of the cap for pressure on the concave side.", "mm", "δ_h"),
            Output("minimum_reinforced_length", "Minimum length of each reinforced part.", "mm", "L_min"),
            Output("shell_thickness", "Calculation thickness of the cylinder.", "mm", "δ", intermediate=True),
            Output("chart_abscissa", "p_c/([σ]_c^t·φ), at which Q is read.", "1", "x_Q", intermediate=True),
            Output("radius_ratio", "R_i/D_i.", "1", "R_i/D_i", intermediate=True),
        ),
        formulas=(
            "δ_h = p_c·2·R_i/(4·[σ]^t·φ − p_c)",
            "δ = p_c·D_i/(2·[σ]_c^t·φ − p_c);  δ = 0.001·D_i where 2·δ/D_i < 0.002",
            "δ_r = Q·δ,  L_min = √(2·D_i·δ_r)",
        ),
        assumptions=(
            "Q was read for the right figure: end head, or intermediate head with the concave or the convex side "
            "under pressure.",
            "The joint between head and cylinder is a full-penetration T joint.",
        ),
        limitations=(
            "Pressure on the convex side: the cap and the reinforced edge must also satisfy the sphere under "
            "external pressure (V-3105).",
            "Q is not computed here.",
        ),
        sources=(GB_7_5,),
        related=("mechanical/V-2108", "mechanical/V-3105", "mechanical/V-2007", "mechanical/V-2103"),
        formula=_formula,
    )
)
