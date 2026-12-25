"""mechanical/Q-8404 — air ejector that draws air with a jet."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import JET_MIXING, bisect, circle, scope_error

CALC_ID = "mechanical/Q-8404"


def _formula(v, ctx):
    nozzle, tube = circle(v["nozzle_diameter"]), circle(v["tube_diameter"])
    if nozzle >= 0.9 * tube:
        raise scope_error(CALC_ID, "the nozzle fills the mixing tube.", "Use a smaller nozzle_diameter.")
    beside, first = tube - nozzle, v["primary_flow"] / 3600.0
    jet = first / nozzle
    if jet > 170.0:
        raise scope_error(
            CALC_ID, "the jet is faster than half the speed of sound.", "Use a larger nozzle or a gas ejector method."
        )
    rho1, rho2 = v["primary_density"], v["secondary_density"]

    def state(second):
        side, mixed = second / beside, (first + second) / tube
        density = (rho1 * first + rho2 * second) / (first + second)
        suction = -(1.0 + v["inlet_loss"]) * 0.5 * rho2 * side**2
        push = (rho1 * first * jet + rho2 * second * side) / tube - density * mixed**2
        behind = suction + push - (v["tube_loss"] - v["recovery"]) * 0.5 * density * mixed**2
        return side, mixed, density, suction, behind

    back = v["back_pressure"]
    if state(0.0)[4] <= back:
        raise scope_error(
            CALC_ID, "the jet cannot overcome the back pressure, so air flows backward.", "Lower back_pressure."
        )
    high = first
    while state(high)[4] > back:
        high *= 2.0
        if high > 1e6 * first:
            raise scope_error(CALC_ID, "no balance is found.", "Check the losses and the recovery.")
    second = bisect(lambda q: back - state(q)[4], 0.0, high)
    side, mixed, density, suction, _ = state(second)
    supply = suction + 0.5 * rho1 * jet**2
    if jet > 100.0:
        ctx.warn("fast_jet", "Above 100 m/s the air in the jet is compressed by more than 4 %.")
    return {
        "entrained_flow": 3600.0 * second,
        "flow_ratio": second / first,
        "jet_velocity": jet,
        "secondary_velocity": side,
        "mixed_velocity": mixed,
        "mixed_density": density,
        "suction_pressure": suction,
        "nozzle_pressure": supply,
        "efficiency": second * back / (first * (supply - back)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Air ejector that draws air with a jet",
        version="1.0.0",
        summary="Air or gas that a jet of blower air draws through a mixing tube at a given back pressure, with the velocities, the suction at the inlet, the pressure that the nozzle needs and the efficiency.",
        keywords=(
            "air ejector",
            "venturi exhaust",
            "induced draft",
            "jet pump for air",
            "entrainment",
            "eductor",
            "引射器",
            "文丘里抽风",
            "引射量",
            "喷射通风",
            "诱导风",
        ),
        inputs=(
            Param(
                "primary_flow",
                "Flow of the driving air at the nozzle.",
                unit="m**3/h",
                symbol="Q_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nozzle_diameter",
                "Diameter of the nozzle.",
                unit="mm",
                symbol="d_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tube_diameter",
                "Diameter of the mixing tube.",
                unit="mm",
                symbol="d_3",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "back_pressure",
                "Static pressure behind the diffuser above that of the space the gas is drawn from.",
                unit="Pa",
                symbol="p_b",
                required=False,
                default=0.0,
                default_reason="free outlet",
                hard_min=0.0,
            ),
            Param(
                "primary_density",
                "Density of the driving air.",
                unit="kg/m**3",
                symbol="ρ_1",
                required=False,
                default=1.2,
                default_reason="air at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "secondary_density",
                "Density of the gas that is drawn in.",
                unit="kg/m**3",
                symbol="ρ_2",
                required=False,
                default=1.2,
                default_reason="air at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_loss",
                "Loss coefficient of the suction side on its velocity in the tube.",
                symbol="ζ_2",
                required=False,
                default=0.0,
                default_reason="neglected",
                hard_min=0.0,
            ),
            Param(
                "tube_loss",
                "Friction loss of the mixing tube on the velocity of the mixture, λ·L/D.",
                symbol="ζ_3",
                required=False,
                default=0.0,
                default_reason="neglected",
                hard_min=0.0,
            ),
            Param(
                "recovery",
                "Pressure recovery of the diffuser over the dynamic pressure at its inlet.",
                symbol="C_p",
                required=False,
                default=0.0,
                default_reason="no diffuser",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("entrained_flow", "Gas that is drawn in.", "m**3/h", "Q_2"),
            Output("flow_ratio", "Drawn flow over driving flow.", "1", "q"),
            Output("jet_velocity", "Velocity of the jet.", "m/s", "c_1"),
            Output("secondary_velocity", "Velocity of the gas beside the jet.", "m/s", "c_2"),
            Output("mixed_velocity", "Velocity after mixing.", "m/s", "c_3"),
            Output("mixed_density", "Density of the mixture.", "kg/m**3", "ρ_3"),
            Output("suction_pressure", "Static pressure at the start of the tube, relative to the space.", "Pa", "p_1"),
            Output(
                "nozzle_pressure",
                "Total pressure that the driving air needs before a nozzle without loss, relative to the space.",
                "Pa",
                "p_o",
            ),
            Output(
                "efficiency",
                "Power given to the drawn gas against the back pressure over the power of the jet.",
                "1",
                "η",
            ),
        ),
        formulas=(
            "p_1 = −(1 + ζ_2)·ρ_2·c_2²/2",
            "(p_3 − p_1)·A_3 = ρ_1·Q_1·c_1 + ρ_2·Q_2·c_2 − ρ_3·Q_3·c_3 − ζ_3·ρ_3·c_3²/2·A_3",
            "p_b = p_3 + C_p·ρ_3·c_3²/2",
            "p_o = p_1 + ρ_1·c_1²/2, η = Q_2·p_b/[Q_1·(p_o − p_b)]",
        ),
        assumptions=(
            "The gases do not change their density by the small pressure differences, and their volumes add up.",
            "The mixing is complete at the end of the tube.",
            "The walls of the tube are parallel.",
        ),
        limitations=(
            "A tube that is too short leaves the jet unmixed and draws less gas.",
            "Jets of steam or compressed air near or above the speed of sound need a gas dynamic method.",
            "Dust and swirl are not covered.",
        ),
        sources=(JET_MIXING,),
        related=(
            "mechanical/Q-4201",
            "mechanical/F-9505",
            "mechanical/Q-6206",
        ),
        formula=_formula,
    )
)
