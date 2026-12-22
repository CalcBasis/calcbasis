"""mechanical/M-7112 — release force, travel and wear reserve of a spring-loaded clutch."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-7112"
LINKAGE = Source(
    title="Springs, levers and pistons between pedal and pressure plate",
    license_status="own_derivation",
    note="Each lever and each pair of pistons multiplies the force and divides the travel by the same ratio; friction takes its part of the force. The springs get weaker by their rate times the wear "
    "of the linings when the clutch is closed, and stronger by the lift when it is opened.",
)


def _formula(v, ctx):
    rate = v["spring_count"] * v["spring_rate"]
    clamp = v["clamp_force"]
    lift = v["faces"] * v["face_clearance"]
    pistons = 1.0
    if v["slave_diameter"] is not None or v["master_diameter"] is not None:
        if v["slave_diameter"] is None or v["master_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: only one of the two pistons is given.",
                hint="Give master_diameter and slave_diameter, or neither for a linkage without oil.",
            )
        pistons = (v["slave_diameter"] / v["master_diameter"]) ** 2
    ratio = v["release_ratio"] * v["operating_ratio"] * pistons
    open_force = clamp + rate * lift
    hand = open_force / (ratio * v["efficiency"])
    travel = ratio * lift + v["free_travel"]
    worn = clamp - rate * v["wear"]
    out = {
        "release_force": open_force,
        "operating_force": hand,
        "operating_travel": travel,
        "bearing_force": open_force / v["release_ratio"],
        "bearing_travel": lift * v["release_ratio"],
        "lift": lift,
        "total_ratio": ratio,
        "spring_rate_total": rate,
        "worn_clamp_force": max(worn, 0.0),
        "operating_work": (clamp + open_force) / 2.0 * lift / v["efficiency"] / 1e3,
    }
    if v["slave_diameter"] is not None:
        area = math.pi / 4.0 * v["slave_diameter"] ** 2
        out["oil_pressure"] = out["bearing_force"] / (area * v["slave_lever"])
    if worn <= 0.0:
        ctx.warn("springs_run_out", "The springs lose their whole force before the wear is used up.")
    if v["needed_clamp_force"] is not None:
        out["clamp_safety"] = max(worn, 0.0) / v["needed_clamp_force"]
        out["usable_wear"] = max(clamp - v["needed_clamp_force"], 0.0) / rate
        if worn < v["needed_clamp_force"] * (1.0 - 1e-9):
            ctx.warn(
                "worn_clutch_slips",
                "With worn linings the springs press less than needed. The clutch slips before the end of its life.",
            )
    if v["allowable_force"] is not None:
        out["force_utilization"] = hand / v["allowable_force"]
        if hand > v["allowable_force"] * (1.0 + 1e-9):
            ctx.warn(
                "force_high", "The operating force is above the allowed one. Take a larger ratio or softer springs."
            )
    if v["allowable_travel"] is not None:
        out["travel_utilization"] = travel / v["allowable_travel"]
        room = v["allowable_travel"] - v["free_travel"]
        if room > 0.0:
            out["least_force"] = open_force * lift / (room * v["efficiency"])
        if travel > v["allowable_travel"] * (1.0 + 1e-9):
            ctx.warn(
                "travel_long", "The operating travel is longer than allowed. Take a smaller ratio or less clearance."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Clutch release force and travel",
        version="1.0.0",
        summary="Force and travel at the pedal, hand lever or actuator that open a spring-loaded clutch, through levers and pistons, and the clamp force left with worn linings.",
        keywords=(
            "clutch release force",
            "clutch pedal force",
            "clutch linkage",
            "release bearing force",
            "clutch travel",
            "clutch hydraulic ratio",
            "clutch spring wear reserve",
            "离合器操纵力",
            "离合器踏板力",
            "离合器分离力",
            "分离轴承力",
            "踏板行程",
        ),
        inputs=(
            positive("clamp_force", "Force of all springs with the clutch closed and new linings.", "N", "F_c"),
            positive("spring_rate", "Rate of one spring.", "N/mm", "c_s"),
            Param(
                "spring_count",
                "Springs side by side.",
                symbol="z_s",
                whole=True,
                default=1,
                default_reason="total rate given",
                hard_min=1,
                hard_max=100,
            ),
            Param(
                "faces",
                "Friction faces that have to come free.",
                symbol="z",
                whole=True,
                required=True,
                hard_min=1,
                hard_max=60,
            ),
            positive("face_clearance", "Clearance wanted at each friction face.", "mm", "j"),
            positive(
                "release_ratio",
                "Ratio of the release levers or fingers, release bearing to pressure plate.",
                None,
                "i_1",
            ),
            Param(
                "operating_ratio",
                "Ratio of the levers from pedal to master piston and from slave piston to release bearing.",
                symbol="i_2",
                default=1.0,
                default_reason="no further levers",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            optional("master_diameter", "Diameter of the piston on the side of the pedal.", "mm", "d_1"),
            optional("slave_diameter", "Diameter of the piston on the side of the clutch.", "mm", "d_2"),
            Param(
                "slave_lever",
                "Part of operating_ratio that lies between slave piston and release bearing.",
                symbol="i_s",
                default=1.0,
                default_reason="piston on the release bearing",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency of levers, cables and pistons.",
                symbol="η",
                default=0.85,
                default_reason="greased joints",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "free_travel",
                "Travel at the pedal before anything moves.",
                unit="mm",
                symbol="s_0",
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "wear",
                "Wear of all linings together until they are replaced.",
                unit="mm",
                symbol="w",
                default=0.0,
                default_reason="new linings",
                hard_min=0.0,
            ),
            optional("needed_clamp_force", "Clamp force that carries the torque.", "N", "F_n"),
            optional("allowable_force", "Largest force of the driver or the actuator.", "N", "F_zul"),
            optional("allowable_travel", "Longest travel of pedal or actuator.", "mm", "s_zul"),
        ),
        outputs=(
            Output("operating_force", "Force at the pedal, lever or actuator at the end of the travel.", "N", "F_p"),
            Output("operating_travel", "Travel there.", "mm", "s_p"),
            Output("release_force", "Force on the pressure plate of the open clutch.", "N", "F_o"),
            Output("bearing_force", "Force on the release bearing.", "N", "F_b"),
            Output("bearing_travel", "Travel of the release bearing.", "mm", "s_b"),
            Output("lift", "Lift of the pressure plate.", "mm", "s"),
            Output("total_ratio", "Ratio from the pedal to the pressure plate.", "1", "i"),
            Output("spring_rate_total", "Rate of all springs.", "N/mm", "c"),
            Output("worn_clamp_force", "Clamp force with worn linings.", "N", "F_w"),
            Output("clamp_safety", "Clamp force with worn linings over the needed one.", "1", "S"),
            Output("usable_wear", "Wear until the springs reach the needed force.", "mm", "w_max"),
            Output("oil_pressure", "Oil pressure in the slave cylinder.", "MPa", "p"),
            Output("operating_work", "Work for one release.", "J", "W"),
            Output("force_utilization", "Operating force over allowable force.", "1", "u_F"),
            Output("travel_utilization", "Operating travel over allowable travel.", "1", "u_s"),
            Output("least_force", "Force if the whole allowed travel is used by a larger ratio.", "N", "F_m"),
        ),
        formulas=(
            "c = z_s·c_s, s = z·j, i = i_1·i_2·(d_2/d_1)²",
            "F_o = F_c + c·s, F_p = F_o/(i·η), s_p = i·s + s_0",
            "F_b = F_o/i_1, s_b = i_1·s, p = 4·F_b/(i_s·π·d_2²)",
            "F_w = F_c − c·w, S = F_w/F_n, w_max = (F_c − F_n)/c",
            "W = (F_c + F_o)/2·s/η, F_m = F_o·s/[(s_zul − s_0)·η]",
        ),
        assumptions=(
            "The springs are linear between the worn and the open state. For a diaphragm spring use the rate at the working point.",
            "Levers, cables and linings are stiff.",
        ),
        limitations=(
            "Elastic linings and cables add travel.",
            "A diaphragm spring gets softer when it is opened, so its release force can fall with the travel.",
            "What force a person can give many times a day has to be taken from ergonomic rules.",
        ),
        sources=(LINKAGE,),
        related=("mechanical/M-7101", "mechanical/M-7107", "mechanical/M-5408"),
        formula=_formula,
    )
)
