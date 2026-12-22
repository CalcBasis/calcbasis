"""mechanical/F-4408 — single-rod cylinder on a three-way valve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import BORE, ROD, ROD_FITS, areas, pressure
from ._throttle import rated_drop, rated_flow

CALC_ID = "mechanical/F-4408"

THREE_WAY = Source(
    title="CalcBasis derivation: balance of a piston with constant pressure on the rod side",
    license_status="own_derivation",
    note="The rod side always has the supply pressure and pulls back; the valve only controls the piston side.",
)


def _formula(v, ctx):
    piston, ring, _ = areas(v["bore_diameter"], v["rod_diameter"])
    ps, pt = v["supply_pressure"], v["tank_pressure"]
    if pt >= ps:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the supply pressure must be above the return pressure. No result is returned.",
            hint="Check the two pressures.",
        )
    control = (ps * ring + 100.0 * v["load_force"]) / piston
    push = (ps * (piston - ring)) / 100.0
    pull = (ps * ring - pt * piston) / 100.0
    if not pt < control < ps:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: this cylinder can push with less than {push:.4g} kN and pull with less than {pull:.4g} kN. No "
            "result is returned.",
            hint="Take a larger bore, a higher pressure or another rod.",
        )
    # L/min per cm² = 1/6 m/s
    unit = v["rated_flow"] / (6.0 * piston)
    out_speed = unit * math.sqrt((ps - control) / v["rated_pressure_drop"])
    in_speed = unit * math.sqrt((control - pt) / v["rated_pressure_drop"])
    return {
        "control_pressure": control,
        "extending_speed": out_speed,
        "retracting_speed": in_speed,
        "speed_ratio": in_speed / out_speed,
        "largest_push": push,
        "largest_pull": pull,
        "equal_speed_load": ((ps + pt) / 2.0 * piston - ps * ring) / 100.0,
        "area_ratio": ring / piston,
        "supply_flow_extending": 6.0 * out_speed * (piston - ring),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Three-way valve with a single-rod cylinder: control pressure, speeds and forces",
        version="1.0.0",
        summary=(
            "Control pressure, speed in both directions and largest forces of a single-rod cylinder whose rod "
            "side stays connected to the supply while a three-way servo or proportional valve controls the piston "
            "side."
        ),
        keywords=(
            "three-way valve",
            "3-way servo valve cylinder",
            "differential cylinder servo",
            "constant pressure on rod side",
            "hydraulic copying valve",
            "三通阀",
            "三通阀控差动缸",
            "三通伺服阀",
            "差动缸控制腔压力",
            "液压仿形",
        ),
        inputs=(
            BORE,
            ROD,
            pressure("supply_pressure", "Supply pressure, always on the rod side.", "p_S"),
            pressure(
                "tank_pressure",
                "Pressure in the return line.",
                "p_T",
                required=False,
                default=0.0,
                default_reason="free return",
            ),
            Param(
                "load_force",
                "Load that the cylinder pushes away; negative when it pulls the rod out.",
                unit="kN",
                symbol="F",
                required=False,
                default=0.0,
                default_reason="no load",
            ),
            rated_flow("Rated flow of the valve at the pressure drop below, over one edge."),
            rated_drop(
                "Pressure drop over one edge at the rated flow, often 35 bar for servo and 5 bar for proportional "
                "valves."
            ),
        ),
        checks=(ROD_FITS,),
        outputs=(
            Output("control_pressure", "Pressure on the piston side.", "bar", "p_C"),
            Output("extending_speed", "Speed with the valve fully open, moving out.", "m/s", "v_a"),
            Output("retracting_speed", "Speed with the valve fully open, moving in.", "m/s", "v_e"),
            Output("speed_ratio", "Speed in over speed out.", "1", "r_s"),
            Output("largest_push", "Push at standstill.", "kN", "F_a"),
            Output("largest_pull", "Pull at standstill.", "kN", "F_e"),
            Output("equal_speed_load", "Load at which both speeds are the same.", "kN", "F_g"),
            Output("area_ratio", "Rod side area over piston area; one half is the usual choice.", "1", "r_A"),
            Output("supply_flow_extending", "Flow taken from the supply while moving out.", "L/min", "Q_S"),
        ),
        formulas=(
            "A_1 = π·D²/4, A_2 = π·(D² − d²)/4, r_A = A_2/A_1",
            "p_C = (p_S·A_2 + F)/A_1",
            "v_a = Q_N/A_1·√[(p_S − p_C)/Δp_N], v_e = Q_N/A_1·√[(p_C − p_T)/Δp_N], r_s = v_e/v_a",
            "F_a = p_S·(A_1 − A_2), F_e = p_S·A_2 − p_T·A_1",
            "F_g = (p_S + p_T)/2·A_1 − p_S·A_2",
            "Q_S = v_a·(A_1 − A_2)",
        ),
        assumptions=(
            ("The load is steady, and the lines and the rod side have no pressure drop."),
            ("Both edges of the valve are equal."),
        ),
        limitations=(
            ("The rod side pushes oil back into the supply while moving out: the pump must allow this."),
            (
                "A three-way valve gives half the pressure gain of a four-way valve, so friction moves the "
                "position twice as far."
            ),
        ),
        sources=(THREE_WAY,),
        related=(
            "mechanical/F-4405",
            "mechanical/F-4402",
            "mechanical/F-3005",
            "mechanical/F-8306",
        ),
        formula=_formula,
    )
)
