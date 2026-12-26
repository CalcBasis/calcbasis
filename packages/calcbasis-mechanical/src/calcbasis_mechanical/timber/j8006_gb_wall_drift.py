"""mechanical/J-8006 — drift of a light timber shear wall (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, missing

CALC_ID = "mechanical/J-8006"


def _formula(v, ctx):
    height, length, force = 1000.0 * v["height"], 1000.0 * v["length"], 1000.0 * v["force"]
    inertia = v["inertia"]
    if inertia is None:
        if v["chord_area"] is None:
            raise missing(CALC_ID, "give chord_area or inertia.", "The bending of the wall needs one of them.")
        inertia = v["chord_area"] * length**2 / 2.0
    stiffness = v["modulus"] * inertia
    bending = force * height**3 / (3.0 * stiffness) + 1e6 * v["moment"] * height**2 / (2.0 * stiffness)
    shear = force * height / (length * 1000.0 * v["shear_stiffness"])
    anchor = height * v["anchor_slip"] / length
    turn = v["rotation"] * height
    drift = bending + shear + anchor + turn
    if 250.0 * drift > height * (1.0 + 1e-9):
        ctx.warn("too_soft", "The movement is above 1/250 of the height.")
    return {
        "drift": drift,
        "drift_ratio": drift / height,
        "utilization": 250.0 * drift / height,
        "bending_part": bending,
        "shear_part": shear,
        "anchor_part": anchor,
        "rotation_part": turn,
        "inertia_used": inertia,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Drift of a light timber shear wall (GB 50005)",
        version="1.0.0",
        summary="Horizontal movement at the top of a nailed shear wall from bending, panel shear, hold-down slip and the rotation of the storeys below, against 1/250 of the height.",
        keywords=(
            "shear wall",
            "drift",
            "deflection",
            "displacement",
            "storey drift",
            "剪力墙",
            "水平位移",
            "层间位移",
            "GB 50005",
            "timber",
            "light timber frame",
            "木结构",
            "轻型木结构",
        ),
        inputs=(
            Param(
                "force",
                "Shear force at the top of the wall.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment",
                "Moment at the top of the wall from the storeys above.",
                unit="kN*m",
                symbol="M",
                required=False,
                default=0.0,
                default_reason="top storey",
                hard_min=0.0,
            ),
            Param("height", "Height of the wall.", unit="m", symbol="H_w", hard_min=0.0, hard_min_exclusive=True),
            Param("length", "Length of the wall.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shear_stiffness",
                "Shear stiffness of the wall from Table N.0.2, times 1.25 for wind or earthquake.",
                unit="kN/mm",
                symbol="K_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Modulus of elasticity of the end members.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chord_area",
                "Area of the end member at one end. Or give inertia.",
                unit="mm**2",
                symbol="A_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inertia",
                "Transformed moment of inertia of the wall.",
                unit="mm**4",
                symbol="I",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "anchor_slip",
                "Vertical movement of the hold-down and the sill plate, from the maker of the hold-down.",
                unit="mm",
                symbol="d_a",
                required=False,
                default=0.0,
                default_reason="a stiff anchor",
                hard_min=0.0,
            ),
            Param(
                "rotation",
                "Rotation of the storeys below, added up, in radians.",
                symbol="θ_i",
                required=False,
                default=0.0,
                default_reason="lowest storey",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("drift", "Movement at the top.", "mm", "Δ"),
            Output("drift_ratio", "Movement over the height.", "1", "θ"),
            Output("utilization", "Movement over the limit of 1/250 of the height.", "1", "U"),
            Output("bending_part", "Part from bending.", "mm", "Δ_1"),
            Output("shear_part", "Part from the shear of the panels and nails.", "mm", "Δ_2"),
            Output("anchor_part", "Part from the hold-down.", "mm", "Δ_3"),
            Output("rotation_part", "Part from the rotation below.", "mm", "Δ_4"),
            Output("inertia_used", "Moment of inertia that was used.", "mm**4", "I_w"),
        ),
        formulas=(
            "Δ = Δ_1 + Δ_2 + Δ_3 + Δ_4",
            "Δ_1 = V·H_w³/(3·E·I) + M·H_w²/(2·E·I)",
            "Δ_2 = V·H_w/(L·K_w), Δ_3 = H_w·d_a/L, Δ_4 = θ_i·H_w",
            "without I: I = A_c·L²/2",
            "limit: Δ ≤ H_w/250",
        ),
        assumptions=(
            "Panels on one side, nailed.",
            "Without the moment of inertia only the two end members count, at a distance equal to the length of the wall.",
        ),
        limitations=(
            GB_SCOPE,
            "The equation is approximate. For the limit of 1/250 use the loads of wind and frequent earthquakes.",
        ),
        sources=(gb50005("9.3.8, 4.1.10, Annex N", "Equation 9.3.8 and the limit of the storey drift."),),
        related=(
            "mechanical/J-8004",
            "mechanical/J-8005",
            "mechanical/J-8007",
        ),
        formula=_formula,
    )
)
