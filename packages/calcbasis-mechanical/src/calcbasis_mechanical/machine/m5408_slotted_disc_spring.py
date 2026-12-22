"""mechanical/M-5408 — slotted disc spring and diaphragm spring."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._cone_ring import POISSON, ROTATION, ConeRing
from ._drive import positive
from ._strength import MODULUS, bisect

CALC_ID = "mechanical/M-5408"
FINGERS = Source(
    title="Cone ring with fingers as cantilever beams",
    license_status="own_derivation",
    note="The closed ring turns as in the plain disc spring. The fingers carry no hoop force; they turn with the ring and bend as beams that are clamped at the root of "
    "the slots and get narrower towards the tip.",
)
STEPS = 200


def _formula(v, ctx):
    t, h, z = v["thickness"], v["cone_height"], v["fingers"]
    wide = (v["outer_diameter"] - v["inner_diameter"]) / 2.0
    ring = ConeRing(CALC_ID, v, t, h / wide if wide > 0.0 else 0.0)
    tip = v["tip_diameter"] / 2.0
    support = ring.outer if v["support_diameter"] is None else v["support_diameter"] / 2.0
    if not tip < ring.inner <= support <= ring.outer * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the diameters do not follow each other: tip, root of the slots, support, outside.",
            hint="Give tip_diameter below inner_diameter, and support_diameter between inner_diameter and outer_diameter.",
        )

    def width(r: float) -> float:
        return 2.0 * math.pi * r - z * v["slot_width"]

    if width(tip) <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the slots leave no finger at the tip diameter.",
            hint="Use fewer or narrower slots.",
        )
    reach, step = ring.inner - tip, (ring.inner - tip) / STEPS
    values = [(k * step) ** 2 / width(tip + k * step) for k in range(STEPS + 1)]
    area = step / 3.0 * (values[0] + values[-1] + sum((4.0 if k % 2 else 2.0) * values[k] for k in range(1, STEPS)))
    soft = 12.0 / (v["elastic_modulus"] * t**3) * area  # deflection of the tips per force
    lever = support - tip

    def travel(phi: float) -> float:
        return phi * lever + soft * ring.moment(phi) / lever

    summit = ring.summit()
    limit = ring.beta
    drop = [k / 400.0 * ring.beta for k in range(401) if lever + soft * ring.rate(k / 400.0 * ring.beta) / lever <= 0.0]
    if drop:
        limit = drop[0]
    s = v["deflection"]
    if s > travel(limit) * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the ring is flat or snaps through at a travel of {travel(limit):.5g} mm at the tips.",
            hint="Use a smaller deflection.",
        )
    phi = bisect(lambda x: travel(x) - s, 0.0, limit) if s < travel(limit) else limit
    force = ring.moment(phi) / lever
    out = {
        "tip_force": force,
        "rate": 1.0 / (lever**2 / ring.rate(phi) + soft) if ring.rate(phi) != 0.0 else 0.0,
        "ring_angle": math.degrees(phi),
        "ring_travel": phi * lever,
        "finger_travel": soft * force,
        "flat_force": ring.moment(ring.beta) / lever,
        "flat_travel": travel(ring.beta),
        "root_stress": 6.0 * force * reach / (t**2 * width(ring.inner)),
        "root_width": width(ring.inner) / z,
        "tip_width": width(tip) / z,
        "stress_1": ring.hoop(phi, ring.inner, 1.0),
        "stress_2": ring.hoop(phi, ring.inner, -1.0),
        "stress_3": ring.hoop(phi, ring.outer, -1.0),
        "stress_4": ring.hoop(phi, ring.outer, 1.0),
        "force_multiplier": lever / wide,
    }
    if summit is not None and summit < ring.beta:
        out["peak_force"] = ring.moment(summit) / lever
        out["peak_travel"] = travel(summit)
        if phi > summit * (1.0 + 1e-9):
            ctx.warn(
                "past_maximum",
                "The force already falls with more travel. That is wanted in a clutch, but the spring needs a stop.",
            )
    if v["yield_strength"] is not None:
        both = math.sqrt(out["stress_1"] ** 2 + out["root_stress"] ** 2 + abs(out["stress_1"]) * out["root_stress"])
        out["root_equivalent"] = both
        out["safety"] = v["yield_strength"] / both
        if both > v["yield_strength"] * (1.0 + 1e-9):
            ctx.warn(
                "root_yields",
                "The stress at the root of the slots is above the yield strength. The spring loses height.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slotted disc spring and diaphragm spring",
        version="1.0.0",
        summary="Force at the finger tips, travel, rate, snap point and stresses of a disc spring with slots from the inside, such as a diaphragm spring of a clutch.",
        keywords=(
            "slotted disc spring",
            "diaphragm spring",
            "clutch diaphragm spring",
            "slotted Belleville",
            "finger spring washer",
            "release fingers",
            "开槽碟簧",
            "膜片弹簧",
            "离合器膜片弹簧",
            "分离指",
        ),
        inputs=(
            positive("outer_diameter", "Outer diameter of the disc.", "mm", "D_e"),
            positive("inner_diameter", "Inner diameter of the closed ring, at the root of the slots.", "mm", "D_i"),
            positive("tip_diameter", "Diameter on which the force presses on the fingers.", "mm", "D_f"),
            positive(
                "support_diameter",
                "Diameter of the other support. Left out, it is the outer edge.",
                "mm",
                "D_s",
                required=False,
            ),
            positive("thickness", "Thickness of the disc.", "mm", "t"),
            positive(
                "cone_height", "Height of the unloaded cone of the closed ring, without the fingers.", "mm", "h_0"
            ),
            Param("fingers", "Number of fingers.", symbol="z", whole=True, required=True, hard_min=3, hard_max=200),
            Param(
                "slot_width",
                "Width of a slot between two fingers.",
                unit="mm",
                symbol="b_s",
                required=True,
                hard_min=0.0,
            ),
            positive("deflection", "Travel of the finger tips against the support.", "mm", "s"),
            MODULUS,
            POISSON,
            positive("yield_strength", "Yield strength of the spring.", "MPa", "R_e", required=False),
        ),
        outputs=(
            Output("tip_force", "Force at the finger tips.", "N", "F"),
            Output("rate", "Rate at this travel.", "N/mm", "R"),
            Output("ring_angle", "Turn of the ring section.", "deg", "φ"),
            Output("ring_travel", "Travel from the turn of the ring.", "mm", "s_r"),
            Output("finger_travel", "Travel from the bending of the fingers.", "mm", "s_f"),
            Output("peak_force", "Largest force before it falls again.", "N", "F_m"),
            Output("peak_travel", "Travel at this force.", "mm", "s_m"),
            Output("flat_force", "Force when the ring is flat.", "N", "F_c"),
            Output("flat_travel", "Travel when the ring is flat.", "mm", "s_c"),
            Output("force_multiplier", "Lever over the width of the closed ring.", "1", "k_l"),
            Output("root_stress", "Bending stress of the fingers at the root of the slots.", "MPa", "σ_f"),
            Output("root_equivalent", "Hoop and bending stress together at the root, upper face.", "MPa", "σ_v"),
            Output("safety", "Yield strength over this stress.", "1", "S"),
            Output("root_width", "Width of a finger at the root.", "mm", "b_r"),
            Output("tip_width", "Width of a finger at the tip.", "mm", "b_t"),
            Output("stress_1", "Hoop stress at the inner edge of the ring, upper face (I).", "MPa", "σ_I"),
            Output("stress_2", "Hoop stress at the inner edge of the ring, lower face (II).", "MPa", "σ_II"),
            Output("stress_3", "Hoop stress at the outer edge, lower face (III).", "MPa", "σ_III"),
            Output("stress_4", "Hoop stress at the outer edge, upper face (IV).", "MPa", "σ_IV"),
        ),
        formulas=(
            "w = (D_e − D_i)/2, β = h_0/w, Λ = ln(D_e/D_i), D_c = 2·w/Λ, A = w·[(D_e + D_i) − 2·D_c]/4",
            "M(φ) = π·E·φ/(1 − ν²)·[2·t·A·(β − φ/2)·(β − φ) + t³·Λ/6]",
            "L = (D_s − D_f)/2, F = M/L, s_r = φ·L, s = s_r + s_f, k_l = L/w",
            "s_f = 12·F/(E·t³)·∫ x²/(2·π·r − z·b_s) dr from D_f/2 to D_i/2, x = r − D_f/2",
            "σ_f = 6·F·(D_i − D_f)/2/[t²·(π·D_i − z·b_s)]",
            "σ_v = √(σ_I² + σ_f² + |σ_I|·σ_f), S = R_e/σ_v",
            "σ_I to σ_IV as for the plain disc spring with D_e, D_i and t",
        ),
        assumptions=(
            "The section of the closed ring turns but does not bend, and the fingers carry no hoop force.",
            "The fingers are clamped at the root of the slots.",
            "At the upper face of the root the ring is pressed in the hoop direction while the fingers pull in the radial direction.",
        ),
        limitations=(
            "The notch at the end of the slots raises the stress further; round holes there help. Check fatigue with tests.",
            "Friction and the wear of the contact edges are not contained.",
            "For fingers on the outside the formulas do not hold.",
        ),
        sources=(ROTATION, FINGERS),
        related=("mechanical/M-5401", "mechanical/M-7112", "mechanical/M-7101"),
        formula=_formula,
    )
)
