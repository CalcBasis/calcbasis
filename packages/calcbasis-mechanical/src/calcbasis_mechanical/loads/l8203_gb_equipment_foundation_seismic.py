"""mechanical/L-8203 — seismic action on towers, spheres and horizontal vessels, GB 50191-2012 chapters 14, 20 and 21."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb50191 import ALPHA_MAX, CURVE, curve_value, gb50191

CALC_ID = "mechanical/L-8203"

G = 9.81
DAMPING = 0.035


def tower_period(height, diameter, base):
    """Fundamental period with the factor 1.15 for strong shaking, 14.2.8 and 14.2.9."""
    x = height**2 / diameter
    if base == "frame":
        t = 0.56 + 0.40e-3 * x
    elif x < 700.0:
        t = 0.35 + 0.85e-3 * x
    else:
        t = 0.25 + 0.99e-3 * x
    return 1.15 * t


def _need(v, *names):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError("missing_input", f"{CALC_ID}: {v['equipment']} needs {', '.join(missing)}.", hint="See the description of the inputs for each kind of equipment.")  # fmt: skip


def _formula(v, ctx):
    kind, amax = v["equipment"], v["alpha_max"]
    if kind == "horizontal_vessel":
        _need(v, "vessel_weight")
        weight = v["vessel_weight"] + 0.5 * v["foundation_weight"]
        return {"seismic_force": amax * weight, "seismic_coefficient": amax, "effective_weight": weight}
    _need(v, "characteristic_period")
    out = {}
    if kind == "tower":
        _need(v, "total_height", "tower_diameter")
        period = tower_period(v["total_height"], v["tower_diameter"], v["tower_base"])
    else:
        _need(v, "shell_mass", "liquid_mass", "liquid_factor", "frame_stiffness")
        mass = v["shell_mass"] + v["liquid_factor"] * v["liquid_mass"] + 0.5 * v["column_mass"] + v["attachment_mass"]
        period = 2.0 * math.pi * math.sqrt(mass / (1000.0 * v["frame_stiffness"]))
    if period > 7.0:
        raise CalcError("out_of_scope", f"{CALC_ID}: the period is above 7 s, where the response curve ends.", hint="Use a dynamic analysis.")  # fmt: skip
    alpha = curve_value(period, v["characteristic_period"], amax, DAMPING, ctx)
    if kind == "sphere":
        out = {"seismic_force": alpha * mass * G / 1000.0, "effective_weight": mass * G / 1000.0}
    else:
        ctx.warn(
            "tower_forces",
            "For the forces over the height use the period with the modal method, or the base shear method up to 65 m (14.2.2).",
        )
    return {"period": period, "seismic_coefficient": alpha, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Seismic action on towers, spheres and horizontal vessels (GB 50191)",
        version="1.0.0",
        summary="Fundamental period and seismic influence coefficient of tower vessels and spheres on columns, and the horizontal seismic force of spheres and horizontal vessels on their foundations, to GB 50191-2012.",
        keywords=(
            "GB 50191",
            "tower vessel period",
            "sphere seismic force",
            "horizontal vessel foundation",
            "petrochemical equipment earthquake load",
            "石化设备抗震",
            "塔型设备自振周期",
            "球罐地震作用",
            "卧式容器基础地震作用",
            "设备基础抗震",
        ),
        inputs=(
            Param("equipment", "Kind of equipment.", kind="choice", choices=("tower", "sphere", "horizontal_vessel")),
            ALPHA_MAX,
            Param(
                "characteristic_period",
                "Characteristic period of the site (mechanical/L-8004); for towers and spheres.",
                unit="s",
                symbol="T_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "total_height",
                "Tower: height from the top of the foundation slab to the top of the vessel.",
                unit="m",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "tower_diameter",
                "Tower: outside diameter, weighted with the height when it changes.",
                unit="m",
                symbol="D_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "tower_base",
                "Tower: on a cylinder or column foundation, or on a frame.",
                kind="choice",
                choices=("cylinder", "frame"),
                default="cylinder",
                default_reason="Cylindrical foundation.",
            ),
            Param(
                "shell_mass",
                "Sphere: mass of the shell.",
                unit="kg",
                symbol="m_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "liquid_mass",
                "Sphere: mass of the stored liquid.",
                unit="kg",
                symbol="m_L",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "liquid_factor",
                "Sphere: share of the liquid that moves with the shell, from Figure 20.2.3-2 of the code for the filling level.",
                symbol="φ_L",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "column_mass",
                "Sphere: mass of the columns and braces.",
                unit="kg",
                symbol="m_3",
                default=0.0,
                default_reason="Not given.",
                hard_min=0.0,
            ),
            Param(
                "attachment_mass",
                "Sphere: mass of nozzles, sprinklers, ladders, platforms and insulation.",
                unit="kg",
                symbol="m_4",
                default=0.0,
                default_reason="Not given.",
                hard_min=0.0,
            ),
            Param(
                "frame_stiffness",
                "Sphere: lateral stiffness of the column frame with its braces.",
                unit="kN/m",
                symbol="K",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vessel_weight",
                "Horizontal vessel: weight of the vessel and its contents in operation.",
                unit="kN",
                symbol="G_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "foundation_weight",
                "Horizontal vessel: weight of the supports above the foundation slab.",
                unit="kN",
                symbol="G_j",
                default=0.0,
                default_reason="Not given.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("seismic_force", "Horizontal seismic force of the sphere or the horizontal vessel.", "kN", "F_Ek"),
            Output("period", "Fundamental period; for towers with the factor 1.15.", "s", "T"),
            Output("seismic_coefficient", "Seismic influence coefficient.", "1", "α"),
            Output("effective_weight", "Weight that counts for the force.", "kN", "G_eq"),
        ),
        formulas=(
            "Tower on a cylinder: T = 1.15 (0.35 + 0.85×10⁻³ h²/D_0) for h²/D_0 < 700, else 1.15 (0.25 + 0.99×10⁻³ h²/D_0)",
            "Tower on a frame: T = 1.15 (0.56 + 0.40×10⁻³ h²/D_0)",
            "Sphere: m_eq = m_1 + φ_L m_L + 0.5 m_3 + m_4, T = 2π √(m_eq / K), F_Ek = α m_eq g",
            "Horizontal vessel: F_Ek = α_max (G_a + 0.5 G_j)",
        ),
        assumptions=(
            "The damping ratio is 0.035 for towers and spheres.",
            "α follows the response curve of GB 50191 5.1.6 and is not less than 0.12 α_max.",
        ),
        limitations=(
            "The tower formulas hold for shells up to 30 mm thick, with h and D_0 in metres.",
            "For several towers joined by platforms use the longest period across the row and 0.9 times it along the row (14.2.8).",
            "At intensity 8 and 9 towers also need the vertical seismic action (14.2.4).",
            "The vessel itself is designed to the rules for pressure vessels.",
        ),
        sources=(
            gb50191(
                "14.2.2, 14.2.3, 14.2.8, 14.2.9, 20.2.2 to 20.2.4, 21.2.3",
                "Periods of tower vessels, equivalent mass, period and force of spheres, and force on the foundation of horizontal vessels.",
            ),
            CURVE,
        ),
        related=(
            "mechanical/L-8003",
            "mechanical/L-8004",
            "mechanical/L-4404",
            "mechanical/L-4406",
        ),
        formula=_formula,
    )
)
