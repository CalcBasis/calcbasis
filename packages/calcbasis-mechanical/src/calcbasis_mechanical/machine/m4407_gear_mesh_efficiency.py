"""mechanical/M-4407 — friction loss of a gear mesh."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._gear import INVOLUTE, ISO_53, MESH, mesh
from ._press_fit import friction
from ._strength import optional

CALC_ID = "mechanical/M-4407"
LOSS = Source(
    title="Friction loss along the path of contact",
    license_status="own_derivation",
    note="At the distance s from the pitch point the flanks slide with s·(ω_1 + ω_2). The mean of force times sliding speed over one pitch gives the loss "
    "H_v·μ·P. When the pairs in contact share the force equally and the contact ratio lies between 1 and 2 this becomes "
    "H_v = π·(u + 1)/(z_1·u·cos β_b)·(1 − ε_α + ε_1² + ε_2²).",
)


def _pairs(before: float, after: float) -> float:
    """Mean over one pitch of the mean sliding distance of the pairs in contact; lengths in pitches."""
    # contact runs from −before to after; the first pair sits at t − before, t from 0 to 1
    total = before + after
    cuts = sorted({0.0, 1.0, total % 1.0, before % 1.0})
    out = 0.0
    for low, high in zip(cuts, cuts[1:], strict=False):
        middle = (low + high) / 2.0
        count = math.floor(total - middle) + 1
        # |s| is linear between the cuts, so the middle gives the exact mean
        out += (high - low) * sum(abs(middle - before + j) for j in range(count)) / count
    return out


def _formula(v, ctx):
    m = mesh(CALC_ID, v)
    if m.interferes:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a tip reaches below the base circle of the other gear.",
            hint="Use smaller tip diameters or a profile shift; see mechanical/M-4007.",
        )
    pitch_1 = m.first.d_b / 2.0 * math.tan(m.alpha_wt)
    after = (m.reach_1 - pitch_1) / m.p_bt
    before = (m.reach_2 - (m.line - pitch_1)) / m.p_bt
    total = before + after
    if total < 1.0 - 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the transverse contact ratio is only {total:.4g}.",
            hint="Give gears that stay in contact; see mechanical/M-4007.",
        )
    if min(before, after) < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pitch point lies outside the path of contact.",
            hint="Choose other tip diameters or profile shifts.",
        )
    if v["load_sharing"] == "equal_pairs":
        slide = _pairs(before, after)
    else:
        slide = (before**2 + after**2) / (2.0 * total)
    u = m.second.z / m.first.z
    factor = 2.0 * math.pi * (1.0 + 1.0 / u) / m.first.z * slide / math.cos(m.first.beta_b)
    loss = v["friction"] * factor
    if loss >= 0.2:
        ctx.warn("loss_high", "The loss is above 20 %. The formula takes the forces as if there were no friction.")
    out = {
        "efficiency": 100.0 * (1.0 - loss),
        "loss_share": 100.0 * loss,
        "loss_factor": factor,
        "transverse_contact_ratio": total,
        "approach_ratio": before,
        "recess_ratio": after,
        "mean_sliding_distance": slide * m.p_bt,
    }
    if v["power"] is not None:
        out["loss_power"] = 1e3 * v["power"] * loss
    if v["pinion_speed"] is not None:
        omega = v["pinion_speed"] * math.pi / 30.0 * (1.0 + 1.0 / u) / 1e3
        out["mean_sliding_speed"] = slide * m.p_bt * omega
        out["largest_sliding_speed"] = max(before, after) * m.p_bt * omega
        out["pitch_line_speed"] = v["pinion_speed"] * math.pi / 30.0 * pitch_1 / math.sin(m.alpha_wt) / 1e3
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gear mesh efficiency",
        version="1.0.0",
        summary="Friction loss and efficiency of an external spur or helical gear mesh from its geometry and a mean friction coefficient, with sliding speeds.",
        keywords=(
            "gear efficiency",
            "gear mesh loss",
            "tooth friction loss",
            "gear power loss",
            "gear loss factor",
            "sliding loss gears",
            "齿轮效率",
            "啮合效率",
            "齿面摩擦损失",
            "啮合损失",
            "齿轮功率损失",
        ),
        inputs=(
            *MESH,
            friction(
                "friction", "Mean friction coefficient of the flanks, about 0.03 to 0.08 with oil.", "μ", required=True
            ),
            Param(
                "load_sharing",
                "equal_pairs: the pairs in contact share the force equally, for spur gears. along_lines: the force is spread evenly over the contact "
                "lines, for helical gears.",
                kind="choice",
                choices=("equal_pairs", "along_lines"),
                default="equal_pairs",
                default_reason="spur gears",
            ),
            optional("power", "Power of the pinion.", "kW", "P"),
            positive("pinion_speed", "Speed of the pinion.", "rpm", "n_1", required=False),
        ),
        outputs=(
            Output("efficiency", "Efficiency of the mesh.", "percent", "η"),
            Output("loss_share", "Share of the power that is lost.", "percent", "ζ"),
            Output("loss_power", "Power that is lost.", "W", "P_v"),
            Output("loss_factor", "Loss factor of the tooth geometry.", "1", "H_v"),
            Output("mean_sliding_speed", "Mean sliding speed of the flanks.", "m/s", "v_g"),
            Output("largest_sliding_speed", "Sliding speed at the worst end of contact.", "m/s", "v_gmax"),
            Output("pitch_line_speed", "Speed of the working circles.", "m/s", "v_w"),
            Output("transverse_contact_ratio", "Transverse contact ratio.", "1", "ε_α"),
            Output("approach_ratio", "Part of it before the pitch point.", "1", "ε_2"),
            Output("recess_ratio", "Part of it after the pitch point.", "1", "ε_1"),
            Output("mean_sliding_distance", "Mean distance of the contact from the pitch point.", "mm", "s_m"),
        ),
        formulas=(
            "ε_1 = [√(d_a1² − d_b1²)/2 − r_b1·tan α_wt]/p_bt, ε_2 in the same way with the gear",
            "ε_α = ε_1 + ε_2, u = z_2/z_1",
            "H_v = 2·π·(1 + 1/u)·s_m/(z_1·p_bt·cos β_b)",
            "equal_pairs, 1 ≤ ε_α ≤ 2: s_m = p_bt·(1 − ε_α + ε_1² + ε_2²)/2",
            "along_lines: s_m = p_bt·(ε_1² + ε_2²)/(2·ε_α)",
            "ζ = μ·H_v, η = 1 − ζ, P_v = ζ·P",
            "v_g = s_m·(ω_1 + ω_2), v_gmax = max(ε_1, ε_2)·p_bt·(ω_1 + ω_2)",
        ),
        assumptions=(
            "The friction coefficient is the same along the path of contact.",
            "The tooth force is that of the drive without friction.",
        ),
        limitations=(
            "Losses of bearings, seals, churning and squeezing of oil are not included.",
            "The friction coefficient depends on load, speed, oil and roughness; the result is as good as this value.",
            "Tip relief lowers the loss; it is not included.",
        ),
        sources=(LOSS, INVOLUTE, ISO_53),
        related=("mechanical/M-4007", "mechanical/M-4011", "mechanical/M-4702"),
        formula=_formula,
    )
)
