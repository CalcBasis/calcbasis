"""mechanical/M-5305 — double torsion spring."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._spring import CURVED_BEAM, ELASTIC, bending_factor, coil, index, wire
from ._strength import optional

CALC_ID = "mechanical/M-5305"
HALVES = Source(
    title="Two torsion springs side by side, joined by a loop",
    license_status="own_derivation",
    note="Each half bends under its own share of the moment. A right-hand and a left-hand coil body with the same number of coils share the load equally, so "
    "the spring is twice as stiff as one half and four times as stiff as one body with all the coils. An arm of the length R bends like a third of its length "
    "in the coil.",
)


def _formula(v, ctx):
    d, big_d, n = v["wire_diameter"], v["coil_diameter"], v["coils_per_side"]
    given = exactly_one(CALC_ID, v, "force", "angle")
    w = index(CALC_ID, ctx, d, big_d)
    arm = v["force_arm"]
    if arm <= big_d / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the force acts inside the coils.",
            hint="force_arm is measured from the middle of the coils and has to be more than half of coil_diameter.",
        )
    length = math.pi * big_d * n + (arm + v["support_arm"]) / 3.0
    half = v["elastic_modulus"] * math.pi * d**4 / 64.0 / length  # N·mm per radian
    stiff = 2.0 * half
    moment = v["force"] * arm if given == "force" else stiff * math.radians(v["angle"])
    turn = moment / stiff
    stress = 32.0 * moment / 2.0 / (math.pi * d**3)
    factor = bending_factor(big_d / 2.0, d)
    out = {
        "angular_rate": math.radians(stiff) / 1e3,
        "total_moment": moment / 1e3,
        "twist_angle": math.degrees(turn),
        "spring_force": moment / arm,
        "bending_stress": stress,
        "corrected_stress": stress * factor,
        "wound_diameter": big_d * n / (n + turn / (2.0 * math.pi)) - d,
        "body_length": 2.0 * d * (n + 1.0 + turn / (2.0 * math.pi)),
        "energy": moment * turn / 2e3,
        "spring_index": w,
    }
    if v["mandrel_diameter"] is not None:
        out["mandrel_clearance"] = out["wound_diameter"] - v["mandrel_diameter"]
        if out["mandrel_clearance"] < 0.0:
            ctx.warn("jams_on_mandrel", "The coils close on the mandrel before this angle is reached.")
    if v["allowable_stress"] is not None:
        out["utilization"] = 100.0 * stress / v["allowable_stress"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "stress_too_high",
                f"The bending stress of {stress:.4g} MPa is above the allowable {v['allowable_stress']:g} MPa.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Double torsion spring",
        version="1.0.0",
        summary="Moment, force, angle, stress and inside diameter of a torsion spring with two coil bodies that are joined by a loop.",
        keywords=(
            "double torsion spring",
            "double bodied torsion spring",
            "torsion spring with two coils",
            "clip spring",
            "双扭弹簧",
            "双扭簧",
            "双体扭转弹簧",
            "对称扭簧",
            "扭簧扭矩",
        ),
        inputs=(
            wire(),
            coil(),
            positive("coils_per_side", "Active coils of each of the two bodies.", None, "n"),
            positive("force_arm", "Distance from the middle of the coils to the force.", "mm", "R"),
            Param(
                "support_arm",
                "Distance from the middle of the coils to the support at the other end. Zero if the wire is held firmly at the coil.",
                unit="mm",
                symbol="R_s",
                default=0.0,
                default_reason="other end held firmly",
                hard_min=0.0,
            ),
            ELASTIC,
            optional("force", "Force of the whole spring at force_arm.", "N", "F_g"),
            optional("angle", "Angle by which the spring is wound up.", "deg", "φ_g"),
            optional("mandrel_diameter", "Diameter of the pin inside the coils.", "mm", "D_d"),
            optional("allowable_stress", "Allowable bending stress without the curvature factor.", "MPa", "σ_zul"),
        ),
        outputs=(
            Output("total_moment", "Moment of the whole spring.", "N*m", "M"),
            Output("spring_force", "Force at the arm.", "N", "F"),
            Output("twist_angle", "Angle.", "deg", "φ"),
            Output("angular_rate", "Rate of the whole spring per degree.", "N*m/deg", "c"),
            Output("bending_stress", "Bending stress in the wire.", "MPa", "σ"),
            Output(
                "corrected_stress", "Bending stress at the inside of the coil, with the curvature factor.", "MPa", "σ_q"
            ),
            Output("utilization", "Stress over allowable stress.", "percent", "U"),
            Output("wound_diameter", "Inside diameter of the coils at this angle.", "mm", "D_i"),
            Output("mandrel_clearance", "Clearance to the pin, on the diameter.", "mm", "s"),
            Output(
                "body_length", "Length of both bodies with touching coils at this angle, without the loop.", "mm", "L_K"
            ),
            Output("energy", "Stored energy.", "J", "W"),
            Output("spring_index", "Spring index.", "1", "w"),
        ),
        formulas=(
            "l = π·D·n + (R + R_s)/3, c = 2·E·π·d⁴/(64·l)",
            "M = F·R = c·φ, W = M·φ/2",
            "σ = 32·(M/2)/(π·d³), σ_q = q·σ, w = D/d",
            "D_i = D·n/(n + φ/360°) − d, L_K = 2·d·(n + 1 + φ/360°)",
        ),
        assumptions=(
            "Both bodies are alike and the load closes the coils.",
            "The loop between the bodies is stiff and the force acts in its middle.",
        ),
        limitations=(
            "Friction on the pin and between the coils is not included.",
            "The bends at the loop and the arms are stressed more; check them with the same factor and their own radius.",
        ),
        sources=(HALVES, CURVED_BEAM),
        related=("mechanical/M-5301", "mechanical/M-5302"),
        formula=_formula,
    )
)
