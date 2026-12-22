"""mechanical/M-4007 — contact ratio of a cylindrical gear pair."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gear import INVOLUTE, ISO_53, MESH, mesh

CALC_ID = "mechanical/M-4007"


def _formula(v, ctx):
    m = mesh(CALC_ID, v)
    if m.interferes:
        ctx.warn(
            "interference",
            "A tip reaches below the base circle of the other gear: the involutes end there and the teeth interfere. Use "
            "smaller tip diameters or a profile shift.",
        )
    path = min(m.reach_1, m.line) + min(m.reach_2, m.line) - m.line
    transverse = path / m.p_bt
    overlap = v["face_width"] * math.sin(m.first.beta) / (math.pi * m.first.m_n)
    if transverse + overlap < 1.0 - 1e-9:
        ctx.warn("contact_lost", "Fewer than one pair of teeth is in contact on average; the drive loses contact.")
    pitch_1 = m.first.d_b / 2.0 * math.tan(m.alpha_wt)
    root = [g.d - 2.0 * g.m_n * (1.25 - g.x) for g in (m.first, m.second)]
    return {
        "transverse_contact_ratio": transverse,
        "overlap_ratio": overlap,
        "total_contact_ratio": transverse + overlap,
        "path_of_contact": path,
        "approach_path": min(m.reach_2, m.line) - (m.line - pitch_1),
        "recess_path": min(m.reach_1, m.line) - pitch_1,
        "base_pitch": m.p_bt,
        "working_pressure_angle": math.degrees(m.alpha_wt),
        "centre_distance_result": m.a,
        "tip_clearance_1": m.a - (m.tip_1 + root[1]) / 2.0,
        "tip_clearance_2": m.a - (m.tip_2 + root[0]) / 2.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Contact ratio of a gear pair",
        version="1.0.0",
        summary=(
            "Transverse contact ratio, overlap ratio and total contact ratio of external spur and helical gears from the "
            "path of contact, with a check that the tips stay on the involute of the other gear."
        ),
        keywords=(
            "contact ratio",
            "transverse contact ratio",
            "overlap ratio",
            "face contact ratio",
            "path of contact",
            "gear interference",
            "重合度",
            "端面重合度",
            "纵向重合度",
            "啮合线长度",
            "齿轮干涉",
        ),
        inputs=(
            *MESH,
            Param(
                "face_width",
                "Common face width; only helical teeth gain an overlap ratio from it.",
                unit="mm",
                symbol="b",
                default=0.0,
                default_reason="overlap ratio not wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("transverse_contact_ratio", "Transverse contact ratio.", "1", "ε_α"),
            Output("overlap_ratio", "Overlap ratio of helical teeth.", "1", "ε_β"),
            Output("total_contact_ratio", "Total contact ratio.", "1", "ε_γ"),
            Output("path_of_contact", "Length of the path of contact.", "mm", "g_α"),
            Output("approach_path", "Path before the pitch point, with the pinion driving.", "mm", "g_f"),
            Output("recess_path", "Path after the pitch point, with the pinion driving.", "mm", "g_a"),
            Output("base_pitch", "Transverse base pitch.", "mm", "p_bt"),
            Output("working_pressure_angle", "Transverse working pressure angle.", "deg", "α_wt"),
            Output("centre_distance_result", "Centre distance used.", "mm", "a"),
            Output("tip_clearance_1", "Clearance of the pinion tip over a root cut 1.25·m_n deep.", "mm", "c_1"),
            Output("tip_clearance_2", "Clearance of the gear tip over a root cut 1.25·m_n deep.", "mm", "c_2"),
        ),
        formulas=(
            "g_α = [√(d_a1² − d_b1²) + √(d_a2² − d_b2²)]/2 − a·sin α_wt",
            "p_bt = π·m_n·cos α_t/cos β",
            "ε_α = g_α/p_bt",
            "ε_β = b·sin β/(π·m_n)",
            "ε_γ = ε_α + ε_β",
        ),
        assumptions=(
            "Undeformed teeth without tip relief; the involute reaches from the tip down to the last point of contact.",
            "Without a centre distance the gears mesh without backlash.",
        ),
        limitations=(
            "A tip chamfer or tip relief shortens the path; enter the diameter where the involute ends.",
            "Whether the root fillet of the cutter reaches into the path of contact is not checked.",
            "External gears with parallel axes.",
        ),
        sources=(INVOLUTE, ISO_53),
        related=("mechanical/M-4003", "mechanical/M-4005", "mechanical/M-4011"),
        formula=_formula,
    )
)
