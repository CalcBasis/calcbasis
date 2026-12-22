"""mechanical/F-4405 — single-rod cylinder on a servo or proportional valve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import BORE, MECHANICS, ROD, ROD_FITS, areas, pressure
from ._oil import positive

CALC_ID = "mechanical/F-4405"

JUMP = Source(
    title="CalcBasis derivation: two throttling edges in series with a single-rod cylinder",
    license_status="own_derivation",
    note="Flow of each edge with the root of its pressure drop, flows in the ratio of the areas, and the balance of "
    "forces at the piston.",
)


def _formula(v, ctx):
    piston, ring, _ = areas(v["bore_diameter"], v["rod_diameter"])
    r = ring / piston
    ps, pt, load = v["supply_pressure"], v["tank_pressure"], 100.0 * v["load_force"] / piston
    if ps <= pt:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the supply pressure must be above the tank pressure. No result is returned.",
            hint="Check that the two pressures were not swapped.",
        )
    # flow of the edge at the rod side is r × flow of the edge at the piston side
    k = (r / v["rod_side_opening"]) ** 2
    head_out = (load + r * (pt + k * ps)) / (1.0 + r * k)
    rod_out = pt + k * (ps - head_out)
    head_in = (load + r * (ps + k * pt)) / (1.0 + r * k)
    rod_in = ps - k * (head_in - pt)
    if head_out >= ps or head_in <= pt:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the valve cannot move the load in both directions with this supply pressure. No result is "
            "returned.",
            hint="Raise the supply pressure or the bore. A pushing load is positive, a pulling load negative.",
        )
    if min(head_out, rod_in) < 0.0:
        ctx.warn(
            "chamber_empties",
            "The pressure in the chamber that is being filled would fall below the atmosphere: the load runs ahead and "
            "the oil column breaks. Use a valve with a smaller opening on the return side.",
        )
    out = {
        "piston_pressure_extending": head_out,
        "rod_pressure_extending": rod_out,
        "piston_pressure_retracting": head_in,
        "rod_pressure_retracting": rod_in,
        "piston_pressure_jump": head_in - head_out,
        "rod_pressure_jump": rod_in - rod_out,
        "speed_ratio": math.sqrt((head_in - pt) / (ps - head_out)),
        "area_ratio": r,
    }
    if v["rated_flow"] is not None:
        gain = v["rated_flow"] / math.sqrt(v["rated_edge_drop"])
        out["extending_speed"] = gain * math.sqrt(ps - head_out) / (6.0 * piston)
        out["retracting_speed"] = gain * math.sqrt(head_in - pt) / (6.0 * piston)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Single-rod cylinder on a servo or proportional valve: pressures, jump and speeds",
        version="1.0.0",
        summary=(
            "Chamber pressures and speeds of a single-rod cylinder in both directions on a valve that throttles "
            "inlet and outlet, and the pressure jump when the direction changes, for a symmetric spool or one "
            "that is matched to the cylinder."
        ),
        keywords=(
            "asymmetric cylinder",
            "single rod cylinder servo valve",
            "pressure jump",
            "symmetric spool",
            "asymmetric spool",
            "meter in meter out both edges",
            "非对称缸",
            "对称阀控非对称缸",
            "压力跃变",
            "换向压力突变",
            "非对称阀芯",
            "阀控缸",
        ),
        inputs=(
            BORE,
            ROD,
            pressure("supply_pressure", "Pressure in front of the valve.", "p_S"),
            Param(
                "load_force",
                "Load on the rod: positive when it pushes the rod in, negative when it pulls it out.",
                unit="kN",
                symbol="F_L",
            ),
            pressure(
                "tank_pressure",
                "Pressure behind the valve.",
                "p_T",
                required=False,
                default=0.0,
                default_reason="return line without loss",
            ),
            Param(
                "rod_side_opening",
                "Opening of the edge at the rod side over that at the piston side. 1 for a symmetric "
                "spool; a matched spool has the area ratio of the cylinder.",
                symbol="r_v",
                required=False,
                default=1.0,
                default_reason="symmetric spool",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            positive(
                "rated_flow",
                "Flow of the piston-side edge at the rated drop and at the opening you look at.",
                "L/min",
                "Q_N",
                required=False,
            ),
            positive(
                "rated_edge_drop",
                "Pressure drop per edge that belongs to the rated flow.",
                "bar",
                "Δp_N",
                required=False,
                default=35.0,
                default_reason="servo valves are rated at 70 bar over both edges",
            ),
        ),
        checks=(ROD_FITS,),
        outputs=(
            Output("piston_pressure_extending", "Piston-side pressure while extending.", "bar", "p_1a"),
            Output("rod_pressure_extending", "Rod-side pressure while extending.", "bar", "p_2a"),
            Output("piston_pressure_retracting", "Piston-side pressure while retracting.", "bar", "p_1e"),
            Output("rod_pressure_retracting", "Rod-side pressure while retracting.", "bar", "p_2e"),
            Output("piston_pressure_jump", "Jump of the piston-side pressure at the reversal.", "bar", "Δp_1"),
            Output("rod_pressure_jump", "Jump of the rod-side pressure at the reversal.", "bar", "Δp_2"),
            Output("speed_ratio", "Retracting over extending speed at the same opening.", "1", "r_s"),
            Output("extending_speed", "Extending speed.", "m/s", "v_a"),
            Output("retracting_speed", "Retracting speed.", "m/s", "v_e"),
            Output("area_ratio", "Ring area over piston area.", "1", "r_A", intermediate=True),
        ),
        formulas=(
            "r_A = 1 − d²/D², k = (r_A/r_v)², A_1 = π·D²/4",
            "extending: p_1a = [F_L/A_1 + r_A·(p_T + k·p_S)]/(1 + r_A·k), p_2a = p_T + k·(p_S − p_1a)",
            "retracting: p_1e = [F_L/A_1 + r_A·(p_S + k·p_T)]/(1 + r_A·k), p_2e = p_S − k·(p_1e − p_T)",
            "Δp_1 = p_1e − p_1a, Δp_2 = p_2e − p_2a",
            "v_a = Q_N·√[(p_S − p_1a)/Δp_N]/A_1, v_e = Q_N·√[(p_1e − p_T)/Δp_N]/A_1",
            "r_s = v_e/v_a",
        ),
        assumptions=(
            ("Zero-lapped valve; both edges open together and follow the orifice law."),
            ("Steady motion without friction and without leakage."),
        ),
        limitations=(
            (
                "At the reversal the real pressures need a moment to jump; oil volume and stiffness set how long, "
                "see mechanical/F-8102."
            ),
            ("Valves with overlap show a dead band in addition."),
        ),
        sources=(
            JUMP,
            MECHANICS,
        ),
        related=(
            "mechanical/F-4402",
            "mechanical/F-4403",
            "mechanical/F-4203",
            "mechanical/F-8306",
        ),
        formula=_formula,
    )
)
