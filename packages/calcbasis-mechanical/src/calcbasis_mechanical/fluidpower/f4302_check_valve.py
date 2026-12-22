"""mechanical/F-4302 — spring-loaded check valve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import pressure
from ._oil import SHARP_EDGE_CD, UFL_ORIFICE, positive

CALC_ID = "mechanical/F-4302"

CHECK_VALVE = Source(
    title="CalcBasis derivation: spring-loaded cone on a sharp seat",
    license_status="own_derivation",
    note="Pressure on the seat area against the spring; the jet that leaves along the cone takes part of the force away. The "
    "opening is the side of the cut cone between seat and poppet.",
)


def _formula(v, ctx):
    seat, half = v["seat_diameter"], math.radians(v["cone_half_angle"])
    face = math.pi / 4.0 * seat**2  # mm²

    def opening(lift: float) -> float:
        edge = lift * math.sin(half)
        return math.pi * edge * (seat - edge * math.cos(half))

    if v["max_lift"] * math.sin(2.0 * half) >= seat or opening(v["max_lift"]) > face:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at the full lift the opening would be larger than the seat itself. No result is returned.",
            hint="Enter the lift up to the stop, about a quarter of the seat diameter or less.",
        )
    lost = 2.0 * v["discharge_coefficient"] * math.cos(half)
    steady = 6e4 * v["discharge_coefficient"] * 1e-6 * math.sqrt(2e5 / v["density"])  # L/min per mm²·√bar

    def drop(lift: float) -> float:
        return 10.0 * (v["spring_preload"] + v["spring_rate"] * lift) / (face - lost * opening(lift))

    def flow(lift: float) -> float:
        return steady * opening(lift) * math.sqrt(drop(lift))

    if face <= lost * opening(v["max_lift"]):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the jet would carry the whole force at the full lift. No result is returned.",
            hint="Enter a smaller lift: the model holds for openings well below the area of the seat.",
        )
    wanted, top = v["flow"], v["max_lift"]
    if wanted >= flow(top):
        lift = top
        fall = (wanted / (steady * opening(top))) ** 2
        ctx.warn(
            "valve_is_fully_open", "The poppet lies at its stop: the pressure drop grows with the square of the flow."
        )
    else:
        low, high = 0.0, top
        for _ in range(200):
            middle = (low + high) / 2.0
            if flow(middle) > wanted:
                high = middle
            else:
                low = middle
        lift = (low + high) / 2.0
        fall = drop(lift)
    return {
        "cracking_pressure": 10.0 * v["spring_preload"] / face,
        "pressure_drop": fall,
        "lift": lift,
        "opening_area": opening(lift),
        "inlet_pressure": v["outlet_pressure"] + fall,
        "flow_at_full_lift": flow(top),
        "power_loss": fall * wanted / 600.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Check valve: cracking pressure, lift and pressure drop at a flow",
        version="1.0.0",
        summary=(
            "Cracking pressure of a spring-loaded check valve from its spring and seat, and the lift, the "
            "pressure drop and the lost power when a flow goes through, with the flow at which the poppet reaches "
            "its stop."
        ),
        keywords=(
            "check valve cracking pressure",
            "check valve pressure drop",
            "check valve spring",
            "poppet lift at flow",
            "non-return valve oil",
            "单向阀",
            "单向阀开启压力",
            "单向阀压降",
            "背压单向阀",
            "锥阀开度",
        ),
        inputs=(
            positive("seat_diameter", "Diameter of the seat edge.", "mm", "d"),
            Param(
                "cone_half_angle",
                "Angle between the cone and its axis.",
                unit="deg",
                symbol="α",
                required=False,
                default=45.0,
                default_reason="cone of 90 degrees",
                hard_min=10.0,
                hard_max=80.0,
            ),
            positive("spring_preload", "Force of the spring with the valve shut.", "N", "F_0"),
            Param("spring_rate", "Rate of the spring.", unit="N/mm", symbol="c", hard_min=0.0),
            positive("max_lift", "Lift up to the stop.", "mm", "x_max"),
            positive("flow", "Flow through the valve.", "L/min", "Q"),
            pressure(
                "outlet_pressure",
                "Pressure behind the valve.",
                "p_2",
                required=False,
                default=0.0,
                default_reason="free outlet",
            ),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the opening.",
                symbol="C_d",
                required=False,
                default=SHARP_EDGE_CD,
                default_reason="sharp edge in turbulent flow",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("cracking_pressure", "Pressure difference at which the valve starts to open.", "bar", "Δp_0"),
            Output("pressure_drop", "Pressure drop at the flow.", "bar", "Δp"),
            Output("lift", "Lift of the poppet.", "mm", "x"),
            Output("opening_area", "Area of the opening.", "mm**2", "A_x"),
            Output("inlet_pressure", "Pressure in front of the valve.", "bar", "p_1"),
            Output("flow_at_full_lift", "Flow at which the poppet reaches its stop.", "L/min", "Q_max"),
            Output("power_loss", "Power turned into heat.", "kW", "P_V"),
        ),
        formulas=(
            "A = π·d²/4, Δp_0 = F_0/A",
            "A_x = π·x·sin α·(d − x·sin α·cos α)",
            "Δp·(A − 2·C_d·A_x·cos α) = F_0 + c·x",
            "Q = C_d·A_x·√(2·Δp/ρ)",
            "p_1 = p_2 + Δp, P_V = Δp·Q",
            "at the stop: Δp = ρ/2·[Q/(C_d·A_x(x_max))]²",
        ),
        assumptions=(
            (
                "Turbulent flow; the jet leaves along the cone, and the pressure behind the poppet is that of the "
                "outlet."
            ),
            ("The weight and the friction of the poppet are left out."),
        ),
        limitations=(
            (
                "The bores of the housing add a loss of their own: for a finished valve take its curve with "
                "mechanical/F-4002."
            ),
            ("Close to the cracking pressure real valves can chatter."),
            ("A check valve in a suction line must open far below atmospheric pressure: see mechanical/F-2007."),
        ),
        sources=(
            CHECK_VALVE,
            UFL_ORIFICE,
        ),
        related=(
            "mechanical/F-4008",
            "mechanical/F-4101",
            "mechanical/F-4109",
            "mechanical/F-4002",
        ),
        formula=_formula,
    )
)
