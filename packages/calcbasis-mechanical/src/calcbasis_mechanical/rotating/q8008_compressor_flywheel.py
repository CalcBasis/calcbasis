"""mechanical/Q-8008 — flywheel of a piston compressor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CLEARANCE_CYCLE, FLYWHEEL, KINEMATICS, circle, cycle_volumes, ordered, path_work, scope_error

CALC_ID = "mechanical/Q-8008"


STEPS = 1440  # points per turn


def _formula(v, ctx):
    ordered(CALC_ID, v["suction_pressure"], v["discharge_pressure"])
    p1, ratio = v["suction_pressure"], v["discharge_pressure"] / v["suction_pressure"]
    slope = v["stroke"] / (2.0 * v["rod_length"])
    if slope >= 0.5:
        raise scope_error(CALC_ID, "the connecting rod is shorter than the stroke.", "Give the length between centres.")
    if v["rod_diameter"] >= v["bore"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the rod must be thinner than the piston.", hint="Check the units."
        )
    if ratio > 200.0:
        raise scope_error(CALC_ID, "the pressure ratio exceeds 200.", "Compress in stages.")
    clearance, n = v["clearance"], v["exponent"]
    small, wide = cycle_volumes(clearance, ratio, n, n)
    if wide >= 1.0 + clearance:
        raise scope_error(
            CALC_ID, "the gas in the clearance expands over the whole stroke.", "Lower the ratio or the clearance."
        )

    def outward(x):
        """Work taken in while the volume grows from the clearance to clearance + x, over p_1 times swept volume."""
        volume = clearance + x
        if volume <= wide:
            return path_work(ratio, clearance, volume, n)
        return path_work(ratio, clearance, wide, n) - (volume - wide)

    def inward(x):
        """Work taken in while the volume shrinks from the full stroke to clearance + x."""
        volume = clearance + x
        if volume >= small:
            return path_work(1.0, 1.0 + clearance, volume, n)
        return path_work(1.0, 1.0 + clearance, small, n) + ratio * (small - volume)

    whole = outward(1.0) + inward(0.0)
    length = v["stroke"] / 1000.0
    omega = v["speed"] * math.pi / 30.0
    ends = [(circle(v["bore"]) * length, False)]
    if v["acting"] == "double":
        ends.append(((circle(v["bore"]) - circle(v["rod_diameter"])) * length, True))

    def cylinder(turn):
        """Work in kJ that one cylinder has taken in at an angle in [0, 1) of a turn after its head dead centre."""
        angle = 2.0 * math.pi * turn
        sine, cosine = math.sin(angle), math.cos(angle)
        root = math.sqrt(1.0 - (slope * sine) ** 2)
        x = min(1.0, max(0.0, 0.5 * (1.0 - cosine + (1.0 - root) / slope)))
        speed = 0.5 * length * omega * sine * (1.0 + slope * cosine / root)
        total = 0.5 * v["moving_mass"] * speed**2 / 1000.0
        for swept, crank_end in ends:
            if crank_end:  # its volume shrinks while that of the head end grows
                part = inward(1.0 - x) if turn < 0.5 else inward(0.0) + outward(1.0 - x)
            else:
                part = outward(x) if turn < 0.5 else outward(1.0) + inward(x)
            total += p1 * swept * part
        return total

    each = p1 * whole * sum(swept for swept, _ in ends)
    offsets = [(row["angle"] / 360.0) % 1.0 for row in v["cranks"]]
    work = each * len(offsets)
    stored = []
    for i in range(STEPS):
        turn = i / STEPS
        taken = 0.0
        for offset in offsets:
            place = turn - offset
            taken += cylinder(place % 1.0) + math.floor(place) * each
        stored.append(work * turn - taken)
    swing = max(stored) - min(stored)
    inertia = 1000.0 * swing / (v["irregularity"] * omega**2)
    out = {
        "energy_swing": swing,
        "work_per_turn": work,
        "swing_share": swing / work,
        "mean_torque": work / (2.0 * math.pi),
        "power": work * v["speed"] / 60.0,
        "needed_inertia": inertia,
        "flywheel_inertia": max(0.0, inertia - v["present_inertia"]),
    }
    if v["present_inertia"] > 0.0:
        out["present_irregularity"] = 1000.0 * swing / (v["present_inertia"] * omega**2)
        if out["present_irregularity"] > 1.0:
            ctx.warn("stops", "Without a flywheel the machine might not get over the dead centres.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flywheel of a piston compressor",
        version="1.0.0",
        summary="Swing of the energy over one turn of a piston compressor with one or more equal cylinders, single or double acting, from the gas work and the moving masses, and the moment of inertia that keeps the speed within the wanted irregularity.",
        keywords=(
            "compressor flywheel",
            "tangential force diagram",
            "degree of irregularity",
            "torque fluctuation",
            "crank arrangement",
            "飞轮",
            "转动惯量",
            "切向力图",
            "不均匀度",
            "曲轴扭矩波动",
        ),
        inputs=(
            Param("bore", "Diameter of the cylinders.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rod_diameter",
                "Diameter of the piston rod, for double acting cylinders.",
                unit="mm",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="rod neglected",
                hard_min=0.0,
            ),
            Param("stroke", "Stroke of the piston.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rod_length",
                "Length of the connecting rod between centres.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clearance",
                "Clearance volume over the swept volume, at both ends.",
                symbol="ε",
                hard_min=0.0,
                hard_max=1.0,
                hard_min_exclusive=True,
            ),
            Param(
                "acting",
                "single for gas on the side of the cylinder head only, double for both sides.",
                kind="choice",
                choices=("single", "double"),
            ),
            Param(
                "cranks",
                "Crank angle of each cylinder against the first one, one row for each cylinder. For cylinders in a V or side by side against each other take the difference of the dead centres.",
                kind="table",
                fields=(Param("angle", "Angle.", unit="deg", hard_min=-360.0, hard_max=360.0),),
                min_rows=1,
                max_rows=24,
            ),
            Param(
                "suction_pressure",
                "Absolute pressure in the cylinder during suction.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Absolute pressure in the cylinder during discharge.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("exponent", "Exponent of compression and expansion.", symbol="n", hard_min=1.0, hard_max=2.0),
            Param(
                "moving_mass",
                "Mass that moves to and fro in each cylinder.",
                unit="kg",
                symbol="m",
                required=False,
                default=0.0,
                default_reason="slow machine",
                hard_min=0.0,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "irregularity",
                "Degree of irregularity allowed: largest less smallest speed over the mean speed.",
                symbol="δ",
                hard_min=0.0001,
                hard_max=0.2,
            ),
            Param(
                "present_inertia",
                "Moment of inertia already there: motor, coupling and crankshaft.",
                unit="kg*m**2",
                symbol="J_0",
                required=False,
                default=0.0,
                default_reason="none counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("energy_swing", "Largest less smallest stored energy over one turn.", "kJ", "ΔE"),
            Output("work_per_turn", "Indicated work of all cylinders per turn.", "kJ", "W"),
            Output("swing_share", "Energy swing over the work per turn.", "1", "ξ"),
            Output("mean_torque", "Mean torque.", "kN*m", "T_m"),
            Output("power", "Indicated power.", "kW", "P_i"),
            Output("needed_inertia", "Moment of inertia needed in all.", "kg*m**2", "J"),
            Output("flywheel_inertia", "Moment of inertia of the flywheel.", "kg*m**2", "J_f"),
            Output("present_irregularity", "Degree of irregularity without a flywheel.", "1", "δ_0"),
        ),
        formulas=(
            "ΔE = max[W_m(θ) − W_g(θ) − W_k(θ)] − min[…]",
            "W_m = W·θ/(2·π), W_k = Σ m·v²/2",
            "J = ΔE/(δ·ω²), J_f = J − J_0",
        ),
        assumptions=(
            "The motor gives a constant torque over the turn.",
            "All cylinders are equal, and valves work without delay and at constant pressure.",
            "The connecting rod counts with its share in the mass that moves to and fro.",
        ),
        limitations=(
            "Friction is left out; it adds a nearly constant torque.",
            "Multistage machines have unequal cylinders: treat them with the torque diagram of the maker.",
            "Electric motors on a grid can resonate with the swinging torque, and long shafts can twist: both need a torsional study.",
        ),
        sources=(
            FLYWHEEL,
            CLEARANCE_CYCLE,
            KINEMATICS,
        ),
        related=(
            "mechanical/M-7309",
            "mechanical/M-7310",
            "mechanical/Q-8005",
            "mechanical/Q-8006",
            "mechanical/Q-4004",
        ),
        formula=_formula,
    )
)
