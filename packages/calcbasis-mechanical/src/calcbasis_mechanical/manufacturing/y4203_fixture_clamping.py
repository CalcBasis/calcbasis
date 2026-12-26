"""mechanical/Y-4203 — clamping force of a fixture against cutting forces."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CARR_LANE, STATICS, need, scope_error

CALC_ID = "mechanical/Y-4203"


def _formula(v, ctx):
    safety, weight, grip, under = v["safety"], v["weight"], v["support_friction"], v["clamp_friction"]
    side, lift = safety * v["side_force"], safety * v["lift_force"]
    if side + lift <= 0.0:
        raise scope_error(CALC_ID, "there is no cutting force.", "Give a side force or a lifting force.")
    out = {"lifting_force": max(lift - weight, 0.0)}
    out["sliding_force"] = 0.0 if v["stop"] == "solid" else max((side - grip * (weight - lift)) / (grip + under), 0.0)
    if v["force_height"] > 0.0:
        need(CALC_ID, v, ("clamp_arm",), "tipping")
        out["tipping_force"] = max((side * v["force_height"] - weight * v["weight_arm"]) / v["clamp_arm"], 0.0)
        if v["lift_force"] > 0.0:
            ctx.warn("lift_not_in_tipping", "The lifting force is not part of the check against tipping.")
    need_force = max(out.values())
    out |= {"required_force": need_force, "force_per_clamp": need_force / v["clamps"]}
    if need_force == 0.0:
        ctx.warn("weight_suffices", "The weight or the stop alone holds the work; clamp it all the same.")
    if v["clamp_force"] is not None:
        force = v["clamp_force"]
        normal = max(force + weight - v["lift_force"], 0.0)
        if v["stop"] == "solid":
            out["stop_load"] = max(v["side_force"] - grip * normal - under * force, 0.0)
        out["force_use"] = need_force / force
        if out["force_use"] > 1.0:
            ctx.warn("clamping_too_weak", "The clamping force set is below the force needed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Clamping force of a fixture against cutting forces",
        version="1.0.0",
        summary="Total and single clamping force that keeps a workpiece on a flat support from sliding, lifting and tipping, with or without a stop, and the load on the stop.",
        keywords=(
            "fixture",
            "clamping force",
            "friction",
            "hold down",
            "夹具",
            "夹紧力",
            "压板",
            "工件滑动",
        ),
        inputs=(
            Param("side_force", "Largest cutting force along the support.", unit="N", symbol="P", hard_min=0.0),
            Param(
                "lift_force",
                "Largest cutting force that lifts the work off the support.",
                unit="N",
                symbol="P_z",
                required=False,
                default=0.0,
                default_reason="no lifting force",
                hard_min=0.0,
            ),
            Param(
                "weight",
                "Weight of the work as a force, if it presses on the support.",
                unit="N",
                symbol="G",
                required=False,
                default=0.0,
                default_reason="on the safe side",
                hard_min=0.0,
            ),
            Param("stop", "Whether a solid stop takes the side force.", kind="choice", choices=("none", "solid")),
            Param(
                "support_friction",
                "Friction coefficient between work and support.",
                symbol="μ_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "clamp_friction",
                "Friction coefficient under the clamps, if they cannot give way sideways.",
                symbol="μ_2",
                required=False,
                default=0.0,
                default_reason="clamps that give way sideways do not count",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "force_height",
                "Height of the side force over the support.",
                unit="mm",
                symbol="h",
                required=False,
                default=0.0,
                default_reason="tipping not checked",
                hard_min=0.0,
            ),
            Param(
                "clamp_arm",
                "Distance of the clamping force from the edge about which the work would tip.",
                unit="mm",
                symbol="l_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "weight_arm",
                "Distance of the weight from that edge.",
                unit="mm",
                symbol="l_g",
                required=False,
                default=0.0,
                default_reason="weight not counted against tipping",
                hard_min=0.0,
            ),
            Param("safety", "Safety factor on the cutting forces.", symbol="S", hard_min=1.0),
            Param(
                "clamps",
                "Number of clamps.",
                symbol="N",
                required=False,
                default=1,
                default_reason="one clamp",
                hard_min=1.0,
                whole=True,
                hard_max=1000.0,
            ),
            Param(
                "clamp_force",
                "Total clamping force that is set, to get the load on the stop.",
                unit="N",
                symbol="F",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("sliding_force", "Total clamping force against sliding.", "N", "F_1"),
            Output("lifting_force", "Total clamping force against lifting.", "N", "F_2"),
            Output("tipping_force", "Total clamping force against tipping.", "N", "F_3"),
            Output("required_force", "Largest of the three.", "N", "F_r"),
            Output("force_per_clamp", "The same for each clamp.", "N", "F_c"),
            Output("stop_load", "Load on the stop from the cutting force at the clamping force set.", "N", "R"),
            Output("force_use", "Force needed over the force set.", "1", "u_F"),
        ),
        formulas=(
            "F_1 = (S·P − μ_1·(G − S·P_z))/(μ_1 + μ_2) (no stop)",
            "F_2 = S·P_z − G",
            "F_3 = (S·P·h − G·l_g)/l_c",
            "R = P − μ_1·(F + G − P_z) − μ_2·F ≥ 0",
        ),
        assumptions=(
            "The clamps press square to the support.",
            "Without a stop friction alone takes the side force, with a stop the stop takes what friction leaves.",
        ),
        limitations=(
            "The torque of a large drill or face mill also tries to turn the work; hold it with two stops or check it as a side force at its lever arm.",
            "Cutting forces that change direction must be checked for each direction.",
            "Vibration and coolant lower the friction.",
        ),
        sources=(
            CARR_LANE,
            STATICS,
        ),
        related=(
            "mechanical/Y-4204",
            "mechanical/Y-2103",
            "mechanical/Y-2204",
        ),
        formula=_formula,
    )
)
