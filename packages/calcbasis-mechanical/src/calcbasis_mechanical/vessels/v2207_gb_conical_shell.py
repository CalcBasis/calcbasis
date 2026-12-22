"""mechanical/V-2207 — conical shells under internal pressure, GB/T 150.3-2024 clause 7.6 (7.6.3 to 7.6.5)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2207"

GB_7_6 = Source(
    title="GB/T 150.3-2024 Pressure vessels, Part 3: Design, clause 7.6 (conical heads), 7.6.1 to 7.6.5",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition and restated here in our own words. Cone: formula (7-14) with "
    "the inside diameter at the large end. Large end without a knuckle: whether the junction needs a thicker "
    "section is read from figure 7-13 (always above a half apex angle of 31.5°); if it does, cone and cylinder "
    "get δ_r = Q_1·δ, formula (7-15), over lengths of √(2·D_iL·δ_r/cos α) and √(2·D_iL·δ_r). Small end "
    "without a knuckle: figure 7-15 and δ_r = Q_2·δ, formula (7-16), with the same lengths on D_is. Where "
    "δ/R is below 0.001, δ_r = 0.001·Q·R with Q read at an abscissa of 0.001. Large end with a knuckle: the "
    "larger of formulas (7-24) and (7-25), the second being (7-14) at the cone diameter where the knuckle "
    "ends, which is then reported as the cone thickness; the factors K and f are tabulated in tables 7-6 and 7-7 and are "
    "computed here from f = [1 − 2·(r/D_iL)·(1 − cos α)]/(2·cos α) and K = f·[3 + √(f·D_iL/r)]/4, which "
    "reproduces every entry of both tables that was compared (eight of K, four of f) to four figures; the "
    "expression for K is our reading of the table, the standard prints only the table. Small end with a "
    "knuckle: formula (7-16) with Q_2 from figure 7-16 up to 45° and figure 7-17 above, over lengths of "
    "√(D_is·δ_r/cos α) and √(D_is·δ_r). Table 7-4: a knuckle is required at either end above 45°, cones above "
    "60° are outside the clause, and between 30° and 45° a large end without a knuckle needs a ground, fully "
    "examined full-penetration weld. Clause 7.6.1.3: a knuckle or reinforced section is not thinner than the "
    "cone and not thinner than 0.15 % of the cylinder inside diameter. The figures are not reproduced: Q_1 "
    "and Q_2 are inputs with no default. The reinforcement by area under added axial loads (7.6.4.3) and "
    "external pressure (7.6.6) are not part of this calculation. The 2011 edition (clause 5.6) was not read.",
)


def knuckle_factors(angle: float, radius_ratio: float) -> tuple[float, float]:
    """K of table 7-6 and f of table 7-7 for a half apex angle in radians and r/D_iL."""
    f = (1.0 - 2.0 * radius_ratio * (1.0 - math.cos(angle))) / (2.0 * math.cos(angle))
    return f * (3.0 + math.sqrt(f / radius_ratio)) / 4.0, f


def _need(v, name: str, why: str) -> float:
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: {why} needs {name}.", hint=f"Give {name}.")
    return v[name]


def _junction(q: float, p: float, f: float, diameter: float, ctx, end: str) -> tuple[float, float, float]:
    shell = p * diameter / (2.0 * f - p)
    radius = (diameter + shell) / 2.0
    if shell / radius < 0.001:
        ctx.warn(
            f"{end}_end_thin_shell_rule",
            f"δ/R at the {end} end is below 0.001: δ_r = 0.001·Q·R, and Q is to be read at an abscissa of 0.001.",
        )
        return 0.001 * q * radius, shell, 0.001
    return q * shell, shell, p / f


def _formula(v, ctx):
    p, f = v["design_pressure"], v["allowable_stress"] * v["joint_efficiency"]
    alpha = math.radians(v["half_apex_angle"])
    large, small = v["large_end_diameter"], v["small_end_diameter"]
    if p > 0.4 * f * (1.0 + 1.0e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the pressure is above 0.4·[σ]^t·φ, the limit of the "
            "shell formula. No result is returned.",
            hint="Check the units of pressure and stress.",
        )
    if small is not None and small >= large:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the small end is not smaller than the large end. No "
            "result is returned.",
            hint="Check the two diameters.",
        )
    degrees = v["half_apex_angle"]
    cone = p * large / (2.0 * f - p) / math.cos(alpha)
    out = {"cone_thickness": cone}
    floor = max(cone, 0.0015 * large)

    if v["large_end"] == "knuckle":
        radius = _need(v, "large_knuckle_radius", "a large end with a knuckle")
        ratio = radius / large
        if not 0.10 * (1.0 - 1.0e-9) <= ratio <= 0.50 * (1.0 + 1.0e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: r/D_iL = {ratio:.3g} is outside 0.10 to 0.50, the "
                "range of the tables of K and f (and a knuckle is to be at least 10 % of D_iL). No result is "
                "returned.",
                hint="Check the knuckle radius.",
            )
        k, f_cone = knuckle_factors(alpha, ratio)
        knuckle = k * p * large / (2.0 * f - 0.5 * p)
        adjoining = f_cone * p * large / (f - 0.5 * p)
        out.update(knuckle_factor=k, cone_factor=f_cone, knuckle_thickness=knuckle, adjoining_cone_thickness=adjoining)
        # (7-25) is (7-14) with the cone diameter at the end of the knuckle, D_c = D_iL − 2·r·(1 − cos α)
        cone = out["cone_thickness"] = adjoining
        out["large_end_thickness"] = max(knuckle, adjoining, 0.0015 * large)
        if radius < 3.0 * out["large_end_thickness"]:
            ctx.warn("knuckle_radius_below_minimum", "The knuckle radius is to be at least 3 times its thickness.")
    else:
        if degrees > 45.0:
            ctx.warn("knuckle_required", "Above 45° the large end is to have a knuckle (table 7-4).")
        elif degrees > 30.0:
            ctx.warn(
                "large_end_weld_requirements",
                "Between 30° and 45° a large end without a knuckle needs a full-penetration weld ground to a "
                "radius of at least δ_r on both surfaces and examined 100 % (table 7-4).",
            )
        if v["factor_q1"] is not None:
            thick, shell, abscissa = _junction(v["factor_q1"], p, f, large, ctx, "large")
            thick = max(thick, floor)
            out.update(large_end_thickness=thick, large_cylinder_thickness=shell, large_chart_abscissa=abscissa)
            out["large_cone_length"] = math.sqrt(2.0 * large * thick / math.cos(alpha))
            out["large_cylinder_length"] = math.sqrt(2.0 * large * thick)
        else:
            out["large_end_thickness"] = cone
            out["large_chart_abscissa"] = p / f
            if degrees > 31.5:
                ctx.warn(
                    "large_end_reinforcement_required",
                    "Above 31.5° the large-end junction always needs a thicker section: read Q_1 from figure "
                    "7-14 and give factor_q1.",
                )
            else:
                ctx.warn(
                    "large_end_reinforcement_not_judged",
                    f"Whether the large-end junction needs a thicker section is read from figure 7-13 at "
                    f"p_c/([σ]^t·φ) = {p / f:.4g} and α = {degrees:g}°; if it does, give factor_q1.",
                )

    if small is not None:
        kind = _need(v, "small_end", "a small end")
        if kind == "plain" and degrees > 45.0:
            ctx.warn("knuckle_required", "Above 45° the small end is to have a knuckle (table 7-4).")
        if v["factor_q2"] is not None:
            thick, shell, abscissa = _junction(v["factor_q2"], p, f, small, ctx, "small")
            thick = max(thick, cone, 0.0015 * small)
            out.update(small_end_thickness=thick, small_cylinder_thickness=shell, small_chart_abscissa=abscissa)
            factor = 2.0 if kind == "plain" else 1.0
            out["small_cone_length"] = math.sqrt(factor * small * thick / math.cos(alpha))
            out["small_cylinder_length"] = math.sqrt(factor * small * thick)
        else:
            out["small_chart_abscissa"] = p / f
            if kind == "knuckle":
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a small end with a knuckle needs factor_q2.",
                    hint="Read Q_2 from figure 7-16 (up to 45°) or 7-17 and give factor_q2.",
                )
            ctx.warn(
                "small_end_reinforcement_not_judged",
                f"Whether the small-end junction needs a thicker section is read from figure 7-15 at "
                f"p_c/([σ]^t·φ) = {p / f:.4g} and α = {degrees:g}° (it does above about 6°); if it does, give "
                "factor_q2.",
            )
    return out


def _mm(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


def _factor(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="1", symbol=symbol, required=False, hard_min=1.0, hard_max=7.0)


register(
    Calculation(
        id=CALC_ID,
        name="Conical shell and its junctions under internal pressure (GB/T 150.3)",
        version="1.0.0",
        summary=(
            "Thickness of a conical shell by GB/T 150.3-2024 clause 7.6: the cone, a large end with a knuckle "
            "(factors K and f) or with a reinforced section Q_1·δ, and a small end with a reinforced section "
            "Q_2·δ, with the minimum lengths of the reinforced sections."
        ),
        keywords=(
            "conical shell",
            "GB/T 150.3",
            "GB 150 cone",
            "toriconical",
            "cone cylinder junction",
            "reducer thickness",
            "国标锥壳",
            "锥形封头",
            "折边锥壳",
            "锥壳大端",
            "锥壳小端",
            "加强段",
        ),
        inputs=(
            Param(
                "design_pressure",
                "Calculation pressure p_c.",
                unit="MPa",
                symbol="p_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress",
                "Allowable stress [σ]^t at the design temperature (the lowest of cone, knuckle and cylinders).",
                unit="MPa",
                symbol="[σ]^t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joint_efficiency",
                "Welded joint efficiency φ.",
                unit="1",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "half_apex_angle",
                "Half apex angle α of the cone.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            _mm("large_end_diameter", "Inside diameter D_iL at the large end.", "D_iL"),
            Param(
                "large_end",
                "Large end: plain (cone welded to the cylinder) or knuckle.",
                kind="choice",
                choices=("plain", "knuckle"),
            ),
            _mm("large_knuckle_radius", "Inside radius r of the large-end knuckle.", "r", required=False),
            _factor("factor_q1", "Q_1 read from figure 7-14, where the large-end junction needs it (optional).", "Q_1"),
            _mm("small_end_diameter", "Inside diameter D_is at the small end (optional).", "D_is", required=False),
            Param(
                "small_end",
                "Small end: plain or knuckle (needed with small_end_diameter).",
                kind="choice",
                choices=("plain", "knuckle"),
                required=False,
            ),
            _factor("factor_q2", "Q_2 read from figure 7-16 or 7-17, where the small end needs it (optional).", "Q_2"),
        ),
        outputs=(
            Output("cone_thickness", "Calculation thickness of the cone.", "mm", "δ_c"),
            Output("large_end_thickness", "Calculation thickness of the large-end knuckle or section.", "mm", "δ_rL"),
            Output("small_end_thickness", "Calculation thickness of the small-end reinforced section.", "mm", "δ_rs"),
            Output("large_cone_length", "Minimum reinforced length on the cone, large end.", "mm", "L_1L"),
            Output("large_cylinder_length", "Minimum reinforced length on the cylinder, large end.", "mm", "L_L"),
            Output("small_cone_length", "Minimum reinforced length on the cone, small end.", "mm", "L_1s"),
            Output("small_cylinder_length", "Minimum reinforced length on the cylinder, small end.", "mm", "L_s"),
            Output("knuckle_thickness", "Knuckle by formula (7-24).", "mm", "δ_K", intermediate=True),
            Output("adjoining_cone_thickness", "Cone next to the knuckle, (7-25).", "mm", "δ_f", intermediate=True),
            Output("knuckle_factor", "Factor K.", "1", "K", intermediate=True),
            Output("cone_factor", "Factor f.", "1", "f", intermediate=True),
            Output("large_cylinder_thickness", "Cylinder at the large end, (5-1).", "mm", "δ_L", intermediate=True),
            Output("small_cylinder_thickness", "Cylinder at the small end, (5-1).", "mm", "δ_s", intermediate=True),
            Output("large_chart_abscissa", "Abscissa for figures 7-13 and 7-14.", "1", "x_1", intermediate=True),
            Output("small_chart_abscissa", "Abscissa for figures 7-15 to 7-17.", "1", "x_2", intermediate=True),
        ),
        formulas=(
            "δ_c = p_c·D_iL / (2·[σ]^t·φ − p_c) / cos α",
            "δ_r = max(Q·δ, δ_c, 0.0015·D_i), with δ = p_c·D_i / (2·[σ]^t·φ − p_c) of the cylinder at that end",
            "knuckle: δ_r = max[ K·p_c·D_iL / (2·[σ]^t·φ − 0.5·p_c), f·p_c·D_iL / ([σ]^t·φ − 0.5·p_c) ]",
            "f = [1 − 2·(r/D_iL)·(1 − cos α)] / (2·cos α), K = f·[3 + √(f·D_iL/r)] / 4",
            "L_1 = √(2·D_i·δ_r / cos α), L = √(2·D_i·δ_r); with a small-end knuckle without the factor 2",
        ),
        assumptions=(
            "Internal pressure only; no added axial force or moment at the junctions.",
            "One allowable stress and joint efficiency for cone, knuckle and cylinders.",
            "The mid-surface radius used for the δ/R < 0.001 rule is (D_i + δ)/2.",
        ),
        limitations=(
            "Q_1 and Q_2, and the judgement whether a junction needs a thicker section, come from the figures "
            "of the standard, which are not included.",
            "Half apex angles above 60° are outside the clause.",
            "Thicknesses are calculation thicknesses: add corrosion allowance and tolerances.",
        ),
        sources=(GB_7_6,),
        related=("mechanical/V-2201", "mechanical/V-2007", "mechanical/V-2108"),
        formula=_formula,
    )
)
