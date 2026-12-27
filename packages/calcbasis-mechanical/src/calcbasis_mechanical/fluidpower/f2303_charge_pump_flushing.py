"""mechanical/F-2303 — charge pump and flushing of a closed circuit."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import efficiency, pressure
from ._heat import HEAT_CAPACITY
from ._oil import positive

CALC_ID = "mechanical/F-2303"

DANFOSS_LPV = Source(
    title="LPV closed circuit axial piston pumps, technical information",
    publisher="Danfoss Power Solutions",
    license_status="method_cited",
    section="Charge pump (page 10)",
    url="https://www.manualslib.com/manual/2772620/Danfoss-Lpv.html?page=10",
    note="Read for the rule of thumb: the charge pump displacement is at least 10 % of the total displacement of all "
    "axial piston units of the circuit.",
)
FLUSHING = Source(
    title="CalcBasis derivation: flow and heat balance of a closed circuit",
    license_status="own_derivation",
    note="The charge pump replaces what leaks out of pump and motor and what the flushing valve lets out; the oil that "
    "leaves takes its heat with it.",
)


def _formula(v, ctx):
    speed = v["pump_speed"]
    ideal = v["pump_displacement"] * speed / 1000.0  # L/min
    lost_pump = ideal * (1.0 - v["pump_volumetric_efficiency"])
    lost_motor = (ideal - lost_pump) * (1.0 - v["motor_volumetric_efficiency"])
    leak = lost_pump + lost_motor
    heat_per_flow = v["density"] * v["specific_heat"] * v["temperature_difference"] / 6e7  # kW per L/min
    cooling = v["loop_heat"] / heat_per_flow
    flushing = max(0.0, cooling - leak)
    needed = leak + flushing + v["control_flow"]
    ratio = v["charge_volumetric_efficiency"] * v["charge_pump_speed_ratio"]
    by_flow = 1000.0 * needed / (speed * ratio)
    by_rule = v["rule_share"] * (v["pump_displacement"] + v["motor_displacement"])
    size = max(by_flow, by_rule)
    chosen = v["charge_displacement"]
    used = size if chosen is None else chosen
    flow = used * speed * ratio / 1000.0
    out = {
        "leakage_flow": leak,
        "flushing_flow": flushing,
        "needed_charge_flow": needed,
        "displacement_by_flow": by_flow,
        "displacement_by_rule": by_rule,
        "charge_flow": flow,
        "charge_power": v["charge_pressure"] * used * speed * v["charge_pump_speed_ratio"] / 6e5,
        "heat_with_leakage": leak * heat_per_flow,
    }
    if chosen is not None:
        out["spare_flow"] = flow - needed
        if flow < needed * (1.0 - 1e-9):
            ctx.warn("charge_pump_too_small", "The low pressure side is not kept full: pump and motor would cavitate.")
        elif chosen < by_rule * (1.0 - 1e-9):
            ctx.warn(
                "below_rule_of_thumb", "The flow is enough, but the pump is smaller than the rule of thumb asks for."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Charge pump size and loop flushing of a closed hydrostatic circuit",
        version="1.0.1",
        summary=(
            "Displacement of the charge pump of a hydrostatic transmission from the leakage of pump and motor, "
            "the control oil and the flushing flow that carries the heat out of the loop, compared with the rule "
            "of thumb of ten percent."
        ),
        keywords=(
            "charge pump size",
            "charge pump displacement",
            "loop flushing flow",
            "closed circuit hydrostatic charge",
            "flushing valve flow",
            "补油泵排量",
            "补油泵选型",
            "回路冲洗 换油",
            "冲洗阀流量",
            "液压传动补油",
        ),
        inputs=(
            positive("pump_displacement", "Largest displacement of the main pump.", "cm**3/rev", "V_P"),
            positive("motor_displacement", "Displacement of all motors of the circuit together.", "cm**3/rev", "V_M"),
            positive("pump_speed", "Speed of the main pump; take the lowest working speed for the size.", "rpm", "n"),
            efficiency(
                "pump_volumetric_efficiency",
                "Volumetric efficiency of the main pump at this speed and pressure.",
                "η_vP",
            ),
            efficiency("motor_volumetric_efficiency", "Volumetric efficiency of the motor.", "η_vM"),
            Param(
                "loop_heat",
                "Losses of pump and motor that heat the oil in the loop.",
                unit="kW",
                symbol="P_V",
                hard_min=0.0,
            ),
            positive(
                "temperature_difference",
                "Temperature of the oil leaving the loop above that of the oil from the charge pump.",
                "delta_degC",
                "ΔT",
            ),
            Param(
                "control_flow",
                "Flow for the pump control and other small consumers.",
                unit="L/min",
                symbol="Q_x",
                required=False,
                default=0.0,
                default_reason="no other consumers",
                hard_min=0.0,
            ),
            pressure(
                "charge_pressure",
                "Charge pressure.",
                "p_c",
                required=False,
                default=20.0,
                default_reason="value to be replaced by that of the data sheet",
            ),
            efficiency(
                "charge_volumetric_efficiency",
                "Volumetric efficiency of the charge pump.",
                "η_vC",
                required=False,
                default=0.9,
                default_reason="gear pump at low pressure, assumed",
            ),
            positive(
                "charge_pump_speed_ratio",
                "Speed of the charge pump over that of the main pump.",
                "1",
                "i",
                required=False,
                default=1.0,
                default_reason="on the same shaft",
            ),
            positive(
                "charge_displacement",
                "Displacement of a chosen charge pump, to check it.",
                "cm**3/rev",
                "V_C",
                required=False,
            ),
            Param(
                "rule_share",
                "Share of the total displacement asked for by the rule of thumb.",
                symbol="x_C",
                required=False,
                default=0.1,
                default_reason="Danfoss, axial piston units",
                hard_min=0.0,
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
            HEAT_CAPACITY,
        ),
        outputs=(
            Output("leakage_flow", "Leakage of pump and motor out of the loop.", "L/min", "Q_L"),
            Output("flushing_flow", "Flow the flushing valve must let out.", "L/min", "Q_S"),
            Output("needed_charge_flow", "Flow the charge pump must deliver.", "L/min", "Q_C"),
            Output("displacement_by_flow", "Charge pump displacement for that flow.", "cm**3/rev", "V_1"),
            Output("displacement_by_rule", "Charge pump displacement by the rule of thumb.", "cm**3/rev", "V_2"),
            Output("charge_flow", "Flow of the chosen pump, or of the larger of the two sizes.", "L/min", "Q_n"),
            Output(
                "charge_power",
                "Hydraulic power of that pump at the charge pressure, from its displacement and without losses.",
                "kW",
                "P_C",
            ),
            Output("heat_with_leakage", "Heat that the leakage alone carries out of the loop.", "kW", "P_L"),
            Output("spare_flow", "Flow of the chosen pump above the need.", "L/min", "Q_R"),
        ),
        formulas=(
            "Q_0 = V_P·n, Q_L = Q_0·(1 − η_vP) + Q_0·η_vP·(1 − η_vM)",
            "Q_S = max(0, P_V/(ρ·c·ΔT) − Q_L)",
            "Q_C = Q_L + Q_S + Q_x",
            "V_1 = Q_C/(n·i·η_vC), V_2 = x_C·(V_P + V_M)",
            "V = V_C or max(V_1, V_2), Q_n = V·n·i·η_vC, P_C = p_c·V·n·i",
            "P_L = Q_L·ρ·c·ΔT, Q_R = Q_n − Q_C",
        ),
        assumptions=(
            ("All losses of pump and motor stay in the loop oil; the leakage leaves with the temperature of the loop."),
            ("The whole charge flow above the leakage leaves through the flushing valve or the control."),
        ),
        limitations=(
            (
                "Fast load changes, long hoses and bulk compression of the oil can need more charge flow for a "
                "short time: follow the data sheet of the pump."
            ),
            ("The charge pressure must also be high enough for the pump control and the brakes."),
        ),
        sources=(
            DANFOSS_LPV,
            FLUSHING,
        ),
        related=(
            "mechanical/F-2301",
            "mechanical/F-2305",
            "mechanical/F-7101",
            "mechanical/F-2005",
        ),
        formula=_formula,
    )
)
