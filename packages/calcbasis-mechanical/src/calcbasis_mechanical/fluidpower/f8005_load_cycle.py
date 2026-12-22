"""mechanical/F-8005 — pressure and flow of a cylinder over its load cycle."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BORE, MECHANICS, ROD, ROD_FITS, areas, efficiency
from ._oil import positive

CALC_ID = "mechanical/F-8005"


def _formula(v, ctx):
    piston, ring, _ = areas(v["bore_diameter"], v["rod_diameter"])
    back, eta = v["back_pressure"], v["cylinder_efficiency"]
    flows, pressures, powers, travel, oil, work, time = [], [], [], 0.0, 0.0, 0.0, 0.0
    helped = False
    for row in v["phases"]:
        push, path = row["stroke"] >= 0.0, abs(row["stroke"])
        drive, other = (piston, ring) if push else (ring, piston)
        need = (100.0 * row["force"] / eta + back * other) / drive
        if need < 0.0:
            need, helped = 0.0, True
        flow = 0.006 * drive * path / row["duration"]
        volume = drive * path / 1.0e4
        pressures.append(need)
        flows.append(flow)
        powers.append(need * flow / 600.0)
        travel += row["stroke"]
        oil += volume
        work += need * volume / 10.0
        time += row["duration"]
    if oil <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cylinder never moves. No result is returned.",
            hint="Give the stroke of at least one phase.",
        )
    if helped:
        ctx.warn("load_drives", "In one phase the load pulls the cylinder along: it needs a counterbalance valve.")
    if abs(travel) > 1e-6 * sum(abs(row["stroke"]) for row in v["phases"]):
        ctx.warn("cycle_not_closed", "The strokes out and back are not equal: the cycle does not end where it began.")
    top_p, top_q = max(pressures), max(flows)
    corner = top_p * top_q / 600.0
    mean = work / time
    return {
        "highest_pressure": top_p,
        "highest_pressure_phase": pressures.index(top_p) + 1,
        "largest_flow": top_q,
        "largest_flow_phase": flows.index(top_q) + 1,
        "largest_power": max(powers),
        "corner_power": corner,
        "mean_power": mean,
        "mean_flow": 60.0 * oil / time,
        "oil_per_cycle": oil,
        "cycle_time": time,
        "work_per_cycle": work,
        "use_of_corner_power": mean / corner if corner > 0.0 else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Load cycle of a cylinder turned into pressure and flow",
        version="1.0.0",
        summary=(
            "Turns the load cycle of a cylinder, a table of force, stroke and time for each phase, into the "
            "pressure and the flow the supply must give, with the highest values, the phases they come from, the "
            "mean power and the corner power."
        ),
        keywords=(
            "load cycle cylinder pressure flow",
            "load diagram hydraulic cylinder",
            "pressure flow diagram of a cycle",
            "corner power hydraulic",
            "force stroke time table cylinder",
            "负载循环图",
            "工况图 液压缸",
            "压力流量循环图",
            "工况分析",
            "负载图 速度图",
        ),
        inputs=(
            BORE,
            ROD,
            Param(
                "phases",
                "Phases of the cycle in order. A hold counts for the piston side.",
                kind="table",
                fields=(
                    Param(
                        "stroke",
                        "Distance covered in the phase: positive out, negative back, 0 for a hold.",
                        unit="mm",
                        symbol="s_i",
                    ),
                    positive("duration", "Duration of the phase.", "s", "t_i"),
                    Param(
                        "force",
                        "Force against the motion with friction and acceleration, negative if the load drives.",
                        unit="kN",
                        symbol="F_i",
                    ),
                ),
                min_rows=1,
                max_rows=30,
            ),
            Param(
                "back_pressure",
                "Pressure in the chamber that empties.",
                unit="bar",
                symbol="p_b",
                required=False,
                default=0.0,
                default_reason="free return to the tank",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            efficiency(
                "cylinder_efficiency",
                "Mechanical efficiency of the cylinder (seal friction).",
                "η_c",
                required=False,
                default=1.0,
                default_reason="friction is part of the force",
            ),
        ),
        checks=(ROD_FITS,),
        outputs=(
            Output("highest_pressure", "Highest pressure at the cylinder.", "bar", "p_max"),
            Output("highest_pressure_phase", "Number of the phase with that pressure.", "1", "i_p"),
            Output("largest_flow", "Largest flow into the cylinder.", "L/min", "Q_max"),
            Output("largest_flow_phase", "Number of the phase with that flow.", "1", "i_Q"),
            Output("largest_power", "Largest hydraulic power of one phase.", "kW", "P_max"),
            Output("corner_power", "Highest pressure times largest flow.", "kW", "P_e"),
            Output("mean_power", "Mean hydraulic power over the cycle.", "kW", "P_m"),
            Output("mean_flow", "Mean flow over the cycle.", "L/min", "Q_m"),
            Output("oil_per_cycle", "Oil that flows into the cylinder in one cycle.", "L", "V_z"),
            Output("cycle_time", "Duration of the cycle.", "s", "t_z"),
            Output("work_per_cycle", "Hydraulic work of one cycle.", "kJ", "W"),
            Output("use_of_corner_power", "Mean power over corner power.", "1", "x_e"),
        ),
        formulas=(
            "A_1 = π·D²/4, A_2 = π·(D² − d²)/4",
            "s_i ≥ 0: A = A_1, A_b = A_2; s_i < 0: A = A_2, A_b = A_1",
            "p_i = max[0, (F_i/η_c + p_b·A_b)/A]",
            "Q_i = A·|s_i|/t_i, V_i = A·|s_i|",
            "p_max = max(p_i), Q_max = max(Q_i), P_max = max(p_i·Q_i), P_e = p_max·Q_max",
            "t_z = Σt_i, V_z = ΣV_i, W = Σp_i·V_i",
            "P_m = W/t_z, Q_m = V_z/t_z, x_e = P_m/P_e",
        ),
        assumptions=(
            ("Each phase runs at an even speed with one force."),
            ("The oil is taken as stiff."),
        ),
        limitations=(
            ("Losses in valves and lines come on top; add them before the pump is chosen (mechanical/F-8004)."),
            (
                "For several cylinders work out each one and add the flows of phases that run together, then use "
                "mechanical/F-8003."
            ),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/F-8003",
            "mechanical/F-8001",
            "mechanical/F-3006",
            "mechanical/F-8004",
        ),
        formula=_formula,
    )
)
