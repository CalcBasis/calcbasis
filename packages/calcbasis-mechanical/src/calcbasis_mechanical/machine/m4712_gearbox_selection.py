"""mechanical/M-4712 — selection of a standard gearbox from a catalogue (IS 7403)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-4712"
IS_7403 = Source(
    title="IS 7403:1974, Code of practice for selection of standard worm and helical gear boxes",
    publisher="Bureau of Indian Standards, 1974",
    license_status="cite_only",
    section="3 and 5",
    url="https://law.resource.org/pub/in/bis/S01/is.7403.1974.pdf",
    note="Read for the steps of the selection, the peak and brake checks and the overhung load with its load factors. The tables of service "
    "factors and of machine types are not reproduced; the service factor is an input.",
)
FACTORS = {"sprocket": 1.0, "spur_pinion": 1.25, "v_belt_pulley": 1.5, "flat_belt_pulley": 3.0}


def _formula(v, ctx):
    power, fast, slow = v["power"], v["input_speed"], v["output_speed"]
    turn_in, turn_out = (math.pi * speed / 30.0 for speed in (fast, slow))
    equivalent = power * v["service_factor"]
    peak = 0.5 * v["peak_power"] if v["peak_power"] is not None else 0.0
    brake = 0.0
    motor = 1000.0 * power / turn_in
    if v["brake_torque"] is not None and v["brake_torque"] > motor:
        brake = v["brake_torque"] * turn_in / 1000.0
    required = max(equivalent, peak, brake)
    out = {
        "ratio": fast / slow,
        "equivalent_power": equivalent,
        "required_power": required,
        "input_torque": motor,
        "output_torque": 1000.0 * power / turn_out,
        "governing_case": 1 if required == equivalent else 2 if required == peak else 3,
    }
    if required > equivalent:
        ctx.warn(
            "peak_or_brake_governs",
            "The peak load decides the size." if required == peak else "The brake decides the size.",
        )
    if v["rated_power"] is not None:
        out["utilization"] = 100.0 * required / v["rated_power"]
        out["real_service_factor"] = v["rated_power"] / power
        if out["utilization"] > 100.0:
            ctx.warn("gearbox_too_small", "The rated power is below the required one. Take the next size.")
    if v["overhung_member"] is not None or v["pitch_radius"] is not None:
        need(CALC_ID, v, "the overhung load", "overhung_member", "pitch_radius")
        load = FACTORS[v["overhung_member"]] * 1000.0 * out["output_torque"] / v["pitch_radius"]
        out["overhung_load"] = load
        if v["permissible_overhung_load"] is not None:
            out["overhung_utilization"] = 100.0 * load / v["permissible_overhung_load"]
            if out["overhung_utilization"] > 100.0:
                ctx.warn(
                    "overhung_load_too_large",
                    "The pull on the output shaft is too large. Take a larger wheel or an outer bearing.",
                )
    elif v["permissible_overhung_load"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the overhung load needs the wheel on the output shaft.",
            hint="Give overhung_member and pitch_radius.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gearbox selection: service factor, peak load and overhung load",
        version="1.0.0",
        summary="Rated power that a catalogue gearbox needs for a machine, from the service factor, the peak power and the brake, with the ratio, "
        "the output torque and the radial load of a sprocket, pinion or pulley on its shaft.",
        keywords=(
            "gearbox selection",
            "gearbox size for a motor",
            "多大的减速机",
            "speed reducer selection",
            "gear reducer service factor",
            "overhung load",
            "radial load output shaft",
            "geared motor sizing",
            "IS 7403",
            "worm gearbox selection",
            "减速器选型",
            "减速机选型",
            "工况系数",
            "服务系数 减速机",
            "轴伸径向力",
            "减速机 功率",
        ),
        inputs=(
            positive("power", "Power that the machine needs.", "kW", "P"),
            positive("input_speed", "Speed of the fast shaft.", "rpm", "n_1"),
            positive("output_speed", "Speed of the slow shaft.", "rpm", "n_2"),
            positive(
                "service_factor", "Service factor from the maker or from the standard, there 0.75 to 2.5.", None, "S"
            ),
            optional("peak_power", "Largest power for up to 15 s, for example at the start.", "kW", "P_p"),
            optional("brake_torque", "Torque of a brake on the motor.", "N*m", "T_b"),
            optional("rated_power", "Rated power of the chosen gearbox at this ratio and speed.", "kW", "P_r"),
            Param(
                "overhung_member",
                "Wheel on the output shaft.",
                kind="choice",
                choices=tuple(FACTORS),
                required=False,
            ),
            optional("pitch_radius", "Pitch radius of this wheel.", "mm", "r"),
            optional("permissible_overhung_load", "Overhung load that the gearbox may carry.", "N", "F_zul"),
        ),
        outputs=(
            Output("required_power", "Rated power that the gearbox needs.", "kW", "P_req"),
            Output("ratio", "Speed ratio.", "1", "i"),
            Output("output_torque", "Torque at the slow shaft, without losses.", "N*m", "T_2"),
            Output("overhung_load", "Radial load on the slow shaft.", "N", "F_q"),
            Output("utilization", "Required over rated power.", "percent", "η"),
            Output("real_service_factor", "Service factor that the chosen gearbox has.", "1", "S_r"),
            Output("overhung_utilization", "Radial load over the permissible one.", "percent", "η_q"),
            Output("governing_case", "What decides: 1 service factor, 2 peak load, 3 brake.", "1", "k"),
            Output("equivalent_power", "Power times service factor.", "kW", "P_e", intermediate=True),
            Output("input_torque", "Torque of the motor at this power.", "N*m", "T_1", intermediate=True),
        ),
        formulas=(
            "i = n_1/n_2, T_1 = 30·P/(π·n_1), T_2 = 30·P/(π·n_2), P_e = S·P",
            "P_req = max(P_e, P_p/2, π·n_1·T_b/30), the brake counts only if T_b > T_1",
            "η = P_req/P_r, S_r = P_r/P",
            "F_q = K·T_2/r, η_q = F_q/F_zul",
            "K = 1 sprocket, 1.25 spur pinion, 1.5 V-belt pulley, 3 flat belt pulley",
        ),
        assumptions=(
            "The gearbox may carry twice its rated power for up to 15 s, as the standard says.",
            "The output torque is given without losses, which is on the safe side for the machine load on the gearbox.",
        ),
        limitations=(
            "Check the thermal rating of the maker as well. Worm gearboxes and long running times often get too hot first.",
            "The factors K are from 1974. If the maker gives his own, use those.",
            "The place of the overhung load on the shaft matters. Compare it with the place for which the maker gives his limit.",
            "Machines with a large inertia or frequent reversals need the advice of the maker.",
        ),
        sources=(IS_7403,),
        related=("mechanical/M-4711", "mechanical/M-7001", "mechanical/M-7305", "mechanical/M-4605"),
        formula=_formula,
    )
)
