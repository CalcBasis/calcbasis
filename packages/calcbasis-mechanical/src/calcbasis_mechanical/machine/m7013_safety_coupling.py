"""mechanical/M-7013 — safety coupling with shear pins or spring-loaded balls."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._coupling import COUPLING
from ._drive import positive

CALC_ID = "mechanical/M-7013"


def _formula(v, ctx):
    radius = v["pitch_circle"] / 2000.0
    out = {}
    if v["type"] == "shear_pins":
        if v["pin_diameter"] is None or v["shear_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a coupling with shear pins needs pin_diameter and shear_strength.",
                hint="Give both, or use type ball_detent.",
            )
        area = v["elements"] * v["shear_planes"] * math.pi * v["pin_diameter"] ** 2 / 4.0
        mean = area * v["shear_strength"] * radius
        spread = v["strength_scatter"] / 100.0
        low, high = mean * (1.0 - spread), mean * (1.0 + spread)
        if v["release_torque"] is not None:
            out["required_pin_diameter"] = v["pin_diameter"] * math.sqrt(v["release_torque"] / mean)
    else:
        if v["spring_force"] is None or v["flank_angle"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a coupling with balls needs spring_force and flank_angle.",
                hint="Give both, or use type shear_pins.",
            )
        flank, rub = math.radians(v["flank_angle"]), math.atan(v["friction"])
        swing = v["friction_scatter"] / 100.0
        less, more = (math.atan(v["friction"] * (1.0 + s * swing)) for s in (-1.0, 1.0))
        if flank + more >= math.radians(89.9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the balls jam and do not leave their seats.",
                hint="Use a smaller flank angle or less friction, so that the flank angle plus the friction angle stays below 90°.",
            )
        force = v["elements"] * v["spring_force"]
        mean, low, high = (force * math.tan(flank + x) * radius for x in (rub, less, more))
        if v["release_torque"] is not None:
            out["required_spring_force"] = v["spring_force"] * v["release_torque"] / mean
    out |= {"mean_release_torque": mean, "lowest_release_torque": low, "highest_release_torque": high}
    if v["operating_torque"] is not None:
        out["reserve"] = low / v["operating_torque"]
        if out["reserve"] <= 1.0 + 1e-9:
            ctx.warn("releases_in_service", "The coupling can release at the operating torque.")
    if v["protected_torque"] is not None:
        out["protection"] = v["protected_torque"] / high
        if out["protection"] < 1.0 - 1e-9:
            ctx.warn("no_protection", "The coupling can release only above the torque that the machine stands.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Safety coupling: release torque of shear pins or ball detents",
        version="1.0.0",
        summary="Lowest, mean and highest release torque of a safety coupling with shear pins or spring-loaded balls, compared with "
        "the operating torque and the torque that the machine stands.",
        keywords=(
            "safety coupling",
            "torque limiter",
            "shear pin",
            "ball detent",
            "overload clutch",
            "release torque",
            "安全联轴器",
            "扭矩限制器",
            "剪切销",
            "钢球安全离合器",
        ),
        inputs=(
            Param(
                "type",
                "What releases: pins that shear off, or balls that a spring holds in their seats.",
                kind="choice",
                choices=("shear_pins", "ball_detent"),
            ),
            positive("pitch_circle", "Diameter of the circle through the pins or balls.", "mm", "D"),
            Param("elements", "Number of pins or balls.", symbol="z", whole=True, hard_min=1),
            positive("pin_diameter", "Diameter of the pin where it shears.", "mm", "d", required=False),
            positive("shear_strength", "Mean ultimate shear strength of the pins.", "MPa", "τ_B", required=False),
            Param(
                "shear_planes",
                "Sections in which each pin shears.",
                symbol="m",
                whole=True,
                default=1,
                default_reason="pin between two flanges",
                hard_min=1,
                hard_max=2,
            ),
            Param(
                "strength_scatter",
                "Scatter of the shear strength to both sides.",
                unit="percent",
                symbol="δ_τ",
                default=10.0,
                default_reason="assumed scatter; replace it with results of shear tests",
                hard_min=0.0,
                hard_max=90.0,
            ),
            positive("spring_force", "Spring force on each ball.", "N", "F", required=False),
            Param(
                "flank_angle",
                "Angle of the flank at the ball from the plane of rotation.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=85.0,
            ),
            Param(
                "friction",
                "Friction coefficient between ball and flank.",
                symbol="μ",
                default=0.1,
                default_reason="usual value for greased steel",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "friction_scatter",
                "Scatter of the friction coefficient to both sides.",
                unit="percent",
                symbol="δ_μ",
                default=30.0,
                default_reason="assumed scatter of friction",
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive("release_torque", "Wanted mean release torque.", "N*m", "T_w", required=False),
            positive("operating_torque", "Largest torque in normal service.", "N*m", "T", required=False),
            positive(
                "protected_torque", "Torque that the weakest part of the machine stands.", "N*m", "T_G", required=False
            ),
        ),
        outputs=(
            Output("mean_release_torque", "Mean release torque.", "N*m", "T_R"),
            Output("lowest_release_torque", "Lowest release torque.", "N*m", "T_Rmin"),
            Output("highest_release_torque", "Highest release torque.", "N*m", "T_Rmax"),
            Output("reserve", "Lowest release torque over operating torque.", "1", "S_1"),
            Output("protection", "Protected torque over highest release torque.", "1", "S_2"),
            Output("required_pin_diameter", "Pin diameter for the wanted release torque.", "mm", "d_req"),
            Output("required_spring_force", "Spring force on each ball for the wanted release torque.", "N", "F_req"),
        ),
        formulas=(
            "shear pins: T_R = z·m·(π·d²/4)·τ_B·D/2",
            "T_Rmin = T_R·(1 − δ_τ), T_Rmax = T_R·(1 + δ_τ), d_req = d·√(T_w/T_R)",
            "balls: T_R = z·F·tan(α + ρ)·D/2, tan ρ = μ",
            "T_Rmin with μ·(1 − δ_μ), T_Rmax with μ·(1 + δ_μ), F_req = F·T_w/T_R",
            "S_1 = T_Rmin/T, S_2 = T_G/T_Rmax",
        ),
        assumptions=(
            "All pins or balls carry the same share.",
            "The spring force is taken where the ball leaves its seat.",
        ),
        limitations=(
            "Pins tire under changing torque and then break below the calculated value. Test pins of the same batch.",
            "Friction in the guide of the sliding half raises the release torque of ball couplings. Inertia between the coupling "
            "and the jam still loads the machine.",
        ),
        sources=(COUPLING,),
        related=("mechanical/M-7001", "mechanical/M-7101", "mechanical/M-7109"),
        formula=_formula,
    )
)
