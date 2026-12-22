"""mechanical/M-4012 — tooth thickness and space width at any diameter."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._gear import HELIX, INVOLUTE, ISO_53, MODULE, PRESSURE, TEETH, gear, shift

CALC_ID = "mechanical/M-4012"


def _formula(v, ctx):
    g = gear(CALC_ID, v)
    diameter = v["diameter"]
    if diameter < g.d_b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {diameter:.6g} mm lies inside the base circle ({g.d_b:.6g} mm).",
            hint="Give a diameter on the involute, between the base circle and the tip.",
        )
    g = g._replace(s_t=g.s_t - v["thickness_reduction"] / math.cos(g.beta))
    thickness = g.thickness(diameter)
    pitch = math.pi * diameter / g.z
    if not 0.0 < thickness < pitch:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: at {diameter:.6g} mm the "
            + ("flanks of the tooth have already met." if thickness <= 0.0 else "space between the teeth is closed."),
            hint="Give a " + ("smaller" if thickness <= 0.0 else "larger") + " diameter.",
        )
    helix = g.helix_at(diameter)
    return {
        "thickness_transverse": thickness,
        "space_transverse": pitch - thickness,
        "thickness_normal": thickness * math.cos(helix),
        "chord_transverse": diameter * math.sin(thickness / diameter),
        "pressure_angle_at_diameter": math.degrees(math.acos(g.d_b / diameter)),
        "helix_angle_at_diameter": math.degrees(helix),
        "half_angle": math.degrees(thickness / diameter),
        "reference_thickness": g.s_t,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tooth thickness at any diameter",
        version="1.0.0",
        summary=(
            "Tooth thickness and space width of an external spur or helical gear on any circle outside the base circle, in "
            "the transverse and in the normal plane."
        ),
        keywords=(
            "tooth thickness",
            "space width",
            "circular tooth thickness",
            "tooth thickness at diameter",
            "齿厚",
            "任意圆齿厚",
            "齿槽宽",
        ),
        inputs=(
            MODULE,
            TEETH,
            positive("diameter", "Diameter at which the thickness is wanted.", "mm", "d_y"),
            HELIX,
            PRESSURE,
            shift(),
            Param(
                "thickness_reduction",
                "Reduction of the normal tooth thickness on the reference circle for backlash.",
                unit="mm",
                symbol="Δs_n",
                default=0.0,
                default_reason="nominal tooth without backlash",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("thickness_transverse", "Transverse tooth thickness, along the arc.", "mm", "s_yt"),
            Output("space_transverse", "Transverse space width, along the arc.", "mm", "e_yt"),
            Output("thickness_normal", "Normal tooth thickness.", "mm", "s_yn"),
            Output("chord_transverse", "Chord of the tooth in the transverse plane.", "mm", "s_yc"),
            Output("pressure_angle_at_diameter", "Transverse pressure angle at the diameter.", "deg", "α_yt"),
            Output("helix_angle_at_diameter", "Helix angle at the diameter.", "deg", "β_y"),
            Output("half_angle", "Half of the angle that the tooth covers.", "deg", "ψ_y"),
            Output(
                "reference_thickness",
                "Transverse tooth thickness on the reference circle.",
                "mm",
                "s_t",
                intermediate=True,
            ),
        ),
        formulas=(
            "s_t = [m_n·(π/2 + 2·x·tan α_n) − Δs_n]/cos β",
            "cos α_yt = d_b/d_y",
            "s_yt = d_y·(s_t/d + inv α_t − inv α_yt)",
            "e_yt = π·d_y/z − s_yt",
            "s_yn = s_yt·cos β_y, tan β_y = tan β·d_y/d",
        ),
        assumptions=("The diameter lies on the involute, above the root fillet and below the tip.",),
        limitations=(
            "Whether the diameter still belongs to the finished tooth is not checked.",
            "External gears.",
        ),
        sources=(INVOLUTE, ISO_53),
        related=("mechanical/M-4002", "mechanical/M-4003", "mechanical/M-4103"),
        formula=_formula,
    )
)
