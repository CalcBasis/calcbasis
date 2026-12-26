"""mechanical/J-8208 — cross-laminated timber shear wall (SDPWS)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SDPWS_LOAD, SDPWS_METHOD, SDPWS_SCOPE, missing, scope_error, sdpws2027, sdpws_factor

CALC_ID = "mechanical/J-8208"


_CONNECTOR = 2605.0 * 0.0044482216152605  # kN, nominal shear of one angle connector
_NAIL = 6700.0 * 0.1751268369864566 / 1000.0  # kN/mm, slip stiffness of one nail


def _formula(v, ctx):
    height, length, panels = v["height"], v["panel_length"], v["panels"]
    ratio, faces = height / length, 2 if v["faces"] == "both" else 1
    if not 2.0 * (1.0 - 1e-9) <= ratio <= 4.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, f"h/b_s is {ratio:.3g}, and the limits are 2 and 4.", "Change the panel length.")
    if v["connectors"] < 2:
        raise scope_error(CALC_ID, "each panel needs two angle connectors at least.", "Add connectors.")
    least = 88.9 if faces == 1 else 174.625
    if v["thickness"] < least * (1.0 - 1e-9):
        raise scope_error(
            CALC_ID, "panels must be 3.5 in thick, or 6.875 in with connectors on both faces.", "Use thicker panels."
        )
    wall = panels * length
    if v["arm"] is not None and v["arm"] > wall:
        raise scope_error(CALC_ID, "arm is longer than the wall.", "Check arm.")
    if (v["bending_stiffness"] is None) != (v["shear_stiffness"] is None):
        raise missing(CALC_ID, "the drift needs bending_stiffness and shear_stiffness.", "Give both or none.")
    gravity = min(1.0, 1.0 - 2.0 * (0.42 - v["gravity"]))
    nominal = v["connectors"] * faces * _CONNECTOR / length * gravity
    unit = nominal * sdpws_factor(v["load"], v["method"])
    strength = unit * wall
    pull = (2.0 if v["load"] == "seismic" else 1.5) * strength * height / (v["arm"] or wall)
    shear = v["force"] / wall
    panel = 0.0
    if v["bending_stiffness"] is not None:
        # kN/m * m * m3 / (kN m2) = m; kN/m * m / (kN/mm) = mm
        panel = 1000.0 * shear * length * height**3 / (3.0 * v["bending_stiffness"])
        panel += shear * height / v["shear_stiffness"]
    slip = v["force"] / (8.0 * v["connectors"] * faces * panels) / _NAIL
    nails = 3.0 * slip + (2.0 * slip * ratio if panels > 1 else 0.0)
    turning = v["anchor_slip"] * height / wall
    if v["force"] > strength * (1.0 + 1e-9):
        ctx.warn("overloaded", "The force is larger than the shear strength.")
    return {
        "utilization": v["force"] / strength,
        "design_shear": strength,
        "unit_strength": unit,
        "nominal_shear": nominal,
        "gravity_factor": gravity,
        "aspect_ratio": ratio,
        "edge_connectors": math.ceil(v["connectors"] * ratio - 1e-9) if panels > 1 else 0,
        "hold_down": pull,
        "drift": panel + nails + turning,
        "panel_part": panel,
        "nail_part": nails,
        "rotation_part": turning,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cross-laminated timber shear wall (SDPWS)",
        version="1.0.0",
        summary="Shear strength, drift, hold-down force and number of edge connectors of a platform-framed cross-laminated timber shear wall with the prescribed nailed angle connectors, for wind or earthquake.",
        keywords=(
            "CLT",
            "cross-laminated timber",
            "mass timber",
            "shear wall",
            "angle connector",
            "aspect ratio",
            "hold-down",
            "drift",
            "正交胶合木",
            "剪力墙",
            "角件",
            "抗拔",
            "层间位移",
            "重木结构",
            "SDPWS",
            "SDPWS 2027",
            "AWC",
            "ASD",
            "LRFD",
            "美国木结构",
        ),
        inputs=(
            SDPWS_LOAD,
            SDPWS_METHOD,
            Param("height", "Height of the panels.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "panel_length", "Length of one panel.", unit="m", symbol="b_s", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "panels",
                "Number of equal panels side by side.",
                symbol="m",
                required=False,
                default=1,
                default_reason="one panel",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "connectors",
                "Angle connectors along the bottom of one panel on one face. The top has the same number.",
                symbol="n",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "faces",
                "Faces of the panel with connectors.",
                kind="choice",
                choices=("one", "both"),
                required=False,
                default="one",
                default_reason="one face",
            ),
            Param(
                "thickness", "Thickness of the panels.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "gravity",
                "Specific gravity of the panels. Below 0.42 it lowers the strength.",
                symbol="G",
                required=False,
                default=0.42,
                default_reason="spruce-pine-fir, no reduction",
                hard_min=0.35,
                hard_max=0.73,
            ),
            Param(
                "force",
                "Shear force on the wall.",
                unit="kN",
                symbol="V",
                required=False,
                default=0.0,
                default_reason="capacity only",
                hard_min=0.0,
            ),
            Param(
                "arm",
                "Distance between the tie-down and the centre of the compression zone.",
                unit="m",
                symbol="z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_stiffness",
                "Bending stiffness of one panel in its plane.",
                unit="kN*m**2",
                symbol="EI",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_stiffness",
                "Shear stiffness of the panels in their plane, per length.",
                unit="kN/mm",
                symbol="GA",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "anchor_slip",
                "Vertical give of the tie-down and of the compression end under the force.",
                unit="mm",
                symbol="Δ_a",
                required=False,
                default=0.0,
                default_reason="stiff tie-down",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("design_shear", "Shear strength of the wall.", "kN", "V_r"),
            Output("unit_strength", "Shear strength per length.", "kN/m", "ν_r"),
            Output("nominal_shear", "Nominal unit shear capacity.", "kN/m", "ν_s"),
            Output("gravity_factor", "Factor for the specific gravity.", "1", "C_G"),
            Output("aspect_ratio", "Height over length of a panel.", "1", "h/b_s"),
            Output("edge_connectors", "Plate connectors on each vertical joint and face. 0 for one panel.", "1", "n_v"),
            Output(
                "hold_down", "Uplift for the design of the tie-down at the shear strength, before dead load.", "kN", "T"
            ),
            Output(
                "drift", "Drift under the force. Without EI and GA it holds the slip and the turning only.", "mm", "δ"
            ),
            Output("panel_part", "Drift from bending and shear of the panels.", "mm", "δ_p"),
            Output("nail_part", "Drift from slip of the nails.", "mm", "δ_n"),
            Output("rotation_part", "Drift from the give of the tie-down.", "mm", "δ_a"),
        ),
        formulas=(
            "ν_s = n·(2605 lb/b_s)·C_G for each face, C_G = 1 for G ≥ 0.42, 0.86 at G = 0.35",
            "ν_r = ν_s/2.8 (seismic, ASD), 0.5·ν_s (seismic, LRFD), ν_s/2 (wind, ASD), 0.8·ν_s (wind, LRFD)",
            "V_r = ν_r·m·b_s, T = k·V_r·h/z, k = 2 (seismic), 1.5 (wind)",
            "n_v = n·h/b_s, rounded up",
            "δ = ν·b_s·h³/(3·EI) + ν·h/GA + 3·Δ_n + 2·Δ_n·h/b_s + Δ_a·h/(m·b_s)",
            "Δ_n = V_nail/6700 lb/in, 8 nails in each connector; the term with h/b_s is 0 for one panel",
        ),
        assumptions=(
            "The connectors, their eight nails of 16d and their bolts are those that B.3.2 and B.3.3 prescribe.",
            "Without arm the tie-down force uses the whole length of the wall; the real arm is shorter, so give it for the design.",
            "The wall is one storey high within a platform frame and has a tie-down at each end.",
        ),
        limitations=(
            SDPWS_SCOPE,
            "The dead load is not taken off the tie-down force, and the force from the storeys above comes on top.",
            "Walls with openings and connectors of other makes are not covered.",
            "The higher earthquake factors for walls of narrow panels only need h/b_s of 3.5 or more in every panel.",
            "The compression zone, the panel itself and the floor joints need their own check, and tie-downs may give 0.185 in at most in each storey.",
        ),
        sources=(
            sdpws2027(
                "4.1.4, 4.6, Appendix B",
                "Shear capacities, connectors, tie-downs and deflection of cross-laminated timber shear walls.",
            ),
        ),
        related=(
            "mechanical/J-8204",
            "mechanical/J-8207",
            "mechanical/J-8302",
            "mechanical/J-8301",
        ),
        formula=_formula,
    )
)
