"""mechanical/R-7203 — Principal stresses of a prestressed beam (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    CONCRETE_GRADE,
    SCOPE,
    cube,
    gb50010,
)
from ._prestress import release_strength, signed

CALC_ID = "mechanical/R-7203"


def _formula(v, ctx):
    width, inertia = v["web_width"], v["inertia"]
    along = -v["prestress"] + v["moment"] * 1e6 * v["fibre_distance"] / inertia
    up = 0.0
    if v["bent_tendon_area"] > 0.0:
        if v["bent_tendon_stress"] is None or v["bent_tendon_angle"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: bent tendons need bent_tendon_stress and bent_tendon_angle.",
                hint="The slope of the tendon at this section counts.",
            )
        up = v["bent_tendon_stress"] * v["bent_tendon_area"] * math.sin(math.radians(v["bent_tendon_angle"]))
    shear = v["shear"] * 1e3 - up
    tau = shear * v["first_moment"] / (inertia * width)
    across = -v["vertical_pressure"]
    middle, radius = (along + across) / 2.0, math.hypot((along - across) / 2.0, tau)
    pull, push = middle + radius, -(middle - radius)
    ck, tk = release_strength(cube(v["concrete"]), CALC_ID)
    limit = (0.85 if v["crack_class"] == "one" else 0.95) * tk
    if pull > limit * (1.0 + 1e-9):
        ctx.warn(
            "inclined_crack",
            "The principal tension is above the limit. Use a wider web, bent tendons or vertical prestress.",
        )
    if push > 0.6 * ck * (1.0 + 1e-9):
        ctx.warn("web_crushing", "The principal compression is above 0.60·f_ck.")
    result = {
        "principal_tension": pull,
        "tension_limit": limit,
        "tension_utilization": 100.0 * max(pull, 0.0) / limit,
        "principal_compression": push,
        "compression_limit": 0.6 * ck,
        "compression_utilization": 100.0 * max(push, 0.0) / (0.6 * ck),
        "normal_stress": along,
        "shear_stress": tau,
        "tendon_shear": up / 1e3,
    }
    if radius > 0.0:
        result["crack_angle"] = abs(math.degrees(math.atan2(2.0 * tau, across - along))) / 2.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Principal stresses of a prestressed beam (GB/T 50010)",
        version="1.0.0",
        summary="Principal tension and compression of the concrete in the web of a prestressed beam, and the check against inclined cracks, to GB/T 50010, 7.1.6 and 7.1.7.",
        keywords=(
            "principal stress",
            "inclined crack",
            "prestressed beam",
            "web",
            "shear stress",
            "GB/T 50010",
            "主拉应力",
            "主压应力",
            "斜截面抗裂",
            "预应力混凝土梁",
            "剪应力",
        ),
        inputs=(
            Param(
                "crack_class",
                "Class of crack control. one: no tension at all. two: tension up to f_tk.",
                kind="choice",
                choices=("one", "two"),
            ),
            CONCRETE_GRADE,
            signed(
                "prestress",
                "Compression from the prestress at this fibre after all losses (mechanical/R-7201), negative for tension.",
                "MPa",
                "σ_pc",
            ),
            not_negative("moment", "Moment under the characteristic loads.", "kN*m", "M_k"),
            not_negative("shear", "Shear force under the characteristic loads at the same section.", "kN", "V_k"),
            signed(
                "fibre_distance",
                "From the centroid of the transformed section to the fibre, positive toward the edge that the moment pulls.",
                "mm",
                "y_0",
                0.0,
                "at the centroid",
            ),
            positive("inertia", "Second moment of area of the transformed section.", "mm**4", "I_0"),
            positive("first_moment", "First moment of the area above this fibre about the centroid.", "mm**3", "S_0"),
            positive("web_width", "Width of the section at this fibre, without ducts that are not grouted.", "mm", "b"),
            zero("bent_tendon_area", "Area of the bent tendons at this section.", "mm**2", "A_pb", "straight tendons"),
            positive("bent_tendon_stress", "Their stress after all losses.", "MPa", "σ_pe", False),
            positive("bent_tendon_angle", "Their slope at this section.", "deg", "α_p", False),
            zero(
                "vertical_pressure",
                "Vertical compression from a point load or a crane wheel near this section (7.1.8).",
                "MPa",
                "σ_y",
                "no point load near",
            ),
        ),
        outputs=(
            Output(
                "principal_tension",
                "Principal tension, negative if the point is pressed in all directions.",
                "MPa",
                "σ_tp",
            ),
            Output("tension_limit", "Its limit.", "MPa", "σ_t"),
            Output("tension_utilization", "Tension over the limit.", "percent", "η_t"),
            Output("principal_compression", "Principal compression, as a positive number.", "MPa", "σ_cp"),
            Output("compression_limit", "Its limit.", "MPa", "σ_c"),
            Output("compression_utilization", "Compression over the limit.", "percent", "η_c"),
            Output("normal_stress", "Stress along the beam, tension positive.", "MPa", "σ_x"),
            Output("shear_stress", "Shear stress.", "MPa", "τ"),
            Output("tendon_shear", "Shear force that the bent tendons take.", "kN", "V_p"),
            Output("crack_angle", "Angle between a crack and the axis of the beam.", "deg", "θ"),
        ),
        formulas=(
            "σ_x = -σ_pc + M_k·y_0/I_0",
            "τ = (V_k - V_p)·S_0/(I_0·b), V_p = σ_pe·A_pb·sin α_p",
            "σ_tp = (σ_x - σ_y)/2 + √(((σ_x + σ_y)/2)² + τ²)",
            "σ_cp = -(σ_x - σ_y)/2 + √(((σ_x + σ_y)/2)² + τ²)",
            "σ_t = 0.85·f_tk (class one), 0.95·f_tk (class two); σ_c = 0.60·f_ck",
            "tan 2θ = 2·τ/(-σ_x - σ_y)",
        ),
        assumptions=("The section is not cracked, and the stresses are elastic.",),
        limitations=(
            SCOPE,
            "Check at least the centroid and the places where the web meets a flange (7.1.6), at the worst sections of the span.",
            "Torsion and the secondary shear of continuous beams are left out. Add them to the shear force or the stress.",
            "7.1.8 tells how the pressure under a point load spreads. Enter that value as vertical_pressure.",
        ),
        sources=(
            gb50010("7.1.6, 7.1.7", "Principal stresses and their limits."),
            gb50010("4.1.3", "Characteristic strengths."),
        ),
        related=(
            "mechanical/R-7201",
            "mechanical/R-7202",
            "mechanical/R-7103",
        ),
        formula=_formula,
    )
)
