"""mechanical/G-7190 — load and resistance factor rating of a steel bridge member, FHWA handbook volume 18."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7190"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    reduction = max(v["condition_factor"] * v["system_factor"], 0.85)
    if v["condition_factor"] * v["system_factor"] < 0.85:
        ctx.warn("factor_floor", "φ_c·φ_s is below 0.85: the lower limit 0.85 is used.")
    shear_reduction = max(v["condition_factor"], 0.85)
    strength = (v["component_factor"], v["wearing_factor"], v["live_factor"])
    service = (1.0, 1.0, v["service_live_factor"])
    effects = (
        ("moment", reduction * v["bending_factor"], strength),
        ("shear", shear_reduction * v["shear_factor"], strength),
        ("service_stress", 1.0, service),
    )
    out = {"rating_factor": 0.0}
    for name, factor, (gamma_c, gamma_w, gamma_l) in effects:
        nominal, live = v[f"{name}_capacity"], v[f"{name}_live"]
        if nominal is None and live is None:
            continue
        if nominal is None or live is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the {name} rating needs {name}_capacity and {name}_live. No result is returned.",
                hint="Enter both values, or leave both out to skip this rating.",
            )
        dead = gamma_c * (v[f"{name}_components"] or 0.0) + gamma_w * (v[f"{name}_wearing"] or 0.0)
        out[f"{name}_rating"] = max((factor * nominal - dead) / (gamma_l * live), 0.0)
        out[f"{name}_available"] = factor * nominal - dead
        if factor * nominal <= dead:
            ctx.warn("no_live_capacity", f"The permanent loads use up the whole capacity in the {name} rating.")
    ratings = [value for key, value in out.items() if key.endswith("_rating")]
    if not ratings:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: no load effect is given. No result is returned.",
            hint="Enter the capacity and the live load effect for moment, shear or service stress.",
        )
    out["rating_factor"] = min(ratings)
    if out["rating_factor"] < 1.0:
        ctx.warn("rating_below_one", "The rating factor is below 1 for this vehicle.")
    if v["vehicle_weight"] is not None:
        out["rated_weight"] = out["rating_factor"] * v["vehicle_weight"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Load rating of a steel bridge member (LRFR)",
        version="1.0.0",
        summary="Rating factor of a steel bridge member for a vehicle by load and resistance factor rating, for moment, shear and service stress, with the rated weight of the vehicle.",
        keywords=(
            "LRFR rating factor steel bridge",
            "bridge load rating inventory operating",
            "condition factor system factor",
            "HL-93 legal load permit load rating",
            "钢桥 荷载评定 评定系数 LRFR",
            "既有桥梁 承载能力评定",
            "限载 车辆 总重",
        ),
        inputs=(
            Param(
                "moment_capacity",
                "Nominal moment resistance as inspected.",
                unit="kN*m",
                symbol="M_n",
                required=False,
                **_POS,
            ),
            Param(
                "moment_components",
                "Unfactored bending moment from the structure and its attachments.",
                unit="kN*m",
                symbol="M_DC",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "moment_wearing",
                "Unfactored bending moment from the wearing surface and utilities.",
                unit="kN*m",
                symbol="M_DW",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "moment_live",
                "Unfactored bending moment from the rating vehicle, with the dynamic load allowance.",
                unit="kN*m",
                symbol="M_LL",
                required=False,
                **_POS,
            ),
            Param(
                "shear_capacity",
                "Nominal shear resistance as inspected.",
                unit="kN",
                symbol="V_n",
                required=False,
                **_POS,
            ),
            Param(
                "shear_components",
                "Unfactored shear from the structure and its attachments.",
                unit="kN",
                symbol="V_DC",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shear_wearing",
                "Unfactored shear from the wearing surface and utilities.",
                unit="kN",
                symbol="V_DW",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shear_live",
                "Unfactored shear from the rating vehicle, with the dynamic load allowance.",
                unit="kN",
                symbol="V_LL",
                required=False,
                **_POS,
            ),
            Param(
                "service_stress_capacity",
                "Allowable service stress, such as 0.95·R_h·F_yf.",
                unit="MPa",
                symbol="f_R",
                required=False,
                **_POS,
            ),
            Param(
                "service_stress_components",
                "Unfactored flange stress from the structure and its attachments.",
                unit="MPa",
                symbol="f_DC",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "service_stress_wearing",
                "Unfactored flange stress from the wearing surface and utilities.",
                unit="MPa",
                symbol="f_DW",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "service_stress_live",
                "Unfactored flange stress from the rating vehicle, with the dynamic load allowance.",
                unit="MPa",
                symbol="f_LL",
                required=False,
                **_POS,
            ),
            Param(
                "live_factor",
                "Live load factor of the strength rating. 1.75 for inventory and 1.35 for operating with the design load.",
                unit="1",
                symbol="γ_L",
                hard_min=0.5,
                hard_max=3.0,
            ),
            Param(
                "service_live_factor",
                "Live load factor of the Service II rating.",
                unit="1",
                symbol="γ_L,ser",
                default=1.3,
                default_reason="Service II, inventory and legal loads. Operating: 1.0.",
                hard_max=3.0,
                **_POS,
            ),
            Param(
                "component_factor",
                "Load factor for the structure and its attachments.",
                unit="1",
                symbol="γ_DC",
                default=1.25,
                default_reason="Strength I and II.",
                hard_max=3.0,
                **_POS,
            ),
            Param(
                "wearing_factor",
                "Load factor for the wearing surface.",
                unit="1",
                symbol="γ_DW",
                default=1.5,
                default_reason="Strength I and II.",
                hard_max=3.0,
                **_POS,
            ),
            Param(
                "condition_factor",
                "Condition factor.",
                unit="1",
                symbol="φ_c",
                default=1.0,
                default_reason="Good condition, or not used by the owner.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "system_factor",
                "System factor. Not used for shear.",
                unit="1",
                symbol="φ_s",
                default=1.0,
                default_reason="Redundant structure.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "bending_factor",
                "Resistance factor for bending.",
                unit="1",
                symbol="φ_f",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "shear_factor",
                "Resistance factor for shear.",
                unit="1",
                symbol="φ_v",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param("vehicle_weight", "Weight of the rating vehicle.", unit="kN", symbol="W", required=False, **_POS),
        ),
        outputs=(
            Output("rating_factor", "Lowest rating factor.", "1", "RF"),
            Output("rated_weight", "Rating factor times the vehicle weight.", "kN", "RT"),
            Output("moment_rating", "Rating factor for bending.", "1", "RF_M"),
            Output("shear_rating", "Rating factor for shear.", "1", "RF_V"),
            Output("service_stress_rating", "Rating factor for the service stress.", "1", "RF_ser"),
            Output("moment_available", "Moment left for the factored live load.", "kN*m", "M_av", intermediate=True),
            Output("shear_available", "Shear left for the factored live load.", "kN", "V_av", intermediate=True),
            Output(
                "service_stress_available", "Stress left for the factored live load.", "MPa", "f_av", intermediate=True
            ),
        ),
        formulas=(
            "RF = (C − γ_DC·DC − γ_DW·DW)/(γ_L·(LL + IM))",
            "Bending: C = φ_c·φ_s·φ_f·M_n, φ_c·φ_s ≥ 0.85",
            "Shear: C = φ_c·φ_v·V_n, φ_c ≥ 0.85",
            "Service II: C = f_R, γ_DC = γ_DW = 1",
            "RT = RF·W",
        ),
        assumptions=(
            "All load effects are at the same section and have the sign that makes the check worse.",
            "There are no other permanent loads than the structure and the wearing surface.",
            "The resistance is that of the member in its present state, with loss of section.",
        ),
        limitations=(
            "The factors for legal and permit loads depend on the traffic and must be entered.",
            "The fatigue rating is not included. See mechanical/G-7195.",
            "Gusset plates and their connections need a system factor of 0.90 for all effects, also shear and service. They are not covered.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("load_rating", "6.1 (general equation, factors, Tables 3 and 4)"),),
        related=(
            "mechanical/G-7191",
            "mechanical/G-7182",
            "mechanical/G-7194",
        ),
        formula=_formula,
    )
)
