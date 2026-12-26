"""mechanical/N-4212 — pressures of a moving lift car."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NISTIR_4551, missing, scope_error
from ._smoke import AIR, COEFFICIENT, series

CALC_ID = "mechanical/N-4212"


def _formula(v, ctx):
    shaft, free, inner = v["shaft_area"], v["free_area"], v["building_gap_area"]
    if free >= shaft:
        raise scope_error(
            CALC_ID, "the free section is not smaller than the shaft.", "Take off the section of the car."
        )
    around = 0.83 if v["shaft"] == "single" else 0.94
    gaps = [inner, v["outer_gap_area"]] + ([] if v["lobby_gap_area"] is None else [v["lobby_gap_area"]])
    area, half, above, below = series(*gaps), v["air_density"] / 2.0, v["floors_above"], v["floors_below"]
    lever = shaft * area / (free * inner * around)
    critical = half * (lever * v["car_speed"]) ** 2
    out = {"critical_pressure": critical, "effective_area": area}
    if (above is None) != (below is None):
        raise missing(
            CALC_ID, "the place of the car needs both numbers of floors.", "Give floors_above and floors_below."
        )
    if above is not None:
        path = above * v["flow_coefficient"] * area + around * free * math.hypot(1.0, above / below)
        out["shaft_pressure"] = half * (shaft * v["car_speed"] / path) ** 2
        out["building_pressure"] = out["shaft_pressure"] * (area / inner) ** 2
    held = v["pressurisation"]
    if held is not None:
        out["largest_speed"] = math.sqrt(held / half) / lever
        if held < critical * (1.0 - 1e-9):
            ctx.warn(
                "smoke_can_enter",
                "The moving car can overcome the pressurisation and draw in smoke: use a slower "
                "car, a shaft with several cars or a higher pressure.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Piston effect of a lift car and pressure that holds back smoke (NISTIR 4551)",
        version="1.0.0",
        summary=(
            "Pressures that a moving lift car causes between the building and the lift lobby or shaft, their "
            "upper limit, whether a given pressurisation of the shaft can hold back smoke, and the car speed up "
            "to which it does."
        ),
        keywords=(
            "elevator piston effect",
            "elevator smoke control",
            "hoistway pressurization",
            "elevator evacuation",
            "lift lobby pressure",
            "critical pressure difference",
            "电梯活塞效应",
            "电梯井加压",
            "电梯疏散",
            "电梯前室 压差",
            "轿厢运动",
        ),
        inputs=(
            Param("car_speed", "Speed of the car.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shaft_area", "Section of the shaft.", unit="m**2", symbol="A_s", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "free_area",
                "Free section around the car: that of the shaft less that of the car.",
                unit="m**2",
                symbol="A_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft",
                "Shaft with one car or with several.",
                kind="choice",
                choices=("single", "multiple"),
                default="single",
                default_reason="safe side",
            ),
            Param(
                "building_gap_area",
                "Gaps on one floor between building and lobby, or between building and shaft without a lobby.",
                unit="m**2",
                symbol="A_ir",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outer_gap_area",
                "Gaps on one floor between building and outdoors.",
                unit="m**2",
                symbol="A_io",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lobby_gap_area",
                "Gaps on one floor between lobby and shaft; leave out without a lobby.",
                unit="m**2",
                symbol="A_rs",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "floors_above",
                "Floors above the car.",
                symbol="N_a",
                hard_min=0.0,
                hard_max=1000.0,
                whole=True,
                required=False,
            ),
            Param(
                "floors_below",
                "Floors below the car.",
                symbol="N_b",
                hard_min=1.0,
                hard_max=1000.0,
                whole=True,
                required=False,
            ),
            Param(
                "pressurisation",
                "Least pressure of the lobby, or of the shaft without a lobby, above that of the building with the car at rest.",
                unit="Pa",
                symbol="Δp_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            COEFFICIENT,
            AIR,
        ),
        outputs=(
            Output(
                "critical_pressure",
                "Upper limit of the pressure from the piston effect; a higher pressurisation holds back smoke.",
                "Pa",
                "Δp_c",
            ),
            Output(
                "building_pressure",
                "Pressure between building and lobby or shaft with the car at this floor.",
                "Pa",
                "Δp_ri",
            ),
            Output("shaft_pressure", "Pressure between outdoors and shaft with the car at this floor.", "Pa", "Δp_so"),
            Output("effective_area", "Effective area on one floor from the shaft to the outdoors.", "m**2", "A_e"),
            Output("largest_speed", "Largest car speed for the given pressurisation.", "m/s", "v_m"),
        ),
        formulas=(
            "A_e = (1/A_rs² + 1/A_ir² + 1/A_io²)^(−1/2), without A_rs if there is no lobby",
            "Δp_c = (ρ/2)·[A_s·A_e·v/(A_a·A_ir·C_c)]²",
            "Δp_so = (ρ/2)·{A_s·v/[N_a·C·A_e + C_c·A_a·(1 + (N_a/N_b)²)^(1/2)]}²",
            "Δp_ri = Δp_so·(A_e/A_ir)²",
            "C_c = 0.83 for a single car, 0.94 in a shaft with several",
            "v_m = [A_a·A_ir·C_c/(A_s·A_e)]·(2·Δp_g/ρ)^(1/2)",
        ),
        assumptions=(
            "A car that goes down draws air into the shaft above it; one that goes up does so below it.",
            "Stack effect, wind and fans are left out. The shaft has no open vents.",
            "All floors have the same gaps.",
        ),
        limitations=(
            "Without fire protection lifts must not be used for escape, whatever the pressure.",
            "Other shafts with large gaps change the flows and need a network calculation.",
            "Cars that move side by side in a shared shaft behave like a single one: choose single.",
        ),
        sources=(NISTIR_4551,),
        related=(
            "mechanical/N-4206",
            "mechanical/N-4207",
            "mechanical/N-4205",
        ),
        formula=_formula,
    )
)
