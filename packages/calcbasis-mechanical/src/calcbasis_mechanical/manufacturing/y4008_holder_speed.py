"""mechanical/Y-4008 — seat of a hollow tool holder at high speed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TAPER_SEAT, need, scope_error

CALC_ID = "mechanical/Y-4008"


def _formula(v, ctx):
    seat, bore, outer = v["seat_diameter"], v["shank_bore"], v["spindle_diameter"]
    if not bore < seat < outer:
        raise scope_error(CALC_ID, "the diameters do not fit together.", "Bore < seat < outer diameter of the spindle.")
    modulus = v["elastic_modulus"] * 1000.0
    omega = v["speed"] * math.pi / 30.0
    growth = (
        v["density"]
        * 1.0e-12
        * omega**2
        * seat
        * (3.0 + v["poisson"])
        * (outer**2 - bore**2)
        / (16.0 * modulus)
        * 1000.0
    )
    tight = v["interference"]
    ease = (outer**2 + seat**2) / (outer**2 - seat**2) + (seat**2 + bore**2) / (seat**2 - bore**2)
    rest = modulus * tight / 1000.0 / seat / ease
    left = tight - growth
    pressure = rest * max(0.0, left) / tight
    out = {
        "growth_difference": growth,
        "remaining_interference": left,
        "loose_speed": v["speed"] * math.sqrt(tight / growth),
        "rest_pressure": rest,
        "speed_pressure": pressure,
        "seat_torque": math.pi / 2.0 * v["friction"] * pressure * seat**2 * v["seat_length"] / 1000.0,
    }
    if left <= 0.0:
        ctx.warn("seat_loose", "The seat has come loose at this speed: only the face and the drivers hold the tool.")
    if v["drawbar_force"] is not None:
        need(CALC_ID, v, ("face_outer", "face_inner"), "the moment that lifts the face")
        big, small = v["face_outer"], v["face_inner"]
        if small >= big:
            raise scope_error(CALC_ID, "the face contact has no width.", "face_inner must be smaller than face_outer.")
        out["lifting_moment"] = v["drawbar_force"] * (big**2 + small**2) / (8.0 * big)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seat of a hollow tool holder at high speed",
        version="1.0.0",
        summary="Loss of the interference between a hollow shank and the spindle by centrifugal growth, the speed at which the seat comes loose, the pressure and torque left, and the moment that lifts the face.",
        keywords=(
            "HSK",
            "tool holder",
            "high speed spindle",
            "centrifugal growth",
            "drawbar force",
            "interference",
            "高速主轴",
            "刀柄",
            "离心膨胀",
            "拉刀力",
            "空心短锥",
        ),
        inputs=(
            Param(
                "seat_diameter",
                "Mean diameter of the seat.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shank_bore", "Bore of the hollow shank; zero for a solid one.", unit="mm", symbol="d_i", hard_min=0.0
            ),
            Param(
                "spindle_diameter",
                "Outer diameter of the spindle nose.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "interference",
                "Interference on the diameter at rest.",
                unit="um",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed of the spindle.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param("seat_length", "Length of the seat.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "friction",
                "Friction coefficient of the seat.",
                symbol="μ",
                required=False,
                default=0.1,
                default_reason="clean steel, slightly oiled",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of both parts.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "poisson",
                "Poisson's ratio.",
                symbol="ν_p",
                required=False,
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "density",
                "Density of both parts.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=7850.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "drawbar_force",
                "Force that pulls the holder against the face of the spindle.",
                unit="kN",
                symbol="F_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "face_outer",
                "Outer diameter of the face contact.",
                unit="mm",
                symbol="d_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "face_inner",
                "Inner diameter of the face contact.",
                unit="mm",
                symbol="d_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "growth_difference", "Growth of the spindle bore less growth of the shank, on the diameter.", "um", "Δd"
            ),
            Output("remaining_interference", "Interference left at this speed.", "um", "δ_n"),
            Output("loose_speed", "Speed at which the seat comes loose.", "rpm", "n_0"),
            Output("rest_pressure", "Pressure in the seat at rest.", "MPa", "p_0"),
            Output("speed_pressure", "Pressure in the seat at this speed.", "MPa", "p"),
            Output("seat_torque", "Torque that the seat can still carry by friction.", "N*m", "T"),
            Output("lifting_moment", "Bending moment at which one side of the face begins to lift.", "N*m", "M_f"),
        ),
        formulas=(
            "Δd = ρ·ω²·d·(3 + ν_p)·(D² − d_i²)/(16·E)",
            "n_0 = n·√(δ/Δd)",
            "p_0 = E·δ/d / ((D² + d²)/(D² − d²) + (d² + d_i²)/(d² − d_i²))",
            "p = p_0·(1 − (n/n_0)²), T = π/2·μ·p·d²·L",
            "M_f = F_d·(d_1² + d_2²)/(8·d_1)",
        ),
        assumptions=(
            "Shank and spindle are rings of the same elastic material and turn at the same speed.",
            "The taper is so slim that its mean diameter stands for the whole seat.",
        ),
        limitations=(
            "The clamping jaws inside a hollow shank press outwards with the speed and help the seat; this is not in here.",
            "Heat from the spindle bearings changes the interference as well.",
        ),
        sources=(TAPER_SEAT,),
        related=(
            "mechanical/Y-4001",
            "mechanical/Y-4005",
            "mechanical/Y-2010",
        ),
        formula=_formula,
    )
)
