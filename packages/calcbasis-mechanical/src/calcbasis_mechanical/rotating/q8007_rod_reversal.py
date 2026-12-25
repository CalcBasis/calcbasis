"""mechanical/Q-8007 — reversal of the rod load over the turn."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, IDEAL_GAS, KINEMATICS, circle, ordered, scope_error

CALC_ID = "mechanical/Q-8007"


STEPS = 7200


def _pressure(volume, falling, clearance, low, high, n):
    """Pressure of one end; volume over the swept volume."""
    if falling:
        return min(high, low * ((1.0 + clearance) / volume) ** n)
    if clearance == 0.0:
        return low
    return max(low, high * (clearance / volume) ** n)


def _formula(v, ctx):
    p1, p2, n = v["suction_pressure"], v["discharge_pressure"], v["exponent"]
    ordered(CALC_ID, p1, p2)
    if v["rod_diameter"] >= v["bore"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the rod must be thinner than the piston.", hint="Check the units."
        )
    lam = v["stroke"] / (2.0 * v["connecting_rod_length"])
    if lam >= 0.5:
        raise scope_error(CALC_ID, "the connecting rod is shorter than the stroke.", "Give the length between centres.")
    head, rod = circle(v["bore"]), circle(v["rod_diameter"])
    crank = head - rod
    inertia = v["moving_mass"] * v["stroke"] / 2000.0 * (v["speed"] * math.pi / 30.0) ** 2 / 1000.0
    gas, mass, total = [], [], []
    for i in range(STEPS):
        a = 2.0 * math.pi * (i + 0.5) / STEPS  # from the outer dead centre, where the head end is smallest
        s, c = math.sin(a), math.cos(a)
        root = math.sqrt(1.0 - (lam * s) ** 2)
        x = 0.5 * (1.0 - c + (1.0 - root) / lam)  # travel over the stroke
        inward = a < math.pi  # the head end grows
        ph = _pressure(v["head_clearance"] + x, not inward, v["head_clearance"], p1, p2, n)
        pc = _pressure(v["crank_clearance"] + 1.0 - x, inward, v["crank_clearance"], p1, p2, n)
        gas.append(ph * head - pc * crank - v["ambient_pressure"] * rod)
        mass.append(inertia * (c + lam * (c * c - s * s + lam * lam * s**4) / root**3))
        total.append(gas[-1] - mass[-1])
    push, pull = max(0.0, max(total)), max(0.0, -min(total))
    pressed = 360.0 * sum(f > 0.0 for f in total) / STEPS
    angle = min(pressed, 360.0 - pressed)
    share = min(push, pull) / max(push, pull)
    if angle == 0.0:
        ctx.warn("no_reversal", "The load never changes its direction: the crosshead pin gets no oil on one side.")
    elif (v["required_angle"] is not None and angle < v["required_angle"]) or (
        v["required_force_share"] is not None and share < v["required_force_share"]
    ):
        ctx.warn("weak_reversal", "The reversal is shorter or weaker than asked for.")
    return {
        "largest_compression": push,
        "largest_tension": pull,
        "reversal_angle": angle,
        "reversal_force_share": share,
        "gas_compression": max(0.0, max(gas)),
        "gas_tension": max(0.0, -min(gas)),
        "inertia_peak": max(abs(f) for f in mass),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reversal of the rod load over the turn",
        version="1.0.0",
        summary="Load on the crosshead pin of a double acting compressor cylinder over the whole turn from gas and inertia, its largest values in both directions, and the crank angle and force of the reversal that lets oil into the pin.",
        keywords=(
            "rod load reversal",
            "crosshead pin lubrication",
            "reversal angle",
            "combined rod load",
            "杆载荷反向",
            "反向角",
            "十字头销润滑",
            "综合活塞力",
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
            Param("stroke", "Stroke.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "connecting_rod_length",
                "Length of the connecting rod between centres.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed of the crankshaft.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param("moving_mass", "Mass of piston, rod and crosshead.", unit="kg", symbol="m", hard_min=0.0),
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
                "head_clearance", "Clearance volume of the head end over its swept volume.", symbol="c_h", hard_min=0.0
            ),
            Param(
                "crank_clearance",
                "Clearance volume of the crank end over its swept volume.",
                symbol="c_c",
                hard_min=0.0,
            ),
            Param("exponent", "Exponent of compression and expansion.", symbol="n_p", hard_min=1.0, hard_max=2.0),
            Param(
                "required_angle",
                "Least angle of the reversal that is asked for.",
                unit="deg",
                symbol="φ_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=180.0,
            ),
            Param(
                "required_force_share",
                "Least reversed peak over the main peak that is asked for.",
                symbol="r_z",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("largest_compression", "Largest load that presses the rod.", "kN", "F_c"),
            Output("largest_tension", "Largest load that pulls the rod.", "kN", "F_t"),
            Output(
                "reversal_angle",
                "Crank angle per turn over which the load has the less frequent direction.",
                "deg",
                "φ_r",
            ),
            Output("reversal_force_share", "Peak of the smaller direction over that of the larger.", "1", "r"),
            Output("gas_compression", "Largest gas load that presses the rod.", "kN", "F_gc"),
            Output("gas_tension", "Largest gas load that pulls the rod.", "kN", "F_gt"),
            Output("inertia_peak", "Largest inertia force.", "kN", "F_i"),
        ),
        formulas=(
            "x(φ) = r·(1 − cos φ) + l − √(l² − r²·sin² φ), r = s/2",
            "p = min{p_2, p_1·[(1 + c)·V_s/V]^n_p} when V falls, p = max{p_1, p_2·[c·V_s/V]^n_p} when V grows",
            "F(φ) = p_h·A_h − p_c·A_c − p_0·A_r − m·a(φ)",
        ),
        assumptions=(
            "Valves open and close without delay or loss; losses can be put into the two pressures.",
            "The load is read at steps of a twentieth of a degree.",
            "Clearance gas expands with the same exponent as the compression.",
        ),
        limitations=(
            "The least angle and force of the reversal depend on pin, bushing and oil supply and must come from the maker or the standard agreed on.",
            "The same check is needed for every load step, also with unloaded ends.",
        ),
        sources=(
            BALANCE,
            KINEMATICS,
            IDEAL_GAS,
        ),
        related=(
            "mechanical/Q-8006",
            "mechanical/Q-8002",
            "mechanical/Q-8009",
        ),
        formula=_formula,
    )
)
