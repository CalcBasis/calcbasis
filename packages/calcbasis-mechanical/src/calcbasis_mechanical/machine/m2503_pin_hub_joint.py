"""mechanical/M-2503 — cross pin or lengthwise round pin between shaft and hub."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import need, optional

CALC_ID = "mechanical/M-2503"
STATICS = Source(
    title="Equilibrium of a pinned joint between shaft and hub",
    license_status="own_derivation",
    note="A cross pin is cut in two planes. In the shaft the pressure from the torque grows linearly from the middle to the edge; "
    "in the hub it is taken as even over the wall. A lengthwise pin sits half in the shaft and half in the hub and is cut along "
    "its axis.",
)


def _formula(v, ctx):
    shaft, pin = v["shaft_diameter"], v["pin_diameter"]
    torque, axial = v["torque"] * 1e3, v["axial_force"] * 1e3
    if torque == 0.0 and axial == 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: there is no load.", hint="Give torque or axial_force.")
    if pin >= shaft:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pin is as thick as the shaft.",
            hint="Cross pins are usually about a quarter of the shaft diameter.",
        )
    count = whole(CALC_ID, v["pin_count"], "the number of pins", 1)
    if v["arrangement"] == "cross":
        need(CALC_ID, v, "a cross pin", "hub_diameter")
        hub = v["hub_diameter"]
        if hub <= shaft:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the hub is not larger than the shaft.",
                hint="hub_diameter is the outside diameter of the hub.",
            )
        section = math.pi / 4.0 * pin**2
        shear = math.hypot(torque / shaft, axial / 2.0) / section / count
        in_shaft = math.hypot(6.0 * torque / (pin * shaft**2), axial / (pin * shaft)) / count
        in_hub = math.hypot(4.0 * torque / (pin * (hub**2 - shaft**2)), axial / (pin * (hub - shaft))) / count
        if pin > 0.35 * shaft:
            ctx.warn("pin_weakens_shaft", "The hole takes more than a third of the shaft; check the shaft at the hole.")
    else:
        need(CALC_ID, v, "a lengthwise pin", "pin_length")
        if axial != 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a lengthwise pin does not carry an axial force.",
                hint="Set axial_force to 0 and hold the hub with a ring or a shoulder.",
            )
        force = 2.0 * torque / shaft / count
        shear = force / (pin * v["pin_length"])
        in_shaft = in_hub = 2.0 * force / (pin * v["pin_length"])
    out = {"shear_stress": shear, "pressure_shaft": in_shaft, "pressure_hub": in_hub}
    grow = 2.0 if v["arrangement"] == "cross" else 1.0
    uses, sizes = [], []
    for name, value, allowed, power in (
        ("shear_utilization", shear, v["allowable_shear_stress"], grow),
        ("shaft_utilization", in_shaft, v["allowable_pressure_shaft"], 1.0),
        ("hub_utilization", in_hub, v["allowable_pressure_hub"], 1.0),
    ):
        if allowed is not None:
            out[name] = value / allowed
            uses.append(out[name])
            sizes.append(pin * out[name] ** (1.0 / power))
    if uses:
        out["required_pin_diameter"] = max(sizes)
        if axial == 0.0:
            out["allowable_torque"] = torque / max(uses) / 1e3
        if max(uses) > 1.0 + 1e-9:
            ctx.warn("overloaded", "The joint is overloaded; at least one utilization is above 1.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pinned shaft-hub joint: cross pin and lengthwise pin",
        version="1.0.0",
        summary="Shear stress in the pin and pressure in shaft and hub of a joint with a cross pin or a lengthwise round pin, with "
        "the pin diameter and torque for given limits.",
        keywords=(
            "cross pin",
            "taper pin torque",
            "dowel pin hub",
            "round key",
            "pin shear shaft hub",
            "横向销连接",
            "销的剪切",
            "圆锥销传递扭矩",
            "骑缝销",
            "圆键",
        ),
        inputs=(
            Param(
                "arrangement",
                "cross: pin through shaft and hub. lengthwise: round pin along the joint line, half in the shaft.",
                kind="choice",
                choices=("cross", "lengthwise"),
                default="cross",
                default_reason="the more common pinned joint",
            ),
            Param("torque", "Torque.", unit="N*m", symbol="T", default=0.0, default_reason="no torque", hard_min=0.0),
            Param(
                "axial_force",
                "Axial force on a cross pin.",
                unit="kN",
                symbol="F_a",
                default=0.0,
                default_reason="only torque",
                hard_min=0.0,
            ),
            positive("shaft_diameter", "Shaft diameter.", "mm", "d"),
            optional("hub_diameter", "Outside diameter of the hub, for a cross pin.", "mm", "D"),
            positive("pin_diameter", "Pin diameter; for a taper pin the mean one.", "mm", "d_p"),
            optional("pin_length", "Bearing length of a lengthwise pin.", "mm", "l"),
            Param(
                "pin_count",
                "Number of pins that share the load.",
                symbol="z",
                default=1.0,
                default_reason="one pin",
                hard_min=1.0,
            ),
            optional("allowable_shear_stress", "Allowable shear stress of the pin.", "MPa", "τ_zul"),
            optional("allowable_pressure_shaft", "Allowable pressure of shaft and pin.", "MPa", "p_W"),
            optional("allowable_pressure_hub", "Allowable pressure of hub and pin.", "MPa", "p_N"),
        ),
        outputs=(
            Output("shear_stress", "Mean shear stress in the pin.", "MPa", "τ"),
            Output("pressure_shaft", "Largest pressure between pin and shaft.", "MPa", "p_1"),
            Output("pressure_hub", "Pressure between pin and hub.", "MPa", "p_2"),
            Output("shear_utilization", "Shear stress over allowable value.", "1", "u_τ"),
            Output("shaft_utilization", "Pressure in the shaft over allowable value.", "1", "u_1"),
            Output("hub_utilization", "Pressure in the hub over allowable value.", "1", "u_2"),
            Output("required_pin_diameter", "Pin diameter for the given limits.", "mm", "d_req"),
            Output("allowable_torque", "Torque for the given limits, without axial force.", "N*m", "T_zul"),
        ),
        formulas=(
            "cross: τ = 4/(z·π·d_p²)·√((T/d)² + (F_a/2)²)",
            "cross: p_1 = √((6·T/(d_p·d²))² + (F_a/(d_p·d))²)/z",
            "cross: p_2 = √((4·T/(d_p·(D² − d²)))² + (F_a/(d_p·(D − d)))²)/z",
            "lengthwise: τ = 2·T/(z·d·d_p·l), p_1 = p_2 = 2·τ",
            "u_τ = τ/τ_zul, u_1 = p_1/p_W, u_2 = p_2/p_N",
            "cross: d_req = d_p·max(√u_τ, u_1, u_2); lengthwise: d_req = d_p·max(u_τ, u_1, u_2)",
            "T_zul = T/max(u_τ, u_1, u_2)",
        ),
        assumptions=(
            "The pin fits tightly; the friction between shaft and hub is not counted.",
            "The load is shared evenly by all pins.",
        ),
        limitations=(
            "The shaft is weakened by the hole; check it with a notch factor.",
            "Bending of the pin in a loose hub is not included.",
            "For alternating torque use lower allowable values.",
        ),
        sources=(STATICS,),
        related=("mechanical/M-2205", "mechanical/M-7013", "mechanical/M-7003"),
        formula=_formula,
    )
)
