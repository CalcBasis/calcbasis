"""mechanical/M-4709 — cycloidal pin gear."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._contact import HERTZ
from ._drive import positive, whole
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-4709"
CYCLOID = Source(
    title="Cycloidal disc in a ring of pins",
    license_status="own_derivation",
    note="Seen from the disc the pin centres run on R·exp(i·τ) − e·exp(i·z_p·τ); the disc is this curve moved inwards by the pin radius. The normal at "
    "each pin goes through the pitch point, so its lever arm on the disc is e·z_c·sin φ/√(1 + K² − 2·K·cos φ). A small turn of the disc presses each pin "
    "in proportion to its lever arm, on one half of the ring only.",
)
STEPS = 360


def _formula(v, ctx):
    pins = whole(CALC_ID, v["pins"], "the number of pins", 4)
    teeth = pins - 1
    big, pin, e = v["pin_circle_diameter"] / 2.0, v["pin_diameter"] / 2.0, v["eccentricity"]
    k = e * pins / big
    if k >= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: with an eccentricity of {e:g} mm the curve makes loops (K = {k:.4g}).",
            hint=f"Stay below {big / pins:.4g} mm; K is mostly 0.5 to 0.8.",
        )
    if 2.0 * pin >= 2.0 * big * math.sin(math.pi / pins):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {pins} pins of {2 * pin:g} mm do not fit on the pin circle.",
            hint=f"They have to be thinner than {2.0 * big * math.sin(math.pi / pins):.4g} mm.",
        )

    def bend(c: float) -> float:  # curvature of the path of the pin centres for c = cos φ; positive where it is convex
        return (1.0 + pins * k * k - k * (1.0 + pins) * c) / (big * (1.0 + k * k - 2.0 * k * c) ** 1.5)

    turn = (2.0 - pins + k * k * (2.0 * pins - 1.0)) / (k * (1.0 + pins))
    sharp = 1.0 / max(bend(c) for c in ((-1.0, turn) if abs(turn) < 1.0 else (-1.0,)))
    if pin >= sharp * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pins undercut the disc.",
            hint=f"The pin diameter has to be below {2.0 * sharp:.4g} mm.",
        )
    out = {
        "ratio": -float(teeth) if v["fixed_part"] == "pins" else float(pins),
        "disc_teeth": float(teeth),
        "short_width": k,
        "disc_tip_diameter": 2.0 * (big + e - pin),
        "disc_root_diameter": 2.0 * (big - e - pin),
        "smallest_disc_radius": sharp - pin,
        "largest_pin_diameter": 2.0 * sharp,
        "pin_gap": 2.0 * big * math.sin(math.pi / pins) - 2.0 * pin,
    }
    if v["output_torque"] is None:
        return out
    # torque of the pins on one disc about its own centre
    discs = whole(CALC_ID, v["discs"], "the number of discs", 1)
    torque = v["output_torque"] * 1e3 / discs * v["load_unevenness"]
    if v["fixed_part"] == "disc":
        torque *= teeth / pins
    if v["disc_width"] is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: disc_width is needed for the pin forces.", hint="Give the width of one disc."
        )
    stiff = v["elastic_modulus"] / (2.0 * (1.0 - v["poisson_ratio"] ** 2))
    force = stress = 0.0
    carrying = 0
    for step in range(STEPS):
        arms = []
        for j in range(pins):
            phi = 2.0 * math.pi * (j + step / STEPS) / pins
            if 1e-12 < phi < math.pi - 1e-12:
                c = math.cos(phi)
                arms.append((e * teeth * math.sin(phi) / math.sqrt(1.0 + k * k - 2.0 * k * c), c))
        share = torque / sum(arm * arm for arm, _ in arms)
        carrying = max(carrying, len(arms))
        for arm, c in arms:
            load = share * arm
            force = max(force, load)
            # disc: the curve moved inwards by the pin radius
            path = bend(c)
            disc = path / (1.0 - path * pin)
            relative = 1.0 / pin + disc
            stress = max(stress, math.sqrt(load * stiff * relative / (math.pi * v["disc_width"])))
    out.update(largest_pin_force=force, contact_pressure=stress, loaded_pins=float(carrying))
    if v["allowable_pressure"] is not None:
        out["pressure_share"] = 100.0 * stress / v["allowable_pressure"]
        if stress > v["allowable_pressure"] * (1.0 + 1e-9):
            ctx.warn("pressure_too_high", "The contact pressure between pin and disc is above the allowable one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cycloidal drive: disc, pins and forces",
        version="1.0.0",
        summary="Ratio, disc size, undercut limit, pin forces and contact pressure of a cycloidal drive whose disc has one tooth less than the ring has pins.",
        keywords=(
            "cycloidal drive",
            "cycloidal gear",
            "cyclo reducer",
            "pin gear",
            "cycloidal disc",
            "RV reducer",
            "摆线针轮",
            "摆线轮",
            "针齿",
            "摆线减速器",
            "短幅系数",
        ),
        inputs=(
            Param("pins", "Number of pins in the ring.", unit="1", symbol="z_p", hard_min=4.0, hard_max=400.0),
            positive("pin_circle_diameter", "Diameter of the circle through the pin centres.", "mm", "D_p"),
            positive("pin_diameter", "Diameter of a pin or of its sleeve.", "mm", "d_p"),
            positive("eccentricity", "Eccentricity of the crank.", "mm", "e"),
            Param(
                "fixed_part",
                "pins: the ring stands and the disc drives the output. disc: the disc does not turn and the ring is the output.",
                kind="choice",
                choices=("pins", "disc"),
                default="pins",
                default_reason="usual design",
            ),
            optional("output_torque", "Output torque, for the pin forces.", "N*m", "T_2"),
            Param(
                "discs",
                "Number of discs.",
                unit="1",
                symbol="n_d",
                default=2.0,
                default_reason="two discs",
                hard_min=1.0,
            ),
            positive(
                "load_unevenness",
                "Load of the most loaded disc over the mean one.",
                None,
                "K_γ",
                default=1.0,
                default_reason="even load; 1.1 to 1.2 for real gears",
            ),
            optional("disc_width", "Width of one disc.", "mm", "b"),
            MODULUS,
            Param(
                "poisson_ratio",
                "Poisson's ratio of disc and pins.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            optional("allowable_pressure", "Allowable contact pressure.", "MPa", "p_zul"),
        ),
        outputs=(
            Output("ratio", "Ratio of input to output speed; minus: the output turns backwards.", "1", "i"),
            Output("disc_teeth", "Number of teeth of the disc.", "1", "z_c"),
            Output("short_width", "Shortening factor of the cycloid.", "1", "K"),
            Output("largest_pin_force", "Largest force on one pin.", "N", "F_max"),
            Output("contact_pressure", "Largest contact pressure between pin and disc.", "MPa", "p_H"),
            Output("pressure_share", "Contact pressure over the allowable one.", "percent", "U"),
            Output("loaded_pins", "Most pins that carry at the same time.", "1", "z_l"),
            Output("disc_tip_diameter", "Tip diameter of the disc.", "mm", "d_ac"),
            Output("disc_root_diameter", "Root diameter of the disc.", "mm", "d_fc"),
            Output("smallest_disc_radius", "Smallest radius of the convex disc flank.", "mm", "ρ_min"),
            Output("largest_pin_diameter", "Pin diameter at which the disc becomes pointed.", "mm", "d_pmax"),
            Output("pin_gap", "Gap between two pins.", "mm", "c_p"),
        ),
        formulas=(
            "z_c = z_p − 1, i = −z_c with fixed pins, i = z_p with a fixed disc, K = 2·e·z_p/D_p",
            "d_ac = D_p + 2·e − d_p, d_fc = D_p − 2·e − d_p",
            "1/ρ = 2·[1 + z_p·K² − K·(1 + z_p)·cos φ]/[D_p·(1 + K² − 2·K·cos φ)^(3/2)]",
            "ρ_min = 1/max(1/ρ) − d_p/2, d_pmax = 2/max(1/ρ), c_p = D_p·sin(π/z_p) − d_p",
            "l_j = e·z_c·sin φ_j/√(1 + K² − 2·K·cos φ_j), 0 < φ_j < π",
            "F_j = T_c·l_j/Σ l_j², T_c = K_γ·T_2/n_d (times z_c/z_p with a fixed disc)",
            "p_H = √{F_j·E·[2/d_p + 1/(ρ − d_p/2)]/[2·π·(1 − ν²)·b]}",
            "F_max, p_H: largest value over all pins and 360 crank positions within one pin pitch",
        ),
        assumptions=(
            "The disc has the exact shape without play, so that half of the pins carry.",
            "The pins and the disc are stiff except at their contact.",
        ),
        limitations=(
            "Real discs are ground with play; fewer pins carry then and the largest force can be much higher.",
            "Output pins, crank bearing and friction are not covered.",
            "The disc has one tooth less than the ring has pins.",
        ),
        sources=(CYCLOID, HERTZ),
        related=("mechanical/M-4701", "mechanical/M-4010", "mechanical/M-4707"),
        formula=_formula,
    )
)
