"""mechanical/C-2401 — Safety of a footing against sliding (JGJ 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb import SCOPE, gb50007, gb50135, hk_foundations, jgj6, positive, zero

CALC_ID = "mechanical/C-2401"


def _formula(v, ctx):
    push, mu, k = v["horizontal_force"], v["friction_coefficient"], v["required_safety"]
    base = mu * v["vertical_load"]
    net = v["passive_force"] - v["active_force"]
    total = base + v["side_friction"] + net
    safety = total / push
    if safety < k * (1.0 - 1e-9):
        ctx.warn("sliding", f"The safety against sliding is {safety:.3g}, below the required {k:g}.")
    if v["passive_force"] > 0.0:
        ctx.warn(
            "passive_needs_movement",
            "The soil in front pushes back only after some movement, and only if nobody digs it away.",
        )
    return {
        "safety": safety,
        "utilization": k / safety if safety > 0.0 else 999.0,
        "resistance": total,
        "base_resistance": base,
        "allowable_force": max(total, 0.0) / k,
        "needed_load": max((k * push - v["side_friction"] - net) / mu, 0.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Safety of a footing against sliding (JGJ 6)",
        version="1.0.0",
        summary="Sliding safety of a footing or raft from the friction at the base and at the sides and from the earth pressure in front and behind, to JGJ 6-2011, 5.5.1, with the needed weight.",
        keywords=(
            "footing sliding",
            "sliding resistance",
            "base friction",
            "passive pressure",
            "抗滑移",
            "基底摩擦",
            "被动土压力",
            "稳定性",
            "JGJ 6",
        ),
        inputs=(
            positive("vertical_load", "Smallest vertical load at the base, less buoyancy.", "kN", "N"),
            positive("horizontal_force", "Horizontal force that pushes the footing.", "kN", "Q"),
            positive(
                "friction_coefficient",
                "Friction between base and soil. GB 50007 gives 0.25 to 0.45 for clay, 0.3 to 0.4 for silt, 0.4 to 0.5 for medium and coarse sand, 0.4 to 0.6 for gravel.",
                "1",
                "μ",
                soft_max=0.75,
                range_reason="the largest value of GB 50007, Table 6.7.5-2, for rough hard rock",
            ),
            zero(
                "side_friction",
                "Friction on the sides that run along the force.",
                "kN",
                "F_2",
                "side friction left out, on the safe side",
            ),
            zero(
                "passive_force",
                "Earth pressure in front of the footing that may be counted.",
                "kN",
                "E_p",
                "passive pressure left out, on the safe side",
            ),
            zero(
                "active_force",
                "Earth pressure behind the footing.",
                "kN",
                "E_a",
                "no earth pressure behind the footing, or already part of horizontal_force",
            ),
            positive(
                "required_safety",
                "Required safety: 1.3 to JGJ 6 and GB 50007, 1.5 to the Hong Kong code and for footings on the surface to GB 50135.",
                "1",
                "K_s",
                False,
                default=1.3,
                default_reason="JGJ 6-2011, 5.5.1",
            ),
        ),
        outputs=(
            Output("safety", "Safety against sliding.", "1", "K"),
            Output("utilization", "Required safety over present safety.", "1", "η"),
            Output("resistance", "Total resistance.", "kN", "R"),
            Output("base_resistance", "Friction at the base.", "kN", "F_1"),
            Output("allowable_force", "Largest horizontal force with the required safety.", "kN", "Q_max"),
            Output("needed_load", "Smallest vertical load for the required safety.", "kN", "N_min"),
        ),
        formulas=(
            "F_1 = μ·N, R = F_1 + F_2 + E_p − E_a",
            "K = R/Q, η = K_s/K, Q_max = R/K_s",
            "N_min = (K_s·Q − F_2 − E_p + E_a)/μ",
        ),
        assumptions=(
            "Loads are without partial factors.",
            "The base is level.",
        ),
        limitations=(
            SCOPE,
            "Take the friction coefficient from tests for soft rock and for clay with a plasticity index above 22.",
            "Does not check a slip surface deeper in the soil.",
        ),
        sources=(
            jgj6("5.5.1", "Sliding safety 1.3 with friction and earth pressure."),
            gb50007("6.7.5, Table 6.7.5-2", "Friction coefficients between soil and base; safety 1.3."),
            gb50135("7.4.6", "Safety 1.5 for footings on the surface."),
            hk_foundations("2.5.4", "Safety 1.5."),
        ),
        related=(
            "mechanical/C-1006",
            "mechanical/C-2402",
            "mechanical/C-2001",
        ),
        formula=_formula,
    )
)
