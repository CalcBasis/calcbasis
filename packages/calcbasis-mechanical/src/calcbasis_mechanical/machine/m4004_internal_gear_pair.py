"""mechanical/M-4004 — geometry of an internal gear pair."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gear import INVOLUTE, ISO_53, involute
from ._internal_gear import INTERNAL, RING_PAIR, ring_mesh

CALC_ID = "mechanical/M-4004"


def _formula(v, ctx):
    m = ring_mesh(CALC_ID, v)
    pinion, ring = m.first, m.ring
    deep = v["dedendum_coefficient"]
    root_1 = pinion.d - 2.0 * pinion.m_n * (deep - pinion.x)
    root_2 = ring.d + 2.0 * ring.m_n * (deep + ring.x)
    # the ring tip cannot work inside the point where the line of action touches the base circle of the pinion
    path = m.reach_1 + m.line - max(m.reach_2, m.line)
    if m.reach_2 < m.line * (1.0 - 1e-9):
        ctx.warn(
            "interference",
            "The ring tip reaches below the base circle of the pinion. Give the ring a larger tip diameter or more profile shift.",
        )
    if path <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the teeth do not touch on the line of action.",
            hint="Check the tip diameters and the centre distance.",
        )
    transverse = path / m.p_bt
    overlap = v["face_width"] * math.sin(pinion.beta) / (math.pi * pinion.m_n)
    if transverse + overlap < 1.0 - 1e-9:
        ctx.warn("contact_lost", "Fewer than one pair of teeth is in contact on average; the drive loses contact.")
    thick_1 = pinion.thickness(m.tip_1)
    pitch_2 = math.pi * m.tip_2 / ring.z
    thick_2 = pitch_2 - ring.thickness(m.tip_2)
    if thick_1 < 0.2 * pinion.m_n or thick_2 < 0.2 * ring.m_n:
        ctx.warn("pointed_tip", "A tooth tip is thinner than 0.2 times the module.")
    working = 2.0 * m.a * pinion.z / (ring.z - pinion.z)
    clear_1, clear_2 = (root_2 - m.tip_1) / 2.0 - m.a, (m.tip_2 - root_1) / 2.0 - m.a
    if min(clear_1, clear_2) < 0.0:
        ctx.warn("tip_touches_root", "A tooth tip touches the root of the other gear.")
    # play on the working circle: pitch times the difference of the involutes over a pinion turn
    slack = (involute(math.acos(min(1.0, m.a * math.cos(m.alpha_wt) / m.tight))) - involute(m.alpha_wt)) * m.a
    return {
        "centre_distance_result": m.a,
        "working_pressure_angle": math.degrees(m.alpha_wt),
        "gear_ratio": ring.z / pinion.z,
        "transverse_contact_ratio": transverse,
        "total_contact_ratio": transverse + overlap,
        "reference_diameter_1": pinion.d,
        "reference_diameter_2": ring.d,
        "base_diameter_1": pinion.d_b,
        "base_diameter_2": ring.d_b,
        "tip_diameter_1_result": m.tip_1,
        "tip_diameter_2_result": m.tip_2,
        "root_diameter_1": root_1,
        "root_diameter_2": root_2,
        "working_diameter_1": working,
        "working_diameter_2": working + 2.0 * m.a,
        "tip_thickness_1": thick_1,
        "tip_thickness_2": thick_2,
        "tip_clearance_1": clear_1,
        "tip_clearance_2": clear_2,
        "backlash": max(2.0 * slack, 0.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Internal gear pair geometry",
        version="1.0.0",
        summary="Diameters, centre distance, contact ratio, tip thickness, clearances and backlash of a pinion in a ring gear, spur or helical, with "
        "profile shift.",
        keywords=(
            "internal gear",
            "ring gear geometry",
            "annulus gear",
            "internal gear pair",
            "internal gear centre distance",
            "internal gear contact ratio",
            "内齿轮",
            "内啮合齿轮",
            "齿圈尺寸",
            "内啮合中心距",
            "内啮合重合度",
        ),
        inputs=(
            *RING_PAIR,
            Param(
                "dedendum_coefficient",
                "Dedendum of both gears over the module.",
                unit="1",
                symbol="h_f*",
                default=1.25,
                default_reason="standard basic rack of ISO 53",
                hard_min=0.5,
                hard_max=2.5,
            ),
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
            Output("centre_distance_result", "Centre distance.", "mm", "a_w"),
            Output("working_pressure_angle", "Transverse working pressure angle.", "deg", "α_wt"),
            Output("gear_ratio", "Gear ratio; both gears turn the same way.", "1", "u"),
            Output("transverse_contact_ratio", "Transverse contact ratio.", "1", "ε_α"),
            Output("total_contact_ratio", "Total contact ratio.", "1", "ε_γ"),
            Output("tip_diameter_1_result", "Tip diameter of the pinion.", "mm", "D_a1"),
            Output("tip_diameter_2_result", "Tip diameter of the ring, its inside.", "mm", "D_a2"),
            Output("root_diameter_1", "Root diameter of the pinion.", "mm", "d_f1"),
            Output("root_diameter_2", "Root diameter of the ring.", "mm", "d_f2"),
            Output("reference_diameter_1", "Reference diameter of the pinion.", "mm", "d_1"),
            Output("reference_diameter_2", "Reference diameter of the ring.", "mm", "d_2"),
            Output("base_diameter_1", "Base diameter of the pinion.", "mm", "d_b1"),
            Output("base_diameter_2", "Base diameter of the ring.", "mm", "d_b2"),
            Output("working_diameter_1", "Working pitch diameter of the pinion.", "mm", "d_w1"),
            Output("working_diameter_2", "Working pitch diameter of the ring.", "mm", "d_w2"),
            Output("tip_thickness_1", "Transverse tip thickness of the pinion tooth.", "mm", "s_a1"),
            Output("tip_thickness_2", "Transverse tip thickness of the ring tooth.", "mm", "s_a2"),
            Output("tip_clearance_1", "Clearance between pinion tip and ring root.", "mm", "c_1"),
            Output("tip_clearance_2", "Clearance between ring tip and pinion root.", "mm", "c_2"),
            Output("backlash", "Backlash on the working circles, transverse.", "mm", "j_wt"),
        ),
        formulas=(
            "d = z·m_n/cos β, d_b = d·cos α_t, tan α_t = tan α_n/cos β",
            "inv α_wt = inv α_t + 2·tan α_n·(x_2 − x_1)/(z_2 − z_1)",
            "a_w = (d_b2 − d_b1)/(2·cos α_wt)",
            "D_a1 = d_1 + 2·m_n·(h_a* + x_1), D_a2 = d_2 − 2·m_n·(h_a* − x_2)",
            "d_f1 = d_1 − 2·m_n·(h_f* − x_1), d_f2 = d_2 + 2·m_n·(h_f* + x_2)",
            "ε_α = [√(D_a1² − d_b1²) − √(D_a2² − d_b2²) + 2·a_w·sin α_wt]/(2·p_bt)",
            "p_bt = π·m_n·cos α_t/cos β, ε_γ = ε_α + b·sin β/(π·m_n)",
            "d_w1 = 2·a_w·z_1/(z_2 − z_1), d_w2 = d_w1 + 2·a_w, u = z_2/z_1",
            "c_1 = (d_f2 − D_a1)/2 − a_w, c_2 = (D_a2 − d_f1)/2 − a_w",
        ),
        assumptions=(
            "Exact involutes from the tip down to the last point of contact.",
            "Without a centre distance the pair meshes without backlash.",
        ),
        limitations=(
            "The root diameter of a real ring depends on the shaper cutter.",
            "Whether the tips collide outside the mesh and whether the pinion can be put in is checked by mechanical/M-4010.",
        ),
        sources=(INTERNAL, INVOLUTE, ISO_53),
        related=("mechanical/M-4010", "mechanical/M-4007", "mechanical/M-4701"),
        formula=_formula,
    )
)
