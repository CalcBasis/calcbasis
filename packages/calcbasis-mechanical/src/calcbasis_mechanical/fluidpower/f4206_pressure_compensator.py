"""mechanical/F-4206 — flow control valve with pressure compensator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, Source, register

from ._oil import SHARP_EDGE_CD, UFL_ORIFICE, positive

CALC_ID = "mechanical/F-4206"

COMPENSATOR = Source(
    title="CalcBasis derivation: compensator spool in front of a metering orifice",
    license_status="own_derivation",
    note="Spring against the pressure drop of the orifice and the flow force at the opening of the spool; both openings carry "
    "the same flow. The flow force follows from the momentum of the jet, without losses.",
)


_FALLS = Check(
    "inlet_above_outlet",
    "hard",
    "The pressure in front of the valve must be higher than behind it.",
    lambda v: v["inlet_pressure"] > v["outlet_pressure"],
    hint="Check that the two pressures were not swapped.",
)


def _formula(v, ctx):
    area, spool = v["metering_area"], math.pi / 4.0 * v["spool_diameter"] ** 2  # mm²
    difference = v["inlet_pressure"] - v["outlet_pressure"]
    jet = 2.0 * v["discharge_coefficient"] * math.cos(math.radians(v["jet_angle"]))
    travel, width = v["spool_travel"], v["slot_width"]

    def drops(lift: float) -> tuple[float, float]:
        """Pressure drops of the orifice and of the compensator, bar."""
        gap = width * lift
        first = difference * gap**2 / (area**2 + gap**2)
        return first, difference - first

    def balance(lift: float) -> float:
        first, second = drops(lift)
        return (
            0.1 * (first * spool + jet * width * lift * second) - v["spring_force"] - v["spring_rate"] * (travel - lift)
        )

    gap = width * travel
    least = 10.0 * v["spring_force"] * (area**2 + gap**2) / (gap**2 * spool + jet * gap * area**2)
    lift = travel
    if difference > least:
        low, high = 0.0, travel
        for _ in range(200):
            middle = (low + high) / 2.0
            if balance(middle) > 0.0:
                high = middle
            else:
                low = middle
        lift = (low + high) / 2.0
    elif difference < least * (1.0 - 1e-9):
        ctx.warn(
            "compensator_is_open",
            "The pressure difference is too small for the compensator to work: the flow follows the load.",
        )
    first, second = drops(lift)

    def flow(drop: float) -> float:
        return 6e4 * v["discharge_coefficient"] * area * 1e-6 * math.sqrt(2e5 * drop / v["density"])

    nominal = 10.0 * v["spring_force"] / spool
    amount = flow(first)
    return {
        "flow": amount,
        "orifice_drop": first,
        "compensator_drop": second,
        "compensator_opening": lift,
        "nominal_drop": nominal,
        "nominal_flow": flow(nominal),
        "flow_change": amount / flow(nominal) - 1.0,
        "least_pressure_difference": least,
        "power_loss": difference * amount / 600.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure-compensated flow control valve: flow, regulated drop and least pressure difference",
        version="1.0.0",
        summary=(
            "Flow through a flow control valve with a pressure compensator, solved from the balance of its spool: "
            "the drop held at the orifice, how much the flow still changes with the load, and the pressure "
            "difference below which it no longer regulates."
        ),
        keywords=(
            "pressure compensated flow control valve",
            "pressure compensator spring",
            "flow regulator valve accuracy",
            "minimum pressure difference flow control",
            "load independent flow",
            "调速阀",
            "压力补偿器",
            "定差减压阀",
            "调速阀最小压差",
            "流量不随负载变化",
        ),
        inputs=(
            positive("metering_area", "Area of the metering orifice.", "mm**2", "A_m"),
            positive("spool_diameter", "Diameter of the compensator spool.", "mm", "d_K"),
            positive("spring_force", "Force of the spring with the compensator fully open.", "N", "F_0"),
            Param("spring_rate", "Rate of the spring.", unit="N/mm", symbol="c", hard_min=0.0),
            positive("slot_width", "Width of the compensator opening around the spool, all slots together.", "mm", "w"),
            positive("spool_travel", "Opening of the compensator when it is fully open.", "mm", "x_0"),
            positive("inlet_pressure", "Pressure in front of the valve.", "bar", "p_1"),
            Param(
                "outlet_pressure", "Pressure behind the valve, from the load.", unit="bar", symbol="p_2", hard_min=0.0
            ),
            Param(
                "jet_angle",
                "Angle of the jet to the axis of the spool.",
                unit="deg",
                symbol="θ",
                required=False,
                default=69.0,
                default_reason="sharp-edged spool valve",
                hard_min=0.0,
                hard_max=90.0,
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
        checks=(_FALLS,),
        outputs=(
            Output("flow", "Flow through the valve.", "L/min", "Q"),
            Output("orifice_drop", "Pressure drop of the metering orifice.", "bar", "Δp_m"),
            Output("compensator_drop", "Pressure drop of the compensator.", "bar", "Δp_K"),
            Output("compensator_opening", "Opening of the compensator.", "mm", "x"),
            Output("nominal_drop", "Drop the spring alone would hold.", "bar", "Δp_0"),
            Output("nominal_flow", "Flow at that drop.", "L/min", "Q_0"),
            Output("flow_change", "Change of the flow against it.", "1", "ΔQ_r"),
            Output(
                "least_pressure_difference", "Lowest pressure difference at which the valve regulates.", "bar", "Δp_min"
            ),
            Output("power_loss", "Power turned into heat.", "kW", "P_V"),
        ),
        formulas=(
            "A_K = π·d_K²/4, Δp = p_1 − p_2",
            "Δp_m = Δp·(w·x)²/[A_m² + (w·x)²], Δp_K = Δp − Δp_m",
            "Δp_m·A_K + 2·C_d·cos θ·w·x·Δp_K = F_0 + c·(x_0 − x)",
            "Q = C_d·A_m·√(2·Δp_m/ρ)",
            "Δp_0 = F_0/A_K, Q_0 = C_d·A_m·√(2·Δp_0/ρ), ΔQ_r = Q/Q_0 − 1",
            "Δp_min = F_0·[A_m² + (w·x_0)²]/[(w·x_0)²·A_K + 2·C_d·cos θ·w·x_0·A_m²]",
            "P_V = Δp·Q",
        ),
        assumptions=(
            ("Turbulent flow with the same coefficient at the orifice and at the compensator."),
            (
                "The compensator lies in front of the orifice, in line with it; steady flow without friction at "
                "the spool."
            ),
        ),
        limitations=(
            ("Leakage past the spool decides at very small flows and is not included."),
            ("When the flow starts the compensator is wide open: the cylinder can jump until it closes."),
            ("Warm and cold oil change the flow of long orifices; a sharp edge keeps it nearly the same."),
        ),
        sources=(
            COMPENSATOR,
            UFL_ORIFICE,
        ),
        related=(
            "mechanical/F-4203",
            "mechanical/F-4303",
            "mechanical/F-1401",
            "mechanical/F-4002",
        ),
        formula=_formula,
    )
)
