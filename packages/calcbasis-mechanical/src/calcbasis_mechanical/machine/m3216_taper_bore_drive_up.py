"""mechanical/M-3216 — how far a bearing with a taper bore is driven up."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._bearing_fit import LAME, inner_ring
from ._drive import exactly_one, positive
from ._press_fit import friction
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-3216"
WEDGE = Source(
    title="Ring pushed up a slender cone",
    license_status="own_derivation",
    note="On a taper of 1:x the bore widens by s/x when the ring moves by s. The seat pressure makes a friction force μ·π·d·B·p and an axial part "
    "π·d·B·p/(2·x) that pushes the ring back.",
)


def _formula(v, ctx):
    d, race, bore, x = v["seat_diameter"], v["inner_race"], v["shaft_bore"], v["taper"]
    if not bore < d < race:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the diameters do not rise from the shaft bore over the seat to the race.",
            hint="shaft_bore < seat_diameter < inner_race.",
        )
    e = v["elastic_modulus"]
    per_fit, grow, hoop = inner_ring(d, race, bore, e)
    if exactly_one(CALC_ID, v, "clearance_reduction", "drive_up") == "clearance_reduction":
        loss = v["clearance_reduction"]
        fit = loss / grow
        travel = (fit + v["settling"]) * 1e-3 * x
    else:
        travel = v["drive_up"]
        fit = travel / x * 1e3 - v["settling"]
        if fit <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: this drive-up only smooths the surfaces.",
                hint="Raise drive_up or lower settling.",
            )
        loss = fit * grow
    pressure = per_fit * fit * 1e-3
    out = {
        "axial_travel": travel,
        "clearance_loss": loss,
        "interference": fit,
        "fit_pressure": pressure,
        "hoop_stress": pressure * hoop,
        "loss_share": 100.0 * grow,
    }
    if v["ring_width"] is not None:
        if v["friction"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the friction coefficient is needed for the force.",
                hint="Give friction, or leave out ring_width.",
            )
        area = math.pi * d * v["ring_width"]
        out["push_on_force"] = pressure * area * (v["friction"] + 1.0 / (2.0 * x)) / 1e3
        out["release_force"] = pressure * area * (v["friction"] - 1.0 / (2.0 * x)) / 1e3
        if out["release_force"] < 0.0:
            ctx.warn(
                "slides_back", "The ring slides back by itself. Keep the nut or the pump tight until the oil has gone."
            )
    if v["nut_pitch"] is not None:
        out["nut_angle"] = 360.0 * travel / v["nut_pitch"]
    if v["clearance"] is not None:
        out["clearance_left"] = v["clearance"] - loss
        if out["clearance_left"] <= 0.0:
            ctx.warn("no_clearance", "The whole clearance is used up. Drive the ring up less.")
    if v["allowable_stress"] is not None and out["hoop_stress"] > v["allowable_stress"]:
        ctx.warn("stress_too_high", "The ring is stretched too much and may crack.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bearing with a taper bore: drive-up, clearance and force",
        version="1.0.0",
        summary="Axial travel that takes a given clearance out of a bearing with a taper bore, or the clearance lost at a given travel, with the turn "
        "of the lock nut, the seat pressure, the ring stress and the push-on force.",
        keywords=(
            "taper bore bearing mounting",
            "axial drive-up",
            "clearance reduction spherical roller bearing",
            "adapter sleeve lock nut angle",
            "1:12 taper bearing",
            "hydraulic nut",
            "锥孔轴承安装",
            "轴向推进量",
            "调心滚子轴承游隙减小量",
            "紧定套",
            "锁紧螺母转角",
            "液压螺母",
        ),
        inputs=(
            positive("seat_diameter", "Mean diameter of the taper bore.", "mm", "d"),
            positive("inner_race", "Mean diameter of the inner ring at the race side.", "mm", "F"),
            Param(
                "taper",
                "Taper of the bore as 1 to x: 12 for most bearings, 30 for wide ones.",
                symbol="x",
                default=12.0,
                default_reason="usual taper of bearing bores",
                hard_min=5.0,
                hard_max=100.0,
            ),
            optional("clearance_reduction", "Radial clearance that the mounting shall take away.", "um", "Δ G"),
            optional("drive_up", "Axial travel from the first firm contact.", "mm", "s_a"),
            Param(
                "settling",
                "Part of the interference that only smooths the surfaces.",
                unit="um",
                symbol="δ_s",
                default=0.0,
                default_reason="ground and oiled seat",
                hard_min=0.0,
            ),
            Param(
                "shaft_bore",
                "Bore of a hollow shaft.",
                unit="mm",
                symbol="d_h",
                default=0.0,
                default_reason="solid shaft",
                hard_min=0.0,
            ),
            optional("clearance", "Radial clearance before mounting.", "um", "G_r"),
            optional("ring_width", "Width of the inner ring on its seat.", "mm", "B"),
            friction("friction", "Friction coefficient on the seat.", "μ"),
            optional("nut_pitch", "Thread pitch of the lock nut.", "mm", "P"),
            MODULUS,
            optional("allowable_stress", "Allowable hoop stress of the ring, from the bearing maker.", "MPa", "σ_zul"),
        ),
        outputs=(
            Output("axial_travel", "Axial travel from the first firm contact.", "mm", "s"),
            Output("clearance_loss", "Radial clearance taken away.", "um", "G_v"),
            Output("clearance_left", "Radial clearance after mounting.", "um", "G_1"),
            Output("nut_angle", "Turn of the lock nut for this travel.", "deg", "φ"),
            Output("push_on_force", "Axial force at the end of the travel.", "kN", "F_a"),
            Output("release_force", "Axial force to pull the ring off; below zero it slides back.", "kN", "F_l"),
            Output("interference", "Interference that works.", "um", "δ"),
            Output("fit_pressure", "Pressure on the seat.", "MPa", "p"),
            Output("hoop_stress", "Largest hoop stress in the ring.", "MPa", "σ_t"),
            Output("loss_share", "Clearance lost per interference.", "percent", "λ"),
        ),
        formulas=(
            "K_i = (F² + d²)/(F² − d²), K_s = (d² + d_h²)/(d² − d_h²)",
            "λ = 2·d·F/[(F² − d²)·(K_i + K_s)], δ = G_v/λ",
            "s = x·(δ + δ_s), φ = 360°·s/P, G_1 = G_r − G_v",
            "p = δ·E/[d·(K_i + K_s)], σ_t = p·K_i",
            "F_a = p·π·d·B·[μ + 1/(2·x)], F_l = p·π·d·B·[μ − 1/(2·x)]",
        ),
        assumptions=(
            "Ring and shaft are steel; the race side is a plain cylinder of its mean diameter.",
            "A sleeve between ring and shaft follows both without a stiffness of its own.",
        ),
        limitations=(
            "Measure the clearance while mounting; the table of the bearing maker decides.",
            "On an adapter sleeve the travel also closes the gap between sleeve and shaft.",
        ),
        sources=(LAME, WEDGE),
        related=("mechanical/M-3010", "mechanical/M-3212", "mechanical/M-2413", "mechanical/M-1018"),
        formula=_formula,
    )
)
