"""mechanical/G-7650 — uplift at a bridge bearing, after the FHWA superstructure manual 4.2.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7650"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    def get(name):
        return v[name] or 0.0

    held = 0.9 * v["dead_down"] + 0.65 * get("wearing_down")
    dead, wearing, live = get("dead_up"), get("wearing_up"), get("live_up")
    gradient, uniform = get("gradient_up"), get("uniform_up")
    strength = 1.25 * dead + 1.50 * wearing + 1.75 * live
    if v["unstable_if_lifted"] == "yes":
        first = strength + 0.5 * (gradient + uniform + get("wind_structure_up") + get("wind_vehicle_up"))
        second = strength + gradient + uniform
        out = {"uplift": max(first, second), "uplift_wind": first, "uplift_thermal": second}
    else:
        out = {"uplift": dead + wearing + live + 0.5 * gradient + uniform}
    out["resisting_reaction"] = held
    out["margin"] = held - out["uplift"]
    if held > 0.0:
        out["uplift_ratio"] = out["uplift"] / held
    lifts = out["uplift"] >= held and out["uplift"] > 0.0
    out["tie_down_force"] = max(0.0, strength + 0.5 * (gradient + uniform) - held) if lifts else 0.0
    if lifts:
        ctx.warn("uplift", "The girder lifts off this bearing. Use a tie-down or counterweight, or change the framing.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Uplift at a bridge bearing: load combinations and tie-down force (AASHTO LRFD)",
        version="1.0.0",
        summary="Whether a girder lifts off its bearing under live load, temperature and wind, with the combinations suggested for bridges that can or cannot lose stability, and the force for a tie-down or counterweight.",
        keywords=(
            "bridge bearing uplift check load combination",
            "tie-down force bridge end support uplift",
            "counterweight curved or skewed bridge uplift",
            "short end span uplift live load reaction",
            "桥梁 支座 上拔 验算",
            "支座脱空 抗拔 拉压支座 桥",
            "弯桥 斜桥 支座负反力 压重",
        ),
        inputs=(
            Param(
                "dead_down",
                "Reaction from the dead load of the components, pressing on the bearing.",
                unit="kN",
                symbol="R_DC",
                hard_min=0.0,
            ),
            Param(
                "wearing_down",
                "Reaction from wearing surface and utilities, pressing on the bearing. Leave out a future surface.",
                unit="kN",
                symbol="R_DW",
                required=False,
                hard_min=0.0,
            ),
            Param("dead_up", "Uplift from dead load.", unit="kN", symbol="R_DC,u", required=False, hard_min=0.0),
            Param(
                "wearing_up",
                "Uplift from wearing surface and utilities.",
                unit="kN",
                symbol="R_DW,u",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "live_up",
                "Uplift from HL-93 with dynamic allowance and distribution factor.",
                unit="kN",
                symbol="R_LL",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "gradient_up",
                "Uplift from the temperature gradient.",
                unit="kN",
                symbol="R_TG",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "uniform_up",
                "Uplift from uniform temperature change.",
                unit="kN",
                symbol="R_TU",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "wind_structure_up",
                "Uplift from wind on the structure.",
                unit="kN",
                symbol="R_WS",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "wind_vehicle_up",
                "Uplift from wind on vehicles.",
                unit="kN",
                symbol="R_WL",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "unstable_if_lifted",
                "Whether the bridge could lose stability when this bearing lifts, as a narrow single box could.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="Safe choice.",
            ),
        ),
        outputs=(
            Output("uplift_ratio", "Factored uplift over the resisting reaction.", "1", "η"),
            Output("margin", "Resisting reaction less the uplift. Negative means lift-off.", "kN", "R_m"),
            Output(
                "tie_down_force", "Factored force for a tie-down or counterweight, 0 if none is needed.", "kN", "R_u"
            ),
            Output("uplift", "Governing factored uplift.", "kN", "U"),
            Output("resisting_reaction", "Factored reaction that holds the girder down.", "kN", "R_d"),
            Output("uplift_wind", "Factored uplift of the combination with wind.", "kN", "U_1", intermediate=True),
            Output(
                "uplift_thermal",
                "Factored uplift of the combination with full temperature effects.",
                "kN",
                "U_2",
                intermediate=True,
            ),
        ),
        formulas=(
            "R_d = 0.9·R_DC + 0.65·R_DW",
            "S = 1.25·R_DC,u + 1.5·R_DW,u + 1.75·R_LL",
            "U_1 = S + 0.5·(R_TG + R_TU + R_WS + R_WL)",
            "U_2 = S + R_TG + R_TU",
            "Stability not at risk: U = R_DC,u + R_DW,u + R_LL + 0.5·R_TG + R_TU",
            "Lift-off if U ≥ R_d",
            "R_u = S + 0.5·(R_TG + R_TU) − R_d",
        ),
        assumptions=("The reactions come from a model in which the bearing can also pull.",),
        limitations=(
            "These combinations are suggestions of the manual and need the approval of the owner.",
            "Once a bearing lifts, the model must be changed, because the other reactions change too.",
            "Earthquake, floods and the construction stages are not included.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("superstructures", "4.2.3 (pages 4.9 to 4.12)", ""),),
        related=(
            "mechanical/G-7649",
            "mechanical/G-7641",
        ),
        formula=_formula,
    )
)
