"""mechanical/Q-8006 — piston rod load of a double acting compressor cylinder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, KINEMATICS, circle, ordered, scope_error

CALC_ID = "mechanical/Q-8006"


def _formula(v, ctx):
    p1, p2, p0 = v["suction_pressure"], v["discharge_pressure"], v["ambient_pressure"]
    ordered(CALC_ID, p1, p2)
    if v["rod_diameter"] >= v["bore"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the rod must be thinner than the piston.", hint="Check the units."
        )
    radius = v["stroke"] / 2000.0
    slope = v["stroke"] / (2.0 * v["connecting_rod_length"])
    if slope >= 0.5:
        raise scope_error(CALC_ID, "the connecting rod is shorter than the stroke.", "Give the length between centres.")
    head, rod = circle(v["bore"]), circle(v["rod_diameter"])
    crank = head - rod
    push = p2 * head - p1 * crank - p0 * rod
    pull = p2 * crank + p0 * rod - p1 * head
    inertia = v["moving_mass"] * radius * (v["speed"] * math.pi / 30.0) ** 2 / 1000.0
    outer, inner = inertia * (1.0 + slope), inertia * (1.0 - slope)
    first, second = push - outer, inner - pull
    largest = max(abs(x) for x in (push, pull, first, second))
    if first * second >= 0.0:
        ctx.warn(
            "no_reversal",
            "The rod load has the same sign at both dead centres. The crosshead pin may not get oil; check the load over "
            "the whole turn.",
        )
    out = {
        "gas_compression": push,
        "gas_tension": pull,
        "inertia_outer": outer,
        "inertia_inner": inner,
        "combined_outer": first,
        "combined_inner": second,
        "largest_load": largest,
    }
    if v["allowed_load"] is not None:
        out["use"] = largest / v["allowed_load"]
        if largest > v["allowed_load"]:
            ctx.warn("overload", "The largest load exceeds the allowed rod load.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Piston rod load of a double acting compressor cylinder",
        version="1.0.0",
        summary="Gas load on the piston rod in compression and tension at the end of each stroke, inertia force of the moving parts at both dead centres, their sum there, and whether the load changes sign.",
        keywords=(
            "rod load",
            "gas load compressor",
            "rod reversal",
            "inertia force piston",
            "crosshead load",
            "活塞杆载荷",
            "气体力",
            "惯性力",
            "杆负荷反向",
        ),
        inputs=(
            Param("bore", "Diameter of the cylinder.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rod_diameter",
                "Diameter of the piston rod.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_pressure",
                "Suction pressure, absolute.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Discharge pressure, absolute.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ambient_pressure",
                "Absolute pressure on the end of the rod in the crosshead guide.",
                unit="kPa",
                symbol="p_0",
                required=False,
                default=101.325,
                default_reason="open crosshead guide",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moving_mass",
                "Mass of piston, rod, crosshead and the part of the connecting rod that moves with them.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
            ),
            Param("stroke", "Stroke.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Speed of the crankshaft.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "connecting_rod_length",
                "Length of the connecting rod between centres.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_load",
                "Rod load that the maker allows, for the use.",
                unit="kN",
                symbol="F_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("gas_compression", "Gas load that presses the rod, at the end of the outward stroke.", "kN", "F_gc"),
            Output("gas_tension", "Gas load that pulls the rod, at the end of the inward stroke.", "kN", "F_gt"),
            Output("inertia_outer", "Inertia force at the outer dead centre; it pulls the rod.", "kN", "F_i1"),
            Output("inertia_inner", "Inertia force at the inner dead centre; it presses the rod.", "kN", "F_i2"),
            Output("combined_outer", "Rod load at the outer dead centre, compression positive.", "kN", "F_1"),
            Output("combined_inner", "Rod load at the inner dead centre, compression positive.", "kN", "F_2"),
            Output("largest_load", "Largest of the gas and combined loads.", "kN", "F_m"),
            Output("use", "Largest load over the allowed one.", "1", "y_F"),
        ),
        formulas=(
            "A_h = (π/4)·D², A_r = (π/4)·d²",
            "F_gc = p_2·A_h − p_1·(A_h − A_r) − p_0·A_r",
            "F_gt = p_2·(A_h − A_r) + p_0·A_r − p_1·A_h",
            "λ = s/(2·l), F_i1 = m·(s/2)·ω²·(1 + λ), F_i2 = m·(s/2)·ω²·(1 − λ)",
            "F_1 = F_gc − F_i1, F_2 = F_i2 − F_gt",
            "F_m = max(|F_gc|, |F_gt|, |F_1|, |F_2|), y_F = F_m/F_z",
        ),
        assumptions=(
            "At the outer dead centre the head side has discharge and the crank side suction pressure, at the inner one the other way round.",
            "Friction and the pressure losses of the valves are left out.",
        ),
        limitations=(
            "The largest combined load can lie between the dead centres. Makers calculate it over the whole turn, with the pressures inside the cylinder.",
            "Valve losses raise the pressure difference in the cylinder above that of the lines.",
        ),
        sources=(
            BALANCE,
            KINEMATICS,
        ),
        related=(
            "mechanical/Q-8002",
            "mechanical/M-8104",
        ),
        formula=_formula,
    )
)
