"""mechanical/M-6313 — pull, power and safety of a conveyor chain."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import GRAVITY, positive, whole
from ._strength import need, optional

CALC_ID = "mechanical/M-6313"
PULL = Source(
    title="Forces on the two strands of a conveyor chain",
    license_status="own_derivation",
    note="Weight along the track plus friction across it for the carrying and the returning strand. For rollers the friction at the pin and the rolling resistance act on the roller radius. The "
    "chain runs on the wheel like on a polygon, which speeds it up and down.",
)


def _formula(v, ctx):
    angle = math.radians(v["inclination"])
    length = v["length"]
    run, rise = length * math.cos(angle), length * math.sin(angle)
    if v["friction_coefficient"] is not None:
        if v["roller_diameter"] is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: both a friction coefficient and a roller are given.",
                hint="Give friction_coefficient for a sliding chain or a measured value, or the data of the rollers.",
            )
        friction = v["friction_coefficient"]
    else:
        need(CALC_ID, v, "a chain on rollers", "roller_diameter", "pin_diameter", "pin_friction")
        if v["pin_diameter"] >= v["roller_diameter"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the pin is not thinner than the roller.",
                hint="Give the outer diameter of the roller and the diameter on which it slides.",
            )
        friction = (v["pin_friction"] * v["pin_diameter"] + 2.0 * v["rolling_arm"]) / v["roller_diameter"]
    chain, load = v["chain_mass"], v["load_mass"]
    slide = (
        v["load_friction"] * load * v["accumulation_length"] * math.cos(angle)
        if v["accumulation_length"] > 0.0
        else 0.0
    )
    if v["accumulation_length"] > length * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the load piles up over a longer way than the conveyor has.",
            hint="accumulation_length is the part of the length where the load is held back.",
        )
    carry = GRAVITY * ((chain + load) * (friction * run + rise) + slide) + v["extra_force"]
    back = GRAVITY * chain * (friction * run - rise)
    # tensions where the chain leaves the driving wheel, at the tail wheel and where it comes back; the lowest one is that of the take-up
    lift = v["take_up_force"] - min(0.0, back, back + carry)
    leaving, tail, coming = lift, lift + back, lift + back + carry
    tight = max(leaving, tail, coming)
    pull = carry + back
    speed = v["chain_speed"]
    loss = 1.0 / v["efficiency"] if pull >= 0.0 else v["efficiency"]
    out = {
        "friction_value": friction,
        "carry_force": carry,
        "return_force": back,
        "effective_pull": pull,
        "tight_tension": tight,
        "shaft_force": leaving + coming,
        "drive_power": pull * speed * loss / 1e3,
        "load_power": GRAVITY * load * rise * speed / 1e3,
        "moving_mass": (2.0 * chain + load) * length,
    }
    if v["load_mass"] > 0.0:
        out["mass_flow"] = load * speed * 3.6
    jerk = 0.0
    if v["pitch"] is not None or v["teeth"] is not None:
        need(CALC_ID, v, "the polygon effect", "pitch", "teeth")
        z = whole(CALC_ID, v["teeth"], "teeth", 4)
        half = math.pi / z
        radius = v["pitch"] / (2.0 * math.sin(half)) / 1e3
        turn = 2.0 * half * speed * 1e3 / v["pitch"]  # rad/s, one tooth per pitch
        jerk = out["moving_mass"] * turn**2 * radius * math.sin(half)
        out.update(
            wheel_speed=turn * 30.0 / math.pi,
            polygon_force=jerk,
            drive_torque=pull * speed / turn * loss,
        )
    peak = tight + jerk
    out["peak_tension"] = peak
    if v["breaking_load"] is not None:
        out["safety"] = v["breaking_load"] * v["chains"] * 1e3 / peak
        if v["wanted_safety"] is not None and out["safety"] < v["wanted_safety"] * (1.0 - 1e-9):
            ctx.warn("chain_weak", "The chain is weaker than the wanted safety asks for.")
    if back < 0.0:
        ctx.warn(
            "return_runs_down",
            "The returning strand runs down by itself and pulls at the drive. Check that it stays guided.",
        )
    if pull < 0.0:
        ctx.warn("runs_by_itself", "The load drives the conveyor. It needs a brake, and the power is given back.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conveyor chain pull and power",
        version="1.0.0",
        summary="Pull, power, highest tension and safety of a conveyor chain on slides or rollers, level or inclined, with load that piles up and the polygon effect.",
        keywords=(
            "conveyor chain pull",
            "chain conveyor",
            "slat conveyor",
            "conveyor chain tension",
            "chain conveyor power",
            "accumulating conveyor chain",
            "输送链牵引力",
            "链式输送机",
            "板链输送机",
            "输送链功率",
            "积放输送",
        ),
        inputs=(
            positive("length", "Length of the conveyor between the wheels.", "m", "L"),
            Param(
                "inclination",
                "Angle of the track, positive if the load goes up.",
                unit="deg",
                symbol="β",
                default=0.0,
                default_reason="level",
                hard_min=-60.0,
                hard_max=60.0,
            ),
            positive("chain_mass", "Mass of one strand per length, all chains with slats.", "kg/m", "q_c"),
            Param("load_mass", "Mass of the load per length.", unit="kg/m", symbol="q_m", required=True, hard_min=0.0),
            positive("chain_speed", "Speed of the chain.", "m/s", "v"),
            optional(
                "friction_coefficient",
                "Friction coefficient of the chain on its track. Left out, it follows from the rollers.",
                None,
                "μ",
            ),
            optional("roller_diameter", "Outer diameter of the chain rollers.", "mm", "D_r"),
            optional("pin_diameter", "Diameter on which the rollers slide.", "mm", "d_p"),
            optional("pin_friction", "Friction coefficient at this diameter.", None, "μ_p"),
            Param(
                "rolling_arm",
                "Lever of the rolling resistance.",
                unit="mm",
                symbol="e_r",
                default=0.5,
                default_reason="steel rollers on a steel track",
                hard_min=0.0,
            ),
            Param(
                "accumulation_length",
                "Length where the load is held back and the chain slides under it.",
                unit="m",
                symbol="L_a",
                default=0.0,
                default_reason="no piling up",
                hard_min=0.0,
            ),
            Param(
                "load_friction",
                "Friction coefficient between load and chain.",
                symbol="μ_m",
                default=0.3,
                default_reason="dry load on steel",
                hard_min=0.0,
                hard_max=1.5,
            ),
            Param(
                "extra_force",
                "Other forces against the motion, such as scrapers and side guides.",
                unit="N",
                symbol="F_x",
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "take_up_force",
                "Tension that the take-up keeps in the slack chain.",
                unit="N",
                symbol="F_v",
                default=0.0,
                default_reason="chain hangs loose",
                hard_min=0.0,
            ),
            Param(
                "efficiency",
                "Efficiency of wheels and drive.",
                symbol="η",
                default=0.9,
                default_reason="chain wheels and gearbox",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            optional("pitch", "Pitch of the chain.", "mm", "p"),
            optional("teeth", "Teeth of the driving wheel, counted in chain pitches.", None, "z"),
            optional("breaking_load", "Breaking load of one chain.", "kN", "F_B"),
            Param(
                "chains",
                "Chains side by side.",
                symbol="n",
                whole=True,
                default=1,
                default_reason="one chain",
                hard_min=1,
                hard_max=20,
            ),
            optional("wanted_safety", "Wanted safety against breaking.", None, "S_w"),
        ),
        outputs=(
            Output("effective_pull", "Pull that the drive has to give.", "N", "F_u"),
            Output("drive_power", "Power of the motor.", "kW", "P"),
            Output("tight_tension", "Highest steady tension, all chains together.", "N", "F_1"),
            Output("peak_tension", "Highest tension with the polygon effect.", "N", "F_max"),
            Output("safety", "Breaking load over highest tension.", "1", "S"),
            Output("carry_force", "Force on the carrying strand.", "N", "F_c"),
            Output("return_force", "Force on the returning strand; negative if it runs down by itself.", "N", "F_r"),
            Output("friction_value", "Friction coefficient of the chain on its track.", "1", "μ_e"),
            Output("shaft_force", "Force on the shaft of the driving wheel.", "N", "F_s"),
            Output("mass_flow", "Mass moved per hour.", "t/h", "Q_m"),
            Output("load_power", "Power that lifts the load.", "kW", "P_h"),
            Output("moving_mass", "Mass that moves with the chain.", "kg", "m"),
            Output("wheel_speed", "Speed of the driving wheel.", "rpm", "n_w"),
            Output("polygon_force", "Force from the uneven speed of the chain.", "N", "F_p"),
            Output("drive_torque", "Mean torque at the driving wheel.", "N*m", "T"),
        ),
        formulas=(
            "μ_e = μ, or for rollers (μ_p·d_p + 2·e_r)/D_r",
            "F_c = g·[(q_c + q_m)·L·(μ_e·cos β + sin β) + μ_m·q_m·L_a·cos β] + F_x",
            "F_r = g·q_c·L·(μ_e·cos β − sin β), F_u = F_c + F_r, P = F_u·v/η, or F_u·v·η if F_u < 0",
            "F_0 = F_v − min(0, F_r, F_r + F_c), F_1 = max(F_0, F_0 + F_r, F_0 + F_r + F_c)",
            "F_s = 2·F_0 + F_r + F_c, F_max = F_1 + F_p, S = n·F_B/F_max",
            "R_w = p/[2·sin(π/z)], ω = 2·π·v/(z·p), F_p = (2·q_c + q_m)·L·ω²·R_w·sin(π/z)",
            "T = P/ω, Q_m = q_m·v, P_h = g·q_m·L·v·sin β",
        ),
        assumptions=(
            "The drive is at the end to which the load moves, the take-up keeps the lowest tension of the chain, and the returning strand lies on a track with the same friction.",
            "The load is spread evenly over the length.",
            "All moving parts follow the uneven speed of the chain, which gives the highest force.",
        ),
        limitations=(
            "Starting under load and jams give higher forces. Add a service factor of your own.",
            "Bends in the track press the chain on the guide and raise the tension; they are not contained.",
            "The bearing pressure in the chain joints has to be checked with the data of the maker.",
        ),
        sources=(PULL,),
        related=("mechanical/M-6306", "mechanical/M-6307", "mechanical/M-6311"),
        formula=_formula,
    )
)
