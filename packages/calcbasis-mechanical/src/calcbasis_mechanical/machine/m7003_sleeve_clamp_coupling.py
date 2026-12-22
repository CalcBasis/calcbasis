"""mechanical/M-7003 — rigid sleeve coupling with pins and split clamp coupling."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._coupling import COUPLING, SHAFT, TORQUE
from ._drive import positive

CALC_ID = "mechanical/M-7003"

CONTACT = {"line": 1.0, "cosine": 4.0 / math.pi, "uniform": math.pi / 2.0}


def _need(v, *names):
    missing = [name for name in names if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a coupling of type {v['type']} needs {', '.join(missing)}.",
            hint="Type pins needs pin_diameter; type clamp needs bolts and bolt_preload.",
        )


def _formula(v, ctx):
    torque, d, outer = v["torque"], v["shaft_diameter"], v["sleeve_diameter"]
    if outer <= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a sleeve of {outer:g} mm does not fit over a shaft of {d:g} mm.",
            hint="The outside diameter of the sleeve has to be larger than the shaft.",
        )
    moment = torque * 1000.0
    out = {
        "shaft_stress": 16.0 * moment / (math.pi * d**3),
        "sleeve_stress": 16.0 * moment * outer / (math.pi * (outer**4 - d**4)),
    }
    if v["type"] == "pins":
        _need(v, "pin_diameter")
        pin, count = v["pin_diameter"], v["pins"]
        if pin >= d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the pin is as thick as the shaft.",
                hint="Cross pins mostly have 0.2 to 0.3 times the shaft diameter.",
            )
        each = moment / count
        out["pin_shear"] = 4.0 * each / (math.pi * pin**2 * d)
        out["shaft_pressure"] = 6.0 * each / (pin * d**2)
        out["sleeve_pressure"] = 4.0 * each / (pin * (outer**2 - d**2))
        if pin > d / 3.0 * (1.0 + 1e-9):
            ctx.warn("thick_pin", "The pin is thicker than a third of the shaft and weakens it strongly.")
        return out
    _need(v, "bolts", "bolt_preload")
    force = v["bolts"] * v["bolt_preload"] * 1000.0
    ratio = CONTACT[v["contact"]] * v["friction"]
    out["clamp_force"] = force / 1000.0
    out["friction_torque"] = ratio * force * d / 1000.0
    out["safety_factor"] = out["friction_torque"] / torque
    out["required_preload"] = moment / (ratio * d * v["bolts"]) / 1000.0
    if v["grip_length"] is not None:
        peak = {"line": None, "cosine": 4.0 / math.pi, "uniform": 1.0}[v["contact"]]
        if peak is not None:
            out["clamp_pressure"] = peak * force / (d * v["grip_length"])
    if out["safety_factor"] < 1.0 - 1e-9:
        ctx.warn("slips", "The friction torque is smaller than the torque; the shaft slips in the coupling.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sleeve coupling with pins and split clamp coupling",
        version="1.0.0",
        summary="Stresses in a sleeve coupling with cross pins, or the torque that a split clamp coupling carries by friction.",
        keywords=(
            "sleeve coupling",
            "muff coupling",
            "clamp coupling",
            "split muff coupling",
            "rigid coupling",
            "cross pin",
            "套筒联轴器",
            "夹壳联轴器",
            "刚性联轴器",
        ),
        inputs=(
            Param(
                "type",
                "How each shaft end is held: pins through sleeve and shaft, or two halves pressed on by bolts.",
                kind="choice",
                choices=("pins", "clamp"),
            ),
            TORQUE,
            SHAFT,
            positive("sleeve_diameter", "Outside diameter of the sleeve or of the clamped halves.", "mm", "D"),
            positive("pin_diameter", "Diameter of the cross pins (type pins).", "mm", "d_p", required=False),
            Param(
                "pins",
                "Cross pins in each shaft end (type pins).",
                symbol="z_p",
                whole=True,
                default=1,
                default_reason="one pin through each shaft end",
                hard_min=1,
            ),
            Param(
                "bolts",
                "Bolts that press the halves on one shaft end, both sides together (type clamp).",
                symbol="z",
                whole=True,
                required=False,
                hard_min=1,
            ),
            positive("bolt_preload", "Preload of each bolt (type clamp).", "kN", "F_V", required=False),
            Param(
                "friction",
                "Friction coefficient between shaft and halves (type clamp).",
                symbol="μ",
                default=0.15,
                default_reason="usual value for dry steel on steel or cast iron",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "contact",
                "How the halves press on the shaft: line for stiff halves with clearance, cosine for a good fit, uniform for "
                "thin halves that wrap the shaft.",
                kind="choice",
                choices=("line", "cosine", "uniform"),
                default="line",
                default_reason="lowest friction torque, on the safe side",
            ),
            positive("grip_length", "Length of one shaft end in the halves (type clamp).", "mm", "l", required=False),
        ),
        outputs=(
            Output("sleeve_stress", "Torsional shear stress in the sleeve.", "MPa", "τ_D"),
            Output("shaft_stress", "Torsional shear stress in the full shaft.", "MPa", "τ_d"),
            Output("pin_shear", "Shear stress in the pin.", "MPa", "τ_p"),
            Output("shaft_pressure", "Largest pressure between pin and shaft.", "MPa", "p_d"),
            Output("sleeve_pressure", "Mean pressure between pin and sleeve.", "MPa", "p_D"),
            Output("friction_torque", "Torque at which the shaft slips.", "N*m", "T_R"),
            Output("safety_factor", "Friction torque over torque.", "1", "S"),
            Output("required_preload", "Preload of each bolt at which S = 1.", "kN", "F_req"),
            Output("clamp_force", "Force that presses the halves on one shaft end.", "kN", "F_C"),
            Output("clamp_pressure", "Largest pressure on the shaft.", "MPa", "p_C"),
        ),
        formulas=(
            "τ_d = 16·T/(π·d³), τ_D = 16·T·D/(π·(D⁴ − d⁴))",
            "pins: τ_p = 4·T/(z_p·π·d_p²·d)",
            "pins: p_d = 6·T/(z_p·d_p·d²), p_D = 4·T/(z_p·d_p·(D² − d²))",
            "clamp: F_C = z·F_V, T_R = κ·μ·F_C·d, S = T_R/T",
            "κ = 1 (line), 4/π (cosine), π/2 (uniform)",
            "F_req = T/(κ·μ·d·z), p_C = F_C/(d·l) (uniform), 4·F_C/(π·d·l) (cosine)",
        ),
        assumptions=(
            "All pins or bolts carry the same share.",
            "The pressure of the pin in the shaft rises linearly from the middle to the edge.",
        ),
        limitations=(
            "The holes for the pins and keyways raise the stress in shaft and sleeve; the stresses here are nominal.",
            "These couplings are rigid. They need well aligned shafts.",
        ),
        sources=(COUPLING,),
        related=("mechanical/M-7001", "mechanical/M-2401", "mechanical/M-2404"),
        formula=_formula,
    )
)
