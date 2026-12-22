"""mechanical/L-1301 — active earth pressure on retaining walls, GB 50007-2011 6.7.3 and Appendix L."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_live_sources import gb50007

CALC_ID = "mechanical/L-1301"


def active_coefficient(alpha, beta, phi, delta, kq, eta):
    """GB 50007 expression (L.0.1-1); angles in radians."""
    s, c = math.sin, math.cos
    a_b = alpha + beta
    denom = s(alpha) ** 2 * s(a_b - phi - delta) ** 2
    first = kq * (s(a_b) * s(alpha - delta) + s(phi + delta) * s(phi - beta))
    second = 2.0 * eta * s(alpha) * c(phi) * c(a_b - phi - delta)
    root_arg = (kq * s(a_b) * s(phi - beta) + eta * s(alpha) * c(phi)) * (
        kq * s(alpha - delta) * s(phi + delta) + eta * s(alpha) * c(phi)
    )
    if denom <= 0.0 or root_arg < 0.0:
        return None
    return s(a_b) / denom * (first + second - 2.0 * math.sqrt(root_arg))


def increase_factor(h: float) -> float:
    """ψa of 6.7.3: 1.0 below 5 m, 1.1 for 5 m to 8 m, 1.2 above 8 m."""
    return 1.0 if h < 5.0 else (1.1 if h <= 8.0 else 1.2)


def _formula(v, ctx):
    r = math.radians
    h, gamma = v["wall_height"], v["unit_weight"]
    alpha, beta, phi, delta = (r(v[k]) for k in ("back_angle", "backfill_slope", "friction_angle", "wall_friction"))
    if v["backfill_slope"] > v["friction_angle"] and v["cohesion"] == 0:
        raise CalcError("out_of_scope", f"{CALC_ID}: a cohesionless backfill steeper than φ is not stable.",
                        hint="Keep β ≤ φ for c = 0.")  # fmt: skip
    kq = 1.0 + 2.0 * v["surcharge"] / (gamma * h) * math.sin(alpha) * math.cos(beta) / math.sin(alpha + beta)
    eta = 2.0 * v["cohesion"] / (gamma * h)
    ka = active_coefficient(alpha, beta, phi, delta, kq, eta)
    if ka is None:
        raise CalcError("out_of_scope", f"{CALC_ID}: expression (L.0.1-1) has no real value for these angles.",
                        hint="Check α, β, φ and δ; the wedge solution needs α + β > φ + δ.")  # fmt: skip
    psi = increase_factor(h) if v["psi_a"] is None else v["psi_a"]
    if ka <= 0.0:
        ctx.warn("no_active_pressure", "ka ≤ 0: cohesion carries the backfill; take a minimum pressure by judgement.")
    out = {"active_coefficient": ka, "kq": kq, "eta": eta, "increase_factor": psi,
           "active_force": 0.5 * psi * gamma * h**2 * ka}  # fmt: skip
    out["horizontal_component"] = out["active_force"] * math.cos(math.pi / 2 - alpha + delta)
    out["vertical_component"] = out["active_force"] * math.sin(math.pi / 2 - alpha + delta)
    if v["water_table_present"] == "yes":
        ctx.warn("water", "With groundwater, add the water pressure separately (Appendix L.0.2).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Active earth pressure on retaining walls (GB 50007)",
        version="1.0.0",
        summary=(
            "Active earth pressure coefficient ka of GB 50007-2011 Appendix L (Coulomb wedge with wall back angle "
            "α, backfill slope β, wall friction δ, cohesion c and surcharge q), the increase factor ψa (1.0, 1.1, "
            "1.2 by height) and the force Ea = ½ ψa γ h² ka of 6.7.3."
        ),
        keywords=(
            "active earth pressure",
            "Coulomb",
            "Rankine",
            "retaining wall",
            "主动土压力",
            "土压力系数",
            "挡土墙",
            "库伦土压力",
            "朗肯",
        ),  # fmt: skip
        inputs=(
            Param(
                "wall_height",
                "Height of the retaining structure.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "unit_weight",
                "Unit weight of the backfill.",
                unit="kN/m^3",
                symbol="γ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "friction_angle",
                "Internal friction angle of the backfill.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=60.0,
            ),  # fmt: skip
            Param(
                "cohesion",
                "Cohesion of the backfill.",
                unit="kPa",
                symbol="c",
                default=0.0,
                default_reason="Cohesionless backfill unless stated.",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "back_angle",
                "Angle of the wall back to the horizontal (90° = vertical).",
                unit="deg",
                symbol="α",
                default=90.0,
                default_reason="Vertical wall back.",
                hard_min=45.0,
                hard_max=135.0,
            ),  # fmt: skip
            Param(
                "backfill_slope",
                "Slope of the backfill surface.",
                unit="deg",
                symbol="β",
                default=0.0,
                default_reason="Level backfill.",
                hard_min=0.0,
                hard_max=60.0,
            ),  # fmt: skip
            Param(
                "wall_friction",
                "Friction angle between wall and backfill.",
                unit="deg",
                symbol="δ",
                default=0.0,
                default_reason="Smooth wall (Rankine case) unless stated.",
                hard_min=0.0,
                hard_max=45.0,
            ),  # fmt: skip
            Param(
                "surcharge",
                "Uniform surcharge on the backfill surface.",
                unit="kPa",
                symbol="q",
                default=0.0,
                default_reason="No surcharge unless stated.",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "psi_a", "Increase factor ψa, if not by height.", unit="1", symbol="ψ_a", required=False, hard_min=1.0
            ),  # fmt: skip
            Param(
                "water_table_present",
                "Groundwater behind the wall.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Drained backfill (6.7.1).",
            ),  # fmt: skip
        ),
        outputs=(
            Output("active_force", "Active earth force per metre of wall.", "kN/m", "E_a"),
            Output("active_coefficient", "Active earth pressure coefficient.", "1", "k_a"),
            Output("horizontal_component", "Horizontal component of Ea.", "kN/m", "E_{a,x}"),
            Output("vertical_component", "Vertical component of Ea.", "kN/m", "E_{a,z}"),
            Output("increase_factor", "Increase factor.", "1", "ψ_a", intermediate=True),
            Output("kq", "Surcharge term.", "1", "k_q", intermediate=True),
            Output("eta", "Cohesion term 2c/(γh).", "1", "η", intermediate=True),
        ),
        formulas=(
            "k_a = sin(α+β)/[sin²α sin²(α+β−φ−δ)] {k_q[sin(α+β) sin(α−δ) + sin(φ+δ) sin(φ−β)] + 2η sinα cosφ "
            "cos(α+β−φ−δ) − 2√[(k_q sin(α+β) sin(φ−β) + η sinα cosφ)(k_q sin(α−δ) sin(φ+δ) + η sinα cosφ)]}",
            "k_q = 1 + (2q/γh) sinα cosβ / sin(α+β), η = 2c/(γh); E_a = ½ ψ_a γ h² k_a",
        ),
        assumptions=("Ea acts at δ to the normal of the wall back; components follow from α and δ.",),
        limitations=(
            "Passive and at-rest pressures, limited fill against rock (6.7.3 item 2) and water pressure are not "
            "included.",
        ),
        sources=(
            gb50007(
                "6.7.3, Appendix L (L.0.1, Figure L.0.1); 9.3.2",
                "Ea = ½ψa γ h² ka; ψa 1.0 for h < 5 m, 1.1 for 5 m to 8 m, 1.2 above 8 m; ka from (L.0.1-1) "
                "with kq = 1 + (2q/γh)·sinα cosβ/sin(α+β) and η = 2c/(γh); with α = 90°, β = δ = c = q = 0 it "
                "reduces to Rankine (1 − sinφ)/(1 + sinφ).",
            ),  # fmt: skip
        ),
        related=("mechanical/L-1303",),
        formula=_formula,
    )
)
