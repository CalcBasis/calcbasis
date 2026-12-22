"""mechanical/M-4610 — crossed helical gears (screw gears): geometry, sliding and efficiency."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-4610"
SCREW = Source(
    title="Two helical gears on crossed shafts",
    license_status="own_derivation",
    note="Both gears share one normal rack, so m_n and α_n are the same and Σ = β_1 + β_2, right-hand helices counted positive. The teeth touch in one point "
    "that runs along the straight common normal through the pitch point. At the distance s its radius is √[(r + s·sin α_n)² + (s·cos α_n·cos β)²]; the tip "
    "circles end the contact. The forces follow from the normal force and friction along the teeth.",
)


def _path(radius: float, tip: float, alpha: float, beta: float) -> float:
    """Way along the common normal from the pitch point to the tip circle."""
    a = math.sin(alpha) ** 2 + (math.cos(alpha) * math.cos(beta)) ** 2
    b = radius * math.sin(alpha)
    return (math.sqrt(b**2 + a * (tip**2 - radius**2)) - b) / a


def _formula(v, ctx):
    z1, z2 = (whole(CALC_ID, v[f"teeth_{i}"], f"the number of teeth of gear {i}", 1) for i in (1, 2))
    if (v["helix_angle_2"] is None) == (v["shaft_angle"] is None):
        raise CalcError(
            "missing_input" if v["shaft_angle"] is None else "conflicting_inputs",
            f"{CALC_ID}: give either helix_angle_2 or shaft_angle.",
            hint="shaft_angle = helix_angle_1 + helix_angle_2, right-hand helices positive.",
        )
    first = v["helix_angle_1"]
    second = v["shaft_angle"] - first if v["helix_angle_2"] is None else v["helix_angle_2"]
    angle = first + second
    if abs(second) >= 89.0 or not 0.0 < angle <= 90.0 * (1.0 + 1e-12):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: helix angles of {first:g}° and {second:g}° give a shaft angle of {angle:g}°.",
            hint="The shaft angle has to be above 0° and up to 90°. Use mechanical/M-4002 for parallel shafts.",
        )
    b1, b2, alpha = math.radians(first), math.radians(second), math.radians(v["pressure_angle"])
    module, sigma = v["normal_module"], math.radians(angle)
    d1, d2 = module * z1 / math.cos(b1), module * z2 / math.cos(b2)
    height = v["addendum_factor"] * module
    paths = [_path(d / 2.0, d / 2.0 + height, alpha, b) for d, b in ((d1, b1), (d2, b2))]
    reach = sum(paths)
    contact = reach / (math.pi * module * math.cos(alpha))
    out = {
        "helix_angle_2_result": second,
        "shaft_angle_result": angle,
        "pitch_diameter_1": d1,
        "pitch_diameter_2": d2,
        "tip_diameter_1": d1 + 2.0 * height,
        "tip_diameter_2": d2 + 2.0 * height,
        "centre_distance": (d1 + d2) / 2.0,
        "ratio": z2 / z1,
        "contact_ratio": contact,
        "face_width_1": 2.0 * max(paths) * math.cos(alpha) * abs(math.sin(b1)),
        "face_width_2": 2.0 * max(paths) * math.cos(alpha) * abs(math.sin(b2)),
    }
    if contact < 1.0:
        ctx.warn("contact_ratio_low", "Less than one pair of teeth is in contact. The gears do not run on evenly.")
    grip = v["friction_coefficient"] / math.cos(alpha)
    top = 1.0 - grip * math.tan(b2)
    bottom = 1.0 + grip * math.tan(b1)
    if v["friction_coefficient"] > 0.0:
        if top <= 0.0 or bottom <= 0.0:
            raise CalcError(
                "no_solution",
                f"{CALC_ID}: with this friction gear 1 cannot turn gear 2.",
                hint="Drive the other gear, use helix angles closer to each other, or lower the friction.",
            )
        out["efficiency"] = 100.0 * top / bottom
        back = (1.0 - grip * math.tan(b1)) / (1.0 + grip * math.tan(b2))
        out["efficiency_back"] = 100.0 * max(back, 0.0)
        if back <= 0.0:
            ctx.warn("self_locking", "Gear 2 cannot turn gear 1.")
    if v["speed_1"] is not None:
        v1 = math.pi * d1 * v["speed_1"] / 6e4
        out["sliding_speed"] = v1 * math.sin(sigma) / math.cos(b2)
        out["speed_2"] = v["speed_1"] * z1 / z2
    if v["torque_1"] is not None:
        mu = v["friction_coefficient"]
        tangential = 2e3 * v["torque_1"] / d1
        normal = tangential / (math.cos(alpha) * math.cos(b1) + mu * math.sin(b1))
        push = normal * (math.cos(alpha) * math.cos(b2) - mu * math.sin(b2))
        out["tangential_force_1"] = tangential / 1e3
        out["tangential_force_2"] = push / 1e3
        out["axial_force_1"] = abs(normal * (math.cos(alpha) * math.sin(b1) - mu * math.cos(b1))) / 1e3
        out["axial_force_2"] = abs(normal * (math.cos(alpha) * math.sin(b2) + mu * math.cos(b2))) / 1e3
        out["radial_force"] = normal * math.sin(alpha) / 1e3
        out["normal_force"] = normal / 1e3
        out["torque_2"] = push * d2 / 2e3
    return out


def _helix(name: str, text: str, symbol: str, required: bool) -> Param:
    return Param(name, text, unit="deg", symbol=symbol, required=required, hard_min=-85.0, hard_max=85.0)


register(
    Calculation(
        id=CALC_ID,
        name="Crossed helical gears: geometry, sliding and efficiency",
        version="1.0.0",
        summary="Diameters, centre distance, contact ratio and useful face width of two helical gears on crossed shafts, with the sliding speed, the "
        "efficiency in both directions and the forces.",
        keywords=(
            "crossed helical gears",
            "screw gears",
            "spiral gears",
            "gears on crossed shafts",
            "skew axis gears",
            "交错轴斜齿轮",
            "螺旋齿轮",
            "交错轴",
            "轴交角",
            "螺旋齿轮效率",
            "滑动速度",
        ),
        inputs=(
            positive("normal_module", "Normal module of both gears.", "mm", "m_n"),
            positive("teeth_1", "Number of teeth of the driving gear.", None, "z_1"),
            positive("teeth_2", "Number of teeth of the driven gear.", None, "z_2"),
            _helix("helix_angle_1", "Helix angle of gear 1. Right-hand positive, left-hand negative.", "β_1", True),
            _helix("helix_angle_2", "Helix angle of gear 2, with its sign.", "β_g2", False),
            optional("shaft_angle", "Angle between the shafts, instead of helix_angle_2.", "deg", "Σ_g"),
            Param(
                "pressure_angle",
                "Normal pressure angle.",
                unit="deg",
                symbol="α_n",
                default=20.0,
                default_reason="usual rack",
                hard_min=10.0,
                hard_max=35.0,
            ),
            positive(
                "addendum_factor",
                "Addendum over module.",
                None,
                "h_a*",
                required=False,
                default=1.0,
                default_reason="full-depth teeth",
            ),
            Param(
                "friction_coefficient",
                "Friction coefficient of the teeth. Zero leaves the friction out.",
                symbol="μ",
                default=0.0,
                default_reason="geometry only",
                hard_min=0.0,
                hard_max=1.0,
            ),
            optional("speed_1", "Speed of gear 1.", "rpm", "n_1"),
            optional("torque_1", "Torque of gear 1.", "N*m", "T_1"),
        ),
        outputs=(
            Output("centre_distance", "Shortest distance of the shafts.", "mm", "a"),
            Output("pitch_diameter_1", "Pitch diameter of gear 1.", "mm", "d_1"),
            Output("pitch_diameter_2", "Pitch diameter of gear 2.", "mm", "d_2"),
            Output("tip_diameter_1", "Tip diameter of gear 1.", "mm", "d_a1"),
            Output("tip_diameter_2", "Tip diameter of gear 2.", "mm", "d_a2"),
            Output("shaft_angle_result", "Angle between the shafts.", "deg", "Σ"),
            Output("helix_angle_2_result", "Helix angle of gear 2.", "deg", "β_2"),
            Output("ratio", "Ratio of the speeds, n_1 over n_2.", "1", "i"),
            Output("contact_ratio", "Pairs of teeth in contact on average.", "1", "ε"),
            Output("face_width_1", "Width of gear 1 that the contact uses.", "mm", "b_1"),
            Output("face_width_2", "Width of gear 2 that the contact uses.", "mm", "b_2"),
            Output("sliding_speed", "Sliding along the teeth at the pitch point.", "m/s", "v_s"),
            Output("efficiency", "Efficiency of the teeth, gear 1 driving.", "percent", "η"),
            Output("efficiency_back", "Efficiency of the teeth, gear 2 driving.", "percent", "η_r"),
            Output("speed_2", "Speed of gear 2.", "rpm", "n_2"),
            Output("torque_2", "Torque of gear 2.", "N*m", "T_2"),
            Output("tangential_force_1", "Tangential force on gear 1.", "kN", "F_t1"),
            Output("tangential_force_2", "Tangential force on gear 2.", "kN", "F_t2"),
            Output("axial_force_1", "Axial force on gear 1.", "kN", "F_a1"),
            Output("axial_force_2", "Axial force on gear 2.", "kN", "F_a2"),
            Output("radial_force", "Force that pushes the gears apart.", "kN", "F_r"),
            Output("normal_force", "Force square to the teeth.", "kN", "F_n"),
        ),
        formulas=(
            "Σ = β_1 + β_2, d_1 = m_n·z_1/cos β_1, d_2 = m_n·z_2/cos β_2, a = (d_1 + d_2)/2",
            "s_i: (d_i/2 + s_i·sin α_n)² + (s_i·cos α_n·cos β_i)² = (d_ai/2)²",
            "ε = (s_1 + s_2)/(π·m_n·cos α_n), b_i = 2·max(s_1, s_2)·cos α_n·|sin β_i|",
            "v_s = v_1·sin Σ/cos β_2, v_1 = π·d_1·n_1",
            "η = (1 − μ'·tan β_2)/(1 + μ'·tan β_1), μ' = μ/cos α_n",
            "F_n = F_t1/(cos α_n·cos β_1 + μ·sin β_1), F_r = F_n·sin α_n",
            "F_t2 = F_n·(cos α_n·cos β_2 − μ·sin β_2), T_2 = F_t2·d_2/2",
            "F_a1 = F_n·|cos α_n·sin β_1 − μ·cos β_1|, F_a2 = F_n·|cos α_n·sin β_2 + μ·cos β_2|",
        ),
        assumptions=(
            "Involute teeth without profile shift, cut with the same rack.",
            "Friction acts along the teeth at the pitch point.",
        ),
        limitations=(
            "The teeth touch in a point only. These gears carry small loads; check wear and scuffing.",
            "Undercut of small gears is not checked; see mechanical/M-4007.",
        ),
        sources=(SCREW,),
        related=("mechanical/M-4002", "mechanical/M-4601", "mechanical/M-4501"),
        formula=_formula,
    )
)
