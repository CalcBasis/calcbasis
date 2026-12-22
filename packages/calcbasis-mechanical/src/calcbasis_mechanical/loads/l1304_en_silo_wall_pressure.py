"""mechanical/L-1304 — symmetrical loads on silo walls, EN 1991-4 5.2 and 5.3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-1304"


def _discharge(v, slenderness: float) -> tuple[float, float]:
    """C_h and C_w."""
    if v["unloading"] == "from_top":
        return 1.0, 1.0
    c_s = 1.0 if slenderness >= 2.0 else max(slenderness - 1.0, 0.0)
    if v["assessment_class"] == "2_or_3":
        return 1.0 + 0.15 * c_s, 1.0 + 0.10 * c_s
    if slenderness <= 1.0:
        return 1.0, 1.0
    if v["patch_load_factor"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: class 1 needs patch_load_factor.",
            hint="C_op of the stored solid, EN 1991-4 Table E.1.",
        )
    e = v["eccentricity"] / v["diameter"]
    c_op = v["patch_load_factor"]
    return 1.0 + (0.15 + 1.5 * (1.0 + 0.4 * e) * c_op) * c_s, 1.0 + 0.4 * (1.0 + 1.4 * e) * c_s


def _formula(v, ctx):
    d, h = v["diameter"], v["solid_height"]
    slenderness = h / d
    if slenderness <= 0.4:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: h_c/d_c = {slenderness:.3g} is at most 0.4, a retaining silo.",
            hint="EN 1991-4 5.4 has other rules.",
        )
    z = h if v["depth"] is None else v["depth"]
    if z > h:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: depth is below the vertical wall.", hint="0 to solid_height, h_c."
        )
    gamma, mu, k = v["unit_weight"], v["wall_friction"], v["lateral_pressure_ratio"]
    radius = d / 4.0  # A/U of a circle and of a square
    z_0 = radius / (k * mu)
    p_h0 = gamma * k * z_0
    if slenderness >= 2.0:
        y = 1.0 - math.exp(-z / z_0)
        z_v = z_0 * y
        contact = 0.0
    else:
        if v["repose_angle"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a silo with h_c/d_c below 2 needs repose_angle.",
                hint="Angle of repose of the solid, EN 1991-4 Table E.1.",
            )
        tangent = math.tan(math.radians(v["repose_angle"]))
        contact = d / 6.0 * tangent if v["plan_shape"] == "circular" else d / 4.0 * tangent
        if contact >= z_0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: h_o = {contact:.3g} m is not below z_o = {z_0:.3g} m.",
                hint="Check the wall friction and the lateral pressure ratio.",
            )
        if z < contact:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: at this depth the solid does not touch the wall; contact starts at h_o = {contact:.3g} m.",
                hint="Choose a larger depth.",
            )
        n = -(1.0 + tangent) * (1.0 - contact / z_0)
        ratio = (z - contact) / (z_0 - contact) + 1.0
        y = 1.0 - ratio**n
        if abs(n + 1.0) < 1e-9:
            z_v = contact + (z_0 - contact) * math.log(ratio)
        else:
            z_v = contact - (z_0 - contact) * (1.0 - ratio ** (n + 1.0)) / (n + 1.0)
    p_hf = p_h0 * y
    c_h, c_w = _discharge(v, slenderness)
    if slenderness < 2.0:
        ctx.warn("not_slender", "Squat or intermediate silo: the rules of EN 1991-4 5.3 are used.")
    filling = mu * p_h0 * (z - z_v)
    return {
        "horizontal_pressure_discharge": c_h * p_hf,
        "wall_friction_discharge": c_w * mu * p_hf,
        "wall_force_discharge": c_w * filling,
        "horizontal_pressure_filling": p_hf,
        "wall_friction_filling": mu * p_hf,
        "vertical_pressure_filling": gamma * z_v,
        "wall_force_filling": filling,
        "horizontal_load_factor": c_h,
        "friction_load_factor": c_w,
        "characteristic_depth": z_0,
        "slenderness": slenderness,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure on the walls of a silo (EN 1991-4, Janssen)",
        version="1.0.0",
        summary="Symmetrical horizontal pressure, wall friction, vertical pressure and wall compression of a silo after filling and during discharge, for slender silos (Janssen) and for squat and intermediate silos, by EN 1991-4 5.2 and 5.3.",
        keywords=(
            "EN 1991-4",
            "silo",
            "Janssen",
            "bin pressure",
            "bulk solid",
            "wall friction",
            "discharge pressure",
            "hopper",
            "筒仓",
            "储料压力",
            "料仓侧压力",
            "卸料压力",
            "杨森公式",
        ),
        inputs=(
            Param(
                "plan_shape",
                "circular, or square with the side as characteristic dimension.",
                kind="choice",
                choices=("circular", "square"),
                default="circular",
                default_reason="Most silos.",
            ),
            Param(
                "diameter",
                "Inner diameter, or inner side of a square silo.",
                unit="m",
                symbol="d_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "solid_height",
                "Height of the vertical wall below the equivalent level surface of the solid.",
                unit="m",
                symbol="h_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth below the equivalent surface. Without it the foot of the vertical wall.",
                unit="m",
                symbol="z",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "unit_weight",
                "Unit weight of the solid, characteristic value.",
                unit="kN/m^3",
                symbol="γ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_friction",
                "Wall friction coefficient, characteristic value.",
                symbol="μ",
                hard_max=1.5,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lateral_pressure_ratio",
                "Lateral pressure ratio, characteristic value.",
                symbol="K",
                hard_max=1.5,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "repose_angle",
                "Angle of repose of the solid, for h_c/d_c below 2.",
                unit="deg",
                symbol="φ_r",
                required=False,
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "unloading",
                "through_outlet, or from_top without flow in the solid.",
                kind="choice",
                choices=("through_outlet", "from_top"),
                default="through_outlet",
                default_reason="Gives the larger pressure.",
            ),
            Param(
                "assessment_class",
                "Action assessment class.",
                kind="choice",
                choices=("1", "2_or_3"),
                default="2_or_3",
                default_reason="Class 1 is only for small silos.",
            ),
            Param(
                "patch_load_factor",
                "Patch load solid reference factor, for class 1.",
                symbol="C_op",
                required=False,
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "eccentricity",
                "Larger eccentricity of the filling pile and of the outlet, for class 1.",
                unit="m",
                symbol="e",
                hard_min=0.0,
                default=0.0,
                default_reason="Concentric.",
            ),
        ),
        outputs=(
            Output("horizontal_pressure_discharge", "Horizontal pressure during discharge.", "kN/m^2", "p_he"),
            Output("wall_friction_discharge", "Friction on the wall during discharge.", "kN/m^2", "p_we"),
            Output(
                "wall_force_discharge",
                "Vertical compression in the wall for each metre of perimeter, during discharge.",
                "kN/m",
                "n_z,e",
            ),
            Output("horizontal_pressure_filling", "Horizontal pressure after filling.", "kN/m^2", "p_hf"),
            Output("wall_friction_filling", "Friction on the wall after filling.", "kN/m^2", "p_wf"),
            Output("vertical_pressure_filling", "Vertical pressure in the solid after filling.", "kN/m^2", "p_vf"),
            Output(
                "wall_force_filling",
                "Vertical compression in the wall for each metre of perimeter, after filling.",
                "kN/m",
                "n_z,f",
            ),
            Output("horizontal_load_factor", "Discharge factor of the horizontal pressure.", "1", "C_h"),
            Output("friction_load_factor", "Discharge factor of the wall friction.", "1", "C_w"),
            Output("characteristic_depth", "Characteristic depth of Janssen's theory.", "m", "z_o"),
            Output("slenderness", "Slenderness.", "1", "h_c/d_c"),
        ),
        formulas=(
            "z_o = (A/U)/(K μ), A/U = d_c/4",
            "p_ho = γ K z_o",
            "slender: Y = 1 − e^(−z/z_o), z_V = z_o Y",
            "squat: Y = 1 − [(z − h_o)/(z_o − h_o) + 1]^n, n = −(1 + tan φ_r)(1 − h_o/z_o), h_o = d_c tan φ_r/6 (circular) or d_c tan φ_r/4 (square)",
            "squat: z_V = h_o − 1/(n + 1) [z_o − h_o − (z + z_o − 2 h_o)^(n+1)/(z_o − h_o)^n]",
            "p_hf = p_ho Y, p_wf = μ p_hf, p_vf = γ z_V, n_z,f = μ p_ho (z − z_V)",
            "p_he = C_h p_hf, p_we = C_w p_wf, n_z,e = C_w n_z,f",
            "class 2 and 3: C_h = 1 + 0.15 C_S, C_w = 1 + 0.10 C_S, C_S = h_c/d_c − 1, 0 to 1",
        ),
        assumptions=(
            "Concentric filling and discharge apart from the class 1 factors.",
            "At h_c/d_c = 2 the factors of the intermediate silo meet those of the slender silo.",
        ),
        limitations=(
            "Patch loads (5.2.1.2, 5.2.2.2), large eccentricities, hopper loads, entrained air and dust explosions are not included; patch loads act together with these pressures.",
            "Run it with the lower and upper characteristic values: the largest horizontal pressure comes from low μ and high K, the largest wall compression from high μ and high K.",
        ),
        sources=(
            Source(
                title="EN 1991-4:2006, Eurocode 1 — Actions on structures — Silos and tanks",
                publisher="CEN",
                license_status="method_cited",
                section="5.1(2), 5.2.1.1, 5.2.2.1, 5.3.1.1 and 5.3.2.1, expressions (5.1) to (5.7), (5.18) to (5.26) and (5.71) to (5.91)",
                note="Formulas read from a public PDF copy. The solid properties of Table E.1 are inputs.",
            ),
        ),
        related=(
            "mechanical/L-1301",
            "mechanical/L-9103",
        ),
        formula=_formula,
    )
)
