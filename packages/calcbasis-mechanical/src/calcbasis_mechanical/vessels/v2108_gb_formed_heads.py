"""mechanical/V-2108 — ellipsoidal and torispherical heads under internal pressure, GB/T 150.3-2024 7.3 and 7.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2108"

GB_7 = Source(
    title="GB/T 150.3-2024 Pressure vessels, Part 3: Design, clauses 7.3.2 (ellipsoidal heads) and 7.4.2 "
    "(torispherical heads) with pressure on the concave side",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition and restated here in our own words. Strength: formulas (7-1) "
    "and (7-7) with the shape factors K = [2 + (D_i/(2·h_i))²]/6 and M = [3 + √(R_i/r)]/4, and the maximum "
    "allowable working pressures (7-5) and (7-11). Buckling of the knuckle under internal pressure: the "
    "head may buckle where D_i/(2·h_i) is on or above 1640·(D_i/δ_e)^(−1.414) + 1.48 (figure 7-4), or "
    "R_i/r on or above 4.6×10⁵·(D_i/δ_e)^(−2.1) + 2.17 (figure 7-5); the thickness against buckling is then "
    "either the analytical value, formulas (7-3) and (7-9), or the empirical one, formulas (7-4) and (7-10), "
    "and the working pressure is also limited by (7-6) or (7-12). The shape limits of 7.4.1 are given as "
    "notes. The outside-diameter forms (7-2) and (7-8) are not included. Difference from the 2011 edition: "
    "that edition (clauses 5.3 and 5.4, not read; from memory) had no buckling judgement and instead "
    "required a minimum effective thickness of 0.15 % or 0.30 % of D_i depending on K (above 1) or M (above "
    "1.34); the 2024 edition keeps the two percentages only as the empirical alternative, with the limits "
    "moved to D_i/(2·h_i) = 2 and R_i/r = 5.5, and applies them only where the figure shows that buckling "
    "is possible.",
)

SHAPES = ("ellipsoidal", "torispherical")


def may_buckle(shape: str, parameter: float, diameter_ratio: float) -> bool:
    """parameter is D_i/(2·h_i) or R_i/r; diameter_ratio is D_i/δ_e."""
    if shape == "ellipsoidal":
        limit = 1640.0 * diameter_ratio**-1.414 + 1.48
    else:
        limit = 4.6e5 * diameter_ratio**-2.1 + 2.17
    return parameter >= limit * (1.0 - 1.0e-12)


def _need(v, name: str, shape: str) -> float:
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: a {shape} head needs {name}.", hint=f"Give {name}.")
    return v[name]


def _formula(v, ctx):
    shape = v["head_shape"]
    p, di = v["design_pressure"], v["inside_diameter"]
    f = v["allowable_stress"] * v["joint_efficiency"]
    rel, te = v["yield_strength"], v["effective_thickness"]
    if shape == "ellipsoidal":
        ratio = _need(v, "diameter_depth_ratio", shape)
        if not 1.0 <= ratio <= 2.6:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: D_i/(2·h_i) = {ratio:g} is outside 1.0 to 2.6, the "
                "range of the shape factor K. No result is returned.",
                hint="The standard head has a ratio of 2.",
            )
        shape_factor, length, parameter = (2.0 + ratio**2) / 6.0, di, ratio
        empirical = (0.0015 if ratio <= 2.0 else 0.003) * di
    else:
        crown, knuckle = _need(v, "crown_radius", shape), _need(v, "knuckle_radius", shape)
        if crown < 0.5 * di * (1.0 - 1.0e-9) or knuckle >= 0.5 * di:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a torispherical head with a crown radius of {crown:g} mm and a knuckle radius of "
                f"{knuckle:g} mm cannot close a {di:g} mm diameter: the crown radius must be at least half the "
                "inside diameter and the knuckle radius less than half of it. No result is returned.",
                hint="Check the radii and the diameter, and their units.",
            )
        parameter = crown / knuckle
        if not 1.0 <= parameter <= 10.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: R_i/r = {parameter:g} is outside 1 to 10, the range "
                "of the shape factor M. No result is returned.",
                hint="Check the crown and knuckle radii.",
            )
        shape_factor, length = (3.0 + math.sqrt(parameter)) / 4.0, crown
        empirical = (0.0015 if parameter <= 5.5 else 0.003) * di
        if crown > di * (1.0 + 1.0e-9):
            ctx.warn("crown_radius_above_diameter", "The crown radius is not to exceed the inside diameter (7.4.1).")
        if knuckle < 0.1 * di * (1.0 - 1.0e-9):
            ctx.warn("knuckle_radius_below_minimum", "The knuckle radius is to be at least 10 % of D_i (7.4.1).")
    if p >= 2.0 * f:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the pressure is not below 2·[σ]^t·φ. No result is returned.",
            hint="Check the units of pressure and stress.",
        )
    strength = shape_factor * p * length / (2.0 * f - 0.5 * p)
    out = {"strength_thickness": strength, "shape_factor": shape_factor}

    def analytical(pressure: float) -> float:
        if shape == "ellipsoidal":
            return di * (pressure / (23.0 * rel) * parameter**1.93) ** 0.77
        return di * (pressure / (120.0 * rel) * (crown / di) ** 1.32 / (knuckle / di) ** 0.47) ** 0.6

    judged_with = te if te is not None else strength
    buckles = may_buckle(shape, parameter, di / judged_with)
    out["buckling_possible"] = 1.0 if buckles else 0.0
    required = strength
    if buckles:
        out["empirical_buckling_thickness"] = empirical
        if rel is not None:
            out["buckling_thickness"] = analytical(p)
            required = max(strength, out["buckling_thickness"])
            how = "the analytical thickness against buckling"
        else:
            required = max(strength, empirical)
            how = "the empirical thickness against buckling (give yield_strength for the analytical one)"
        ctx.warn(
            "internal_pressure_buckling_possible",
            f"With D_i/δ_e = {di / judged_with:.0f} the knuckle may buckle under internal pressure; the required "
            f"thickness includes {how}."
            + (
                "" if te is not None else " The judgement used the strength thickness; repeat with effective_thickness."
            ),
        )
    out["required_thickness"] = required
    if te is not None:
        if shape == "torispherical" and knuckle < 3.0 * te:
            ctx.warn(
                "knuckle_radius_below_minimum",
                "The knuckle radius is to be at least 3 times the head thickness (7.4.1).",
            )
        allowable = 2.0 * f * te / (shape_factor * length + 0.5 * te)
        if buckles and rel is not None:
            if shape == "ellipsoidal":
                limit = 23.0 * rel * (te / di) ** 1.29 * parameter**-1.93
            else:
                limit = 120.0 * rel * (te / di) ** 1.67 * (crown / di) ** -1.32 * (knuckle / di) ** 0.47
            out["buckling_pressure_limit"] = limit
            allowable = min(allowable, limit)
        elif buckles:
            ctx.warn(
                "buckling_pressure_not_checked",
                "The working pressure is from strength only: give yield_strength for the buckling limit.",
            )
        out["maximum_allowable_pressure"] = allowable
        if te < required * (1.0 - 1.0e-9):
            ctx.warn("thickness_below_required", f"δ_eh = {te:g} mm is below the required {required:.2f} mm.")
    return out


def _positive(name: str, text: str, unit: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Ellipsoidal and torispherical heads, internal pressure (GB/T 150.3)",
        version="1.1.0",
        summary=(
            "Thickness of an ellipsoidal or torispherical head under internal pressure by GB/T 150.3-2024: "
            "strength with the shape factor K or M, the judgement whether the knuckle may buckle, the thickness "
            "against buckling and the maximum allowable working pressure."
        ),
        keywords=(
            "GB/T 150.3 head thickness",
            "GB 150 ellipsoidal head",
            "GB 150 torispherical head",
            "shape factor K",
            "shape factor M",
            "knuckle buckling internal pressure",
            "国标椭圆封头",
            "国标碟形封头",
            "封头形状系数",
            "封头内压屈曲",
            "封头最小有效厚度",
        ),
        inputs=(
            Param("head_shape", "Shape of the head.", kind="choice", choices=SHAPES),
            _positive("design_pressure", "Calculation pressure p_c.", "MPa", "p_c"),
            _positive("allowable_stress", "Allowable stress [σ]^t of the head material.", "MPa", "[σ]^t"),
            Param(
                "joint_efficiency",
                "Welded joint coefficient φ.",
                unit="1",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            _positive("inside_diameter", "Inside diameter of the head.", "mm", "D_i"),
            _positive(
                "diameter_depth_ratio",
                "D_i/(2·h_i) of an ellipsoidal head; 2 for the standard head.",
                "1",
                "D_i/(2·h_i)",
                required=False,
            ),
            _positive("crown_radius", "Inside crown radius of a torispherical head.", "mm", "R_i", required=False),
            _positive("knuckle_radius", "Inside knuckle radius of a torispherical head.", "mm", "r", required=False),
            _positive(
                "yield_strength",
                "Yield strength R_eL^t of the head material at design temperature, for the analytical buckling "
                "thickness (optional).",
                "MPa",
                "R_eL^t",
                required=False,
            ),
            _positive(
                "effective_thickness",
                "Effective thickness δ_eh of the chosen head, for the buckling judgement and [p_w] (optional).",
                "mm",
                "δ_eh",
                required=False,
            ),
        ),
        outputs=(
            Output("required_thickness", "Calculation thickness δ_h of the head.", "mm", "δ_h"),
            Output("maximum_allowable_pressure", "Maximum allowable working pressure.", "MPa", "[p_w]"),
            Output("strength_thickness", "Thickness for strength.", "mm", "δ_c"),
            Output("buckling_thickness", "Analytical thickness against buckling.", "mm", "δ_b"),
            Output("empirical_buckling_thickness", "Empirical thickness against buckling.", "mm", "δ_b,emp"),
            Output("buckling_pressure_limit", "Pressure limit against buckling.", "MPa", "[p_w]_b"),
            Output("buckling_possible", "1 where the knuckle may buckle, else 0.", "1", "n_b"),
            Output("shape_factor", "K (ellipsoidal) or M (torispherical).", "1", "K", intermediate=True),
        ),
        formulas=(
            "δ_c = K·p_c·D_i/(2·[σ]^t·φ − 0.5·p_c),  K = [2 + (D_i/(2·h_i))²]/6   (ellipsoidal)",
            "δ_c = M·p_c·R_i/(2·[σ]^t·φ − 0.5·p_c),  M = [3 + √(R_i/r)]/4   (torispherical)",
            "buckling possible if D_i/(2·h_i) ≥ 1640·(D_i/δ_e)^(−1.414) + 1.48, or R_i/r ≥ 4.6×10⁵·(D_i/δ_e)^(−2.1) + 2.17",
            "δ_b = D_i·[p_c/(23·R_eL^t)·(D_i/(2·h_i))^1.93]^0.77;  or δ_b ≥ 0.0015·D_i (D_i/(2·h_i) ≤ 2), 0.0030·D_i (above)",
            "δ_b = D_i·[p_c/(120·R_eL^t)·(R_i/D_i)^1.32/(r/D_i)^0.47]^0.6;  or δ_b ≥ 0.0015·D_i (R_i/r ≤ 5.5), 0.0030·D_i (above)",
            "[p_w] = 2·[σ]^t·φ·δ_eh/(K·D_i + 0.5·δ_eh)  or  2·[σ]^t·φ·δ_eh/(M·R_i + 0.5·δ_eh)",
            "[p_w] ≤ 23·R_eL^t·(δ_eh/D_i)^1.29·(D_i/(2·h_i))^(−1.93)  or  120·R_eL^t·(δ_eh/D_i)^1.67·(R_i/D_i)^(−1.32)·(r/D_i)^0.47",
        ),
        assumptions=(
            "Without effective_thickness the buckling judgement uses the strength thickness.",
            "Where buckling is possible the analytical thickness is used when the yield strength is given, "
            "otherwise the empirical one; the standard allows either.",
        ),
        limitations=(
            "Inside-diameter formulas only.",
            "Forming thinning, corrosion allowance and the straight flange are not included (V-1003).",
            "Pressure on the convex side is V-3105.",
        ),
        sources=(GB_7,),
        related=("mechanical/V-2101", "mechanical/V-2102", "mechanical/V-2007", "mechanical/V-3105"),
        formula=_formula,
    )
)
