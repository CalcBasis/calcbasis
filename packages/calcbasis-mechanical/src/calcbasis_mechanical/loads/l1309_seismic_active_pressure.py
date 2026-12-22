"""mechanical/L-1309 — seismic active earth pressure, Mononobe-Okabe."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-1309"


def coefficient(phi: float, delta: float, theta: float, beta: float, psi: float) -> float:
    """K_AE; angles in radians, wall batter theta from the vertical, positive towards the backfill."""
    lean = math.cos(delta + theta + psi)
    root = math.sqrt(math.sin(phi + delta) * math.sin(max(phi - beta - psi, 0.0)) / (lean * math.cos(beta - theta)))
    return math.cos(phi - theta - psi) ** 2 / (math.cos(psi) * math.cos(theta) ** 2 * lean * (1.0 + root) ** 2)


def _formula(v, ctx):
    kh, kv = v["horizontal_coefficient"], v["vertical_coefficient"]
    phi, delta, theta, beta = (
        math.radians(v[n]) for n in ("friction_angle", "wall_friction", "wall_batter", "backfill_slope")
    )
    if delta > phi:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall friction angle is larger than the friction angle of the soil.",
            hint="Often one half to two thirds of the friction angle.",
        )
    psi = math.atan2(kh, 1.0 - kv)
    if beta > phi - psi + 1e-12:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the backfill slope is above φ − ψ = {math.degrees(phi - psi):.3g}°; no equilibrium exists.",
            hint="Use a flatter slope or a lower seismic coefficient.",
        )
    k_ae = coefficient(phi, delta, theta, beta, psi)
    k_a = coefficient(phi, delta, theta, beta, 0.0)
    half = 0.5 * v["unit_weight"] * v["wall_height"] ** 2
    total, static = half * (1.0 - kv) * k_ae, half * k_a
    out = {
        "seismic_force": total,
        "static_force": static,
        "force_increment": total - static,
        "seismic_coefficient": k_ae,
        "static_coefficient": k_a,
        "seismic_angle": math.degrees(psi),
        "horizontal_component": total * math.cos(delta + theta),
    }
    if v["increment_height_ratio"] is not None and total > 0.0:
        h = v["wall_height"]
        out["resultant_height"] = (static * h / 3.0 + (total - static) * v["increment_height_ratio"] * h) / total
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic active earth pressure (Mononobe-Okabe)",
        version="1.0.0",
        summary="Active earth force on a retaining wall during an earthquake and its increase over the static value, from the horizontal and vertical seismic coefficients, for dry cohesionless backfill.",
        keywords=(
            "Mononobe-Okabe",
            "seismic earth pressure",
            "dynamic earth pressure",
            "retaining wall earthquake",
            "seismic coefficient kh",
            "active pressure",
            "地震土压力",
            "动土压力增量",
            "物部冈部",
            "挡土墙抗震",
            "地震主动土压力",
        ),
        inputs=(
            Param("wall_height", "Height of the wall.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "unit_weight",
                "Unit weight of the backfill.",
                unit="kN/m^3",
                symbol="γ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction_angle",
                "Friction angle of the backfill.",
                unit="deg",
                symbol="φ",
                hard_max=50.0,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_friction",
                "Friction angle between wall and backfill.",
                unit="deg",
                symbol="δ",
                hard_min=0.0,
                hard_max=50.0,
                default=0.0,
                default_reason="Smooth wall.",
            ),
            Param(
                "wall_batter",
                "Angle of the back of the wall from the vertical, positive when the backfill lies above it.",
                unit="deg",
                symbol="θ",
                hard_min=-20.0,
                hard_max=40.0,
                default=0.0,
                default_reason="Vertical.",
            ),
            Param(
                "backfill_slope",
                "Slope of the backfill surface, rising away from the wall.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=45.0,
                default=0.0,
                default_reason="Level.",
            ),
            Param(
                "horizontal_coefficient", "Horizontal seismic coefficient.", symbol="k_h", hard_min=0.0, hard_max=1.0
            ),
            Param(
                "vertical_coefficient",
                "Vertical seismic coefficient, positive upwards.",
                symbol="k_v",
                hard_min=-0.5,
                hard_max=0.5,
                default=0.0,
                default_reason="Often neglected; try both signs.",
            ),
            Param(
                "increment_height_ratio",
                "Height of the seismic increment above the foot, over H, as set by the design code. Needed for the height of the total force.",
                symbol="η_h",
                required=False,
                hard_min=0.3,
                hard_max=0.7,
            ),
        ),
        outputs=(
            Output("seismic_force", "Active force with the earthquake for each metre of wall.", "kN/m", "P_AE"),
            Output("force_increment", "Increase over the static active force.", "kN/m", "ΔP_AE"),
            Output("static_force", "Static active force.", "kN/m", "P_A"),
            Output("seismic_coefficient", "Seismic active earth pressure coefficient.", "1", "K_AE"),
            Output("static_coefficient", "Static active earth pressure coefficient.", "1", "K_A"),
            Output("horizontal_component", "Horizontal part of the seismic force.", "kN/m", "P_AE,h"),
            Output("resultant_height", "Height of the total force above the foot.", "m", "h_AE"),
            Output("seismic_angle", "Seismic inertia angle.", "deg", "ψ"),
        ),
        formulas=(
            "tan ψ = k_h/(1 − k_v)",
            "K_AE = cos²(φ − θ − ψ)/{cos ψ cos² θ cos(δ + θ + ψ) [1 + √(sin(φ + δ) sin(φ − β − ψ)/(cos(δ + θ + ψ) cos(β − θ)))]²}",
            "P_AE = ½ γ H² (1 − k_v) K_AE",
            "P_A = ½ γ H² K_A, K_A = K_AE for ψ = 0",
            "ΔP_AE = P_AE − P_A",
            "h_AE = (P_A H/3 + ΔP_AE η_h H)/P_AE",
        ),
        assumptions=(
            "Plane sliding wedge; the wall moves enough for the active state.",
            "Dry backfill without cohesion or surcharge.",
        ),
        limitations=(
            "Water, saturated soil and liquefaction are not covered.",
            "The coefficient k_h comes from the design code; walls that cannot move need another method.",
            "The formula gives large values when β comes close to φ − ψ.",
        ),
        sources=(
            Source(
                title="Seismic Coulomb wedge",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Sliding wedge with inertia forces",
                note="Own derivation: the active wedge of Coulomb with the weight turned by the angle ψ, the method known as Mononobe-Okabe. A unit test finds the same force as the largest value over all wedge angles from the force polygon.",
            ),
        ),
        related=(
            "mechanical/L-1301",
            "mechanical/L-1302",
            "mechanical/L-7002",
        ),
        formula=_formula,
    )
)
