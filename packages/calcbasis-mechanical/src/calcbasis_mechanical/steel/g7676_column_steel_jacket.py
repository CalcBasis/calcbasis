"""mechanical/G-7676 — circular steel jacket on a concrete bridge column, after FHWA-HRT-06-032, 9.2.1.3."""

from __future__ import annotations

from math import atan, degrees, pi, sqrt, tan

from calcbasis import Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7676"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    diameter, thick, strength = v["jacket_diameter"], v["thickness"], v["concrete_strength"]
    fy, bar = v["jacket_yield"], v["bar_diameter"]
    needed = 2.07 * diameter / 400.0 * (1.0 if v["lap_splice"] == "yes" else 0.833)
    pressure = 2.0 * thick * fy / diameter
    relative = pressure / strength
    confined = strength * (-1.254 + 2.254 * sqrt(1.0 + 7.94 * relative) - 2.0 * relative)
    strain = 0.004 + 5.6 * thick * fy * v["ultimate_strain"] / (diameter * confined)
    chi = 6.0 if v["bar_grade"] == "grade_40" else 9.0
    wrap = 4.0 * thick / diameter
    modular = v["steel_modulus"] / v["concrete_modulus"]
    steel = 1.26 if v["end_condition"] == "fixed_pinned" else 0.46
    slope = ((wrap * modular + steel * wrap / v["reinforcement_ratio"]) / (1.0 + wrap * modular)) ** 0.25
    angle = max(atan(slope), v["aspect_ratio"])
    out = {
        "least_thickness": needed,
        "thickness_use": needed / thick,
        "confining_pressure": pressure,
        "confined_strength": confined,
        "ultimate_concrete_strain": strain,
        "plastic_hinge_length": v["gap"] + 2.0 * chi * bar,
        "crack_angle": degrees(angle),
        "jacket_shear": pi / 2.0 * thick * fy * diameter / tan(angle) / 1000.0,
    }
    if needed > thick:
        ctx.warn("jacket_too_thin", "The jacket is thinner than the simplified rule asks for.")
    if v["strain_demand"] is not None:
        out["strain_use"] = v["strain_demand"] / strain
        if v["strain_demand"] > strain:
            ctx.warn("strain_exceeded", "The concrete strain demand is above the capacity with this jacket.")
    if v["reinforcement_ratio"] >= 0.025:
        ctx.warn(
            "heavy_reinforcement", "The simplified thickness holds for less than 2.5 % of longitudinal reinforcement."
        )
    if v["axial_load_ratio"] is not None:
        if v["axial_load_ratio"] >= 0.15:
            ctx.warn(
                "high_axial_load",
                "The simplified thickness holds for an axial load below 0.15 of the concrete strength times the area.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel jacket on a circular concrete bridge column",
        version="1.0.0",
        summary="Thickness of a grouted steel shell for a lap splice or for confinement, with the concrete strain, plastic hinge length and shear strength that it gives.",
        keywords=(
            "steel jacket column retrofit thickness",
            "seismic retrofit concrete bridge pier steel shell",
            "confined concrete strain steel jacket",
            "jacket shear strength enhancement",
            "钢套管 外包钢 桥墩 抗震加固",
            "圆形桥墩 钢护筒 厚度 约束混凝土",
            "外包钢板 加固 抗剪",
        ),
        inputs=(
            Param("jacket_diameter", "Diameter of the jacket.", unit="mm", symbol="D", **_POS),
            Param("thickness", "Thickness of the jacket.", unit="mm", symbol="t", **_POS),
            Param("jacket_yield", "Yield stress of the jacket steel.", unit="MPa", symbol="f_ys", **_POS),
            Param(
                "concrete_strength", "Strength of the concrete without confinement.", unit="MPa", symbol="f_c", **_POS
            ),
            Param("bar_diameter", "Diameter of the longitudinal bars.", unit="mm", symbol="d_b", **_POS),
            Param(
                "reinforcement_ratio",
                "Area of the longitudinal bars over the area of the column.",
                unit="1",
                symbol="ρ_l",
                hard_max=0.08,
                **_POS,
            ),
            Param("concrete_modulus", "Elastic modulus of the concrete.", unit="MPa", symbol="E_c", **_POS),
            Param(
                "aspect_ratio",
                "Distance between the outer bars over twice the distance from the fixed end to the point of zero moment.",
                unit="1",
                symbol="α",
                hard_max=1.5,
                **_POS,
            ),
            Param(
                "end_condition",
                "Column fixed at one end and pinned at the other, or fixed at both ends.",
                kind="choice",
                choices=("fixed_pinned", "fixed_fixed"),
            ),
            Param(
                "lap_splice", "Whether the bars are lapped in the plastic hinge.", kind="choice", choices=("yes", "no")
            ),
            Param(
                "bar_grade",
                "Grade of the longitudinal bars: 275 MPa (40 ksi) or 414 MPa (60 ksi).",
                kind="choice",
                choices=("grade_40", "grade_60"),
            ),
            Param(
                "gap",
                "Gap between the jacket and the footing or cap.",
                unit="mm",
                symbol="s_g",
                default=50.0,
                default_reason="Typical value of the manual.",
                **_POS,
            ),
            Param(
                "ultimate_strain",
                "Ultimate strain of the jacket steel.",
                unit="1",
                symbol="ε_su",
                default=0.1,
                default_reason="Value of the manual for A36 steel.",
                hard_max=0.3,
                **_POS,
            ),
            Param(
                "steel_modulus",
                "Elastic modulus of the jacket steel.",
                unit="MPa",
                symbol="E_s",
                default=200000.0,
                default_reason="Structural steel.",
                **_POS,
            ),
            Param(
                "strain_demand",
                "Concrete strain demand from a push-over analysis.",
                unit="1",
                symbol="ε_d",
                required=False,
                hard_max=0.2,
                **_POS,
            ),
            Param(
                "axial_load_ratio",
                "Axial load over the concrete strength times the area, for the range of the simplified rule.",
                unit="1",
                symbol="n_P",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("least_thickness", "Least thickness by the simplified rule.", "mm", "t_min"),
            Output("thickness_use", "Least thickness over the chosen one. At most 1.", "1", "η_t"),
            Output("ultimate_concrete_strain", "Ultimate strain of the confined concrete.", "1", "ε_cu"),
            Output("strain_use", "Strain demand over the ultimate strain.", "1", "η_ε"),
            Output("confined_strength", "Strength of the confined concrete.", "MPa", "f_cc"),
            Output(
                "confining_pressure", "Confining pressure with the jacket at yield.", "MPa", "f_l", intermediate=True
            ),
            Output("plastic_hinge_length", "Length of the plastic hinge.", "mm", "l_p"),
            Output("jacket_shear", "Nominal shear strength added by the jacket.", "kN", "V_sj"),
            Output("crack_angle", "Angle of the shear crack from the vertical.", "deg", "θ"),
        ),
        formulas=(
            "t_min = 2.07 MPa·D/400 MPa with a lap splice; 0.833 times as much without",
            "f_l = 2·t·f_ys/D",
            "f_cc = f_c·(−1.254 + 2.254·√(1 + 7.94·f_l/f_c) − 2·f_l/f_c)",
            "ε_cu = 0.004 + 5.6·t·f_ys·ε_su/(D·f_cc)",
            "l_p = s_g + 2·χ·d_b; χ = 6 (grade 40) or 9 (grade 60)",
            "ρ_v = 4·t/D; n = E_s/E_c",
            "θ = atan(((ρ_v·n + c·ρ_v/ρ_l)/(1 + ρ_v·n))^0.25) ≥ α (in radians)",
            "c = 1.26 (fixed and pinned) or 0.46 (fixed at both ends)",
            "V_sj = π/2·t·f_ys·D/tan θ",
        ),
        assumptions=(
            "The gap between the jacket and the column is grouted, and the jacket acts only as a hoop.",
            "The longitudinal bars run through the zone of the shear crack.",
        ),
        limitations=(
            "Round columns only. A rectangular column needs an elliptical jacket with its own radii.",
            "The strain demand must come from a moment-curvature and push-over analysis.",
            "Shear strength of the concrete and of the old hoops, footing, cap and joints are not covered. The jacket can raise the moment that they must resist.",
            "Handling can govern: the example of the manual takes 10 mm although 6 mm would do.",
            "The manual dates from 2006 and serves the retrofit of existing highway bridges. Check the rules that your project uses.",
        ),
        sources=(fhwa("seismic_retrofit", "9.2.1.3", "Equations 9-3 to 9-11 and Example 9.2."),),
        related=(
            "mechanical/G-7675",
            "mechanical/G-7671",
        ),
        formula=_formula,
    )
)
