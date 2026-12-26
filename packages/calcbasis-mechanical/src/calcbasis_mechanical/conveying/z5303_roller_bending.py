"""mechanical/Z-5303 — bending of a conveyor roller and its axle."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ROLLER_BEAM

CALC_ID = "mechanical/Z-5303"


def _formula(v, ctx):
    outer, wall, span, force = v["tube_diameter"], v["tube_wall"], v["bearing_span"], v["roller_force"]
    if wall > outer / 2.0 * (1.0 + 1e-12):
        raise CalcError("invalid_value", f"{CALC_ID}: the wall is thicker than the radius.", hint="Check the units.")
    width = span if v["load_width"] is None else v["load_width"]
    if width > span * (1.0 + 1e-9):
        raise CalcError("invalid_value", f"{CALC_ID}: the load is wider than the span.", hint="Give at most the span.")
    ratio = max(0.0, 1.0 - 2.0 * wall / outer)
    inertia = math.pi * wall * (outer - wall) * outer**2 * (1.0 + ratio**2) / 16.0
    bending = 1000.0 * v["tube_modulus"] * inertia
    slope = force * (3.0 * span**2 - width**2) / (48.0 * bending)
    out = {
        "tube_stress": force * (2.0 * span - width) / 8.0 * outer / 2.0 / inertia,
        "tube_deflection": force * (8.0 * span**3 - 4.0 * span * width**2 + width**3) / (384.0 * bending),
        "tube_slope": math.degrees(slope),
    }
    axle, gap = v["axle_diameter"], v["frame_gap"]
    if (axle is None) != (gap is None):
        raise CalcError("missing_input", f"{CALC_ID}: the axle needs axle_diameter and frame_gap.", hint="Give both.")
    if axle is not None:
        if axle >= outer - 2.0 * wall:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the axle does not fit into the tube.", hint="Check the units."
            )
        stiff = 1000.0 * v["axle_modulus"] * math.pi * axle**4 / 64.0
        turn = force * gap * span / (4.0 * stiff)
        out["axle_stress"] = 16.0 * force * gap / (math.pi * axle**3)
        out["axle_deflection"] = force * gap**2 * (2.0 * gap + 3.0 * span) / (12.0 * stiff)
        out["axle_slope"] = math.degrees(turn)
        out["bearing_tilt"] = math.degrees(abs(turn - slope))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending of a conveyor roller and its axle",
        version="1.0.0",
        summary="Stress and deflection of the tube of a conveyor roller, bending of its fixed axle, and how far both tilt against each other in the bearings.",
        keywords=(
            "conveyor roller deflection",
            "roller tube bending",
            "roller axle",
            "bearing tilt",
            "roller strength",
            "辊子挠度",
            "辊子管体强度",
            "辊子轴弯曲",
            "滚筒挠度",
            "轴承偏斜",
        ),
        inputs=(
            Param(
                "roller_force",
                "Force on the roller, for example from mechanical/Z-5301.",
                unit="N",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tube_diameter",
                "Outer diameter of the tube.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tube_wall", "Wall thickness of the tube.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "bearing_span",
                "Distance between the bearings.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_width",
                "Width over which the load rests, in the middle of the roller; left out, the whole span.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axle_diameter",
                "Diameter of the fixed axle.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "frame_gap",
                "Distance from the bearing to the support of the axle in the frame.",
                unit="mm",
                symbol="c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tube_modulus",
                "Young's modulus of the tube.",
                unit="GPa",
                symbol="E_t",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axle_modulus",
                "Young's modulus of the axle.",
                unit="GPa",
                symbol="E_a",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("tube_stress", "Bending stress in the tube.", "MPa", "σ_t"),
            Output("tube_deflection", "Deflection of the tube against its bearings.", "mm", "y_t"),
            Output("tube_slope", "Slope of the tube at the bearings.", "deg", "θ_t"),
            Output("axle_stress", "Bending stress in the axle.", "MPa", "σ_a"),
            Output("axle_deflection", "Deflection of the axle at the bearings.", "mm", "y_a"),
            Output("axle_slope", "Slope of the axle at the bearings.", "deg", "θ_a"),
            Output("bearing_tilt", "Tilt between inner and outer ring.", "deg", "θ_b"),
        ),
        formulas=(
            "I = π/64·(D⁴ − (D − 2·t)⁴), σ_t = F·(2·L − b)/8·D/(2·I)",
            "y_t = F·(8·L³ − 4·L·b² + b³)/(384·E_t·I), θ_t = F·(3·L² − b²)/(48·E_t·I)",
            "σ_a = 16·F·c/(π·d³), θ_a = F·c·L/(4·E_a·I_a), y_a = F·c²·(2·c + 3·L)/(12·E_a·I_a)",
            "θ_b = |θ_a − θ_t|",
        ),
        assumptions=(
            "The load is spread evenly over its width in the middle of the roller.",
            "The axle is fixed against turning but free to bend in the frame.",
        ),
        limitations=(
            "Dents of a thin tube below hard edges, and joints of tube and bearing seat, are not covered.",
            "The stress in the tube alternates as the roller turns; the stress in a fixed axle does not.",
        ),
        sources=(ROLLER_BEAM,),
        related=(
            "mechanical/Z-5301",
            "mechanical/Z-4001",
            "mechanical/M-2101",
        ),
        formula=_formula,
    )
)
