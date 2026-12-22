"""mechanical/F-4102 — static curve of a pilot-operated relief valve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import SHARP_EDGE_CD, UFL_ORIFICE, positive

CALC_ID = "mechanical/F-4102"

PILOT_RELIEF = Source(
    title="CalcBasis derivation: main poppet with a pilot orifice and a pilot poppet",
    license_status="own_derivation",
    note="Balance of forces at the pilot poppet and at the main poppet; the oil that opens the pilot flows through the "
    "orifice and makes the pressure difference that lifts the main poppet. The jet at the main seat pulls it shut.",
)


def _formula(v, ctx):
    k = 6e4 * v["discharge_coefficient"] * 1e-6 * math.sqrt(2e5 / v["density"])  # L/min per mm²·√bar
    pilot_seat = math.pi / 4.0 * v["pilot_seat_diameter"] ** 2  # mm²
    main_seat = math.pi / 4.0 * v["main_seat_diameter"] ** 2
    orifice = k * math.pi / 4.0 * v["orifice_diameter"] ** 2  # L/min per √bar
    pilot_edge = math.pi * v["pilot_seat_diameter"] * math.sin(math.radians(v["pilot_cone_half_angle"]))  # mm² per mm
    half = math.radians(v["main_cone_half_angle"])
    main_edge = math.pi * v["main_seat_diameter"] * math.sin(half)
    crack = 10.0 * v["pilot_spring_preload"] / pilot_seat  # bar
    lift_drop = 10.0 * v["main_spring_preload"] / main_seat  # bar across the main poppet

    def state(control: float) -> tuple[float, float, float, float, float]:
        """Inlet pressure, pilot flow, main flow and the two lifts for a pressure behind the main poppet."""
        pilot_lift = (control - crack) / 10.0 * pilot_seat / v["pilot_spring_rate"]
        pilot = k * pilot_edge * pilot_lift * math.sqrt(control)
        drop = (pilot / orifice) ** 2
        inlet = control + drop
        force = (drop - lift_drop) / 10.0 * main_seat  # N
        rate = v["main_spring_rate"] + 0.2 * v["discharge_coefficient"] * main_edge * inlet * math.cos(half)  # N/mm
        main_lift = max(0.0, force / rate)
        return inlet, pilot, k * main_edge * main_lift * math.sqrt(inlet), pilot_lift, main_lift

    def solve(reached) -> tuple[float, float, float, float, float]:
        low, step = crack, max(crack, 1.0) * 1e-3
        high = crack + step
        while not reached(state(high)):
            low, step = high, 2.0 * step
            high = crack + step
            if high > 5000.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the valve does not pass this flow at any usual pressure. No result is returned.",
                    hint="Enter a larger main seat, or check the springs and the orifice.",
                )
        for _ in range(200):
            middle = (low + high) / 2.0
            if reached(state(middle)):
                high = middle
            else:
                low = middle
        return state(high)

    opens = solve(lambda s: (s[1] / orifice) ** 2 >= lift_drop)
    inlet, pilot, main, pilot_lift, main_lift = solve(lambda s: s[1] + s[2] >= v["flow"])
    if main_lift > v["main_seat_diameter"] / 4.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the main poppet would lift by more than a quarter of its seat. No result is returned.",
            hint="The model holds for small openings: enter a larger main seat or a smaller flow.",
        )
    if main_lift == 0.0:
        ctx.warn("main_stage_closed", "The flow still goes through the pilot stage alone; the main poppet stays shut.")
    return {
        "pilot_opening_pressure": crack,
        "main_opening_pressure": opens[0],
        "pilot_flow_at_opening": opens[1],
        "inlet_pressure": inlet,
        "pressure_rise": inlet - crack,
        "rise_share": inlet / crack - 1.0,
        "pilot_flow": pilot,
        "main_lift": main_lift,
        "pilot_lift": pilot_lift,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pilot-operated relief valve: pressure over the flow",
        version="1.0.0",
        summary=(
            "Static curve of a pilot-operated pressure relief valve: the pressure at which the pilot stage opens, "
            "the pressure at which the main poppet lifts, and the pressure, the pilot flow and the lifts at a "
            "given flow."
        ),
        keywords=(
            "pilot-operated relief valve",
            "relief valve pressure override pilot",
            "two-stage relief valve",
            "relief valve characteristic curve",
            "pilot stage orifice relief valve",
            "先导式溢流阀",
            "先导溢流阀静态特性",
            "溢流阀启闭特性",
            "主阀芯阻尼孔",
            "先导阀调压偏差",
        ),
        inputs=(
            positive("flow", "Whole flow through the valve.", "L/min", "Q"),
            positive("pilot_seat_diameter", "Seat diameter of the pilot poppet.", "mm", "d_x"),
            positive("pilot_spring_preload", "Force of the pilot spring with the pilot shut.", "N", "F_x"),
            positive("pilot_spring_rate", "Rate of the pilot spring.", "N/mm", "c_x"),
            positive("orifice_diameter", "Diameter of the orifice in the main poppet.", "mm", "d_D"),
            positive(
                "main_seat_diameter",
                "Seat diameter of the main poppet; the pressure acts on it from both sides.",
                "mm",
                "d_H",
            ),
            positive("main_spring_preload", "Force of the main spring with the valve shut.", "N", "F_H"),
            positive("main_spring_rate", "Rate of the main spring.", "N/mm", "c_H"),
            Param(
                "pilot_cone_half_angle",
                "Angle between the pilot cone and its axis.",
                unit="deg",
                symbol="α_x",
                required=False,
                default=20.0,
                default_reason="slender pilot cone, assumed",
                hard_min=5.0,
                hard_max=80.0,
            ),
            Param(
                "main_cone_half_angle",
                "Angle between the main cone and its axis.",
                unit="deg",
                symbol="α_H",
                required=False,
                default=45.0,
                default_reason="cone of 90 degrees",
                hard_min=5.0,
                hard_max=80.0,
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
            Output("pilot_opening_pressure", "Pressure at which the pilot stage opens.", "bar", "p_x0"),
            Output("main_opening_pressure", "Pressure at which the main poppet lifts.", "bar", "p_H0"),
            Output("pilot_flow_at_opening", "Pilot flow at which the main poppet lifts.", "L/min", "Q_x0"),
            Output("inlet_pressure", "Pressure at the given flow.", "bar", "p"),
            Output("pressure_rise", "Pressure above that at which the pilot opens.", "bar", "Δp_S"),
            Output("rise_share", "The same rise as a share.", "1", "x_S"),
            Output("pilot_flow", "Flow through the pilot stage.", "L/min", "Q_x"),
            Output("main_lift", "Lift of the main poppet.", "mm", "y"),
            Output("pilot_lift", "Lift of the pilot poppet.", "mm", "x"),
        ),
        formulas=(
            "A_x = π·d_x²/4, A_H = π·d_H²/4, p_x0 = F_x/A_x",
            "p_x·A_x = F_x + c_x·x",
            "Q_x = C_d·π·d_x·x·sin α_x·√(2·p_x/ρ) = C_d·(π·d_D²/4)·√[2·(p − p_x)/ρ]",
            "(p − p_x)·A_H = F_H + c_H·y + 2·C_d·A_y·p·cos α_H",
            "A_y = π·d_H·y·sin α_H, Q = Q_x + C_d·A_y·√(2·p/ρ)",
            "y = 0: p_H0 = p_x + F_H/A_H",
            "Δp_S = p − p_x0, x_S = p/p_x0 − 1",
        ),
        assumptions=(
            ("No pressure behind the valve; the pilot oil flows to the tank without pressure."),
            ("Turbulent flow at the orifice and at both seats; both lifts are small against the seats."),
            ("Friction is left out."),
        ),
        limitations=(
            (
                "When the pressure falls again, friction keeps the valve open longer: the closing pressure lies "
                "below this curve."
            ),
            ("Stability and noise are not covered."),
        ),
        sources=(
            PILOT_RELIEF,
            UFL_ORIFICE,
        ),
        related=(
            "mechanical/F-4101",
            "mechanical/F-4302",
            "mechanical/F-4303",
            "mechanical/F-1401",
        ),
        formula=_formula,
    )
)
