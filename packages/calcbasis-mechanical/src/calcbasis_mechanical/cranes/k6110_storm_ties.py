"""mechanical/K-6110 — storm ties at a crane corner that do not share the uplift evenly."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6110"


def _formula(v, ctx):
    count = round(v["ties"])
    uplift = (
        v["wind_factor"] * v["storm_moment"] * v["corner_share"] / v["base"] - v["weight_factor"] * v["corner_weight"]
    )
    stiff = v["elastic_modulus"] * v["tie_area"] / (v["tie_length"] * 1000.0)  # kN/mm
    out = {"uplift": uplift, "tie_stiffness": stiff}
    pull = max(uplift, 0.0)
    step = v["slack_spread"] / (count - 1) if count > 1 else 0.0
    lift, active = 0.0, 0
    for m in range(1, count + 1):  # the ties get tight one after another
        lift = (pull / stiff + step * m * (m - 1) / 2.0) / m
        active = m
        if m == count or lift <= step * m:
            break
    most = stiff * lift
    out |= {
        "even_pull": pull / count,
        "largest_pull": most,
        "least_pull": max(stiff * (lift - step * (count - 1)), 0.0),
        "active_ties": float(active) if pull > 0.0 else 0.0,
        "corner_lift": lift,
    }
    if pull > 0.0:
        out["unevenness"] = most * count / pull
    if v["permissible_pull"] is not None:
        out["utilization"] = 100.0 * most / v["permissible_pull"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", "The tightest tie is above its permissible pull.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Storm ties of a crane corner: uneven pull",
        version="1.0.0",
        summary="Uplift at the corner of a quay or gantry crane in a storm, and the pull in each of its ties when some are looser than others, with the lift of the corner.",
        keywords=(
            "quay crane tie-down uneven load",
            "turnbuckle tie downs share uplift",
            "crane corner uplift hurricane tie down",
            "storm tie slack difference",
            "岸桥 防风 系固 拉力",
            "防风 拉杆 受力 不均",
            "起重机 角部 上拔力",
            "台风 岸桥 防风 拉索",
        ),
        inputs=(
            positive("storm_moment", "Moment of the storm wind about the far side of the crane.", "kN*m", "M"),
            positive("base", "Distance of the corners in the direction of the wind.", "m", "B"),
            Param(
                "corner_share",
                "Share of the side that this corner takes.",
                unit="1",
                symbol="s",
                default=0.5,
                default_reason="two equal corners on a side",
                hard_min=0.01,
                hard_max=1.0,
            ),
            positive("corner_weight", "Smallest load on this corner from the weight of the crane.", "kN", "R_g"),
            Param(
                "wind_factor",
                "Load factor for the wind, from the code you use.",
                unit="1",
                symbol="γ_w",
                default=1.0,
                default_reason="no factor",
                hard_min=0.5,
                hard_max=3.0,
            ),
            Param(
                "weight_factor",
                "Load factor for the weight that holds the corner down.",
                unit="1",
                symbol="γ_g",
                default=1.0,
                default_reason="no factor",
                hard_min=0.1,
                hard_max=1.5,
            ),
            Param(
                "ties",
                "Number of ties at this corner.",
                unit="1",
                symbol="n",
                required=True,
                whole=True,
                hard_min=1,
                hard_max=12,
            ),
            positive("tie_area", "Steel area of one tie.", "mm**2", "A"),
            positive("tie_length", "Length of a tie that stretches.", "m", "L"),
            optional_zero(
                "slack_spread",
                "Slack of the loosest tie when the tightest one just begins to pull.",
                "mm",
                "g",
                "all ties equally tight",
            ),
            positive("permissible_pull", "Permissible pull of one tie.", "kN", "T_a", required=False),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="GPa",
                symbol="E",
                default=210.0,
                default_reason="structural steel",
                hard_min=1.0,
                hard_max=400.0,
            ),
        ),
        outputs=(
            Output("uplift", "Uplift at the corner. Negative: the corner stays down.", "kN", "U"),
            Output("largest_pull", "Pull in the tightest tie.", "kN", "T"),
            Output("even_pull", "Pull with an even share.", "kN", "T_m"),
            Output("unevenness", "Pull in the tightest tie over the even share.", "1", "κ"),
            Output("utilization", "Pull in percent of the permissible one.", "percent", "η"),
            Output("least_pull", "Pull in the loosest tie.", "kN", "T_n"),
            Output("active_ties", "Number of ties that pull.", "1", "m"),
            Output("corner_lift", "How far the corner lifts.", "mm", "u"),
            Output("tie_stiffness", "Pull of one tie for each millimetre.", "kN/mm", "c"),
        ),
        formulas=(
            "U = γ_w·M·s/B − γ_g·R_g, T_m = U/n",
            "c = E·A/L, g_i = g·(i − 1)/(n − 1)",
            "u = (U/c + Σ g_i)/m, Σ over the m ties with g_i < u",
            "T_i = c·(u − g_i), T = c·u, T_n = c·(u − g) ≥ 0",
            "κ = T/T_m, η = T/T_a",
        ),
        assumptions=(
            "All ties are alike and stand upright.",
            "The slack grows in even steps from the tightest to the loosest tie.",
            "The corner is stiff and lifts straight up. The anchors in the ground do not move.",
        ),
        limitations=(
            "Ties at an angle, or on a beam that levels their pull, need another model.",
            "A hinged link plate between two ties can level their pull. Then use the even share.",
            "The wheels carry nothing once the corner lifts. Side forces must go to stowage pins.",
            "Check the anchor in the quay and the lug on the crane as well. They often fail first.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-6109",
            "mechanical/K-7106",
        ),
        formula=_formula,
    )
)
