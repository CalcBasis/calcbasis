"""mechanical/M-4201 — tooth forces of spur and helical gears."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._gear import HELIX, INVOLUTE, MODULE, PRESSURE, TEETH, gear

CALC_ID = "mechanical/M-4201"

STATICS = Source(
    title="Forces on an involute tooth",
    license_status="own_derivation",
    note="The tooth force acts at right angles to the flank, so its direction in the base tangent plane is fixed: "
    "F_bt = 2·T/d_b, axial force F_bt·tan β_b. Its split into circumferential and radial force depends on the working "
    "pressure angle.",
)


def _formula(v, ctx):
    g = gear(CALC_ID, {**v, "profile_shift": 0.0})
    if exactly_one(CALC_ID, v, "torque", "power") == "torque":
        torque = v["torque"]
    elif v["speed"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: power needs a speed.", hint="Give speed as well, or the torque.")
    else:
        torque = 30.0 * 1000.0 * v["power"] / (math.pi * v["speed"])
    torque *= v["application_factor"]
    angle = g.alpha_t if v["working_pressure_angle"] is None else math.radians(v["working_pressure_angle"])
    base = 2000.0 * torque / g.d_b
    axial = base * math.tan(g.beta_b)
    result = {
        "tangential_force": base * math.cos(angle),
        "radial_force": base * math.sin(angle),
        "axial_force": axial,
        "normal_force": base / math.cos(g.beta_b),
        "transverse_force": base,
        "tilting_moment": axial * g.d_b / (2000.0 * math.cos(angle)),
        "torque_result": torque,
        "working_diameter": g.d_b / math.cos(angle),
    }
    if v["speed"] is not None:
        result["pitch_line_speed"] = math.pi * result["working_diameter"] * v["speed"] / 60000.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tooth forces of spur and helical gears",
        version="1.0.0",
        summary=(
            "Tangential, radial and axial force and the force normal to the tooth of a cylindrical gear from torque or power, "
            "ready for the shaft and bearing calculations."
        ),
        keywords=(
            "gear forces",
            "tangential force",
            "radial force on gear",
            "axial force helical gear",
            "separating force",
            "tooth load",
            "bearing load from gear",
            "齿轮受力",
            "圆周力",
            "径向力",
            "轴向力",
            "啮合力",
            "斜齿轮轴向力",
        ),
        inputs=(
            MODULE,
            TEETH,
            HELIX,
            PRESSURE,
            positive("torque", "Torque on this gear. Give this, or power and speed.", "N*m", "T", required=False),
            positive("power", "Power transmitted.", "kW", "P", required=False),
            positive("speed", "Speed of this gear.", "rpm", "n", required=False),
            Param(
                "working_pressure_angle",
                "Transverse working pressure angle, from mechanical/M-4005, for gears with profile shift.",
                unit="deg",
                symbol="α_wt",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "application_factor",
                "Factor for shocks from motor and machine.",
                unit="1",
                symbol="K_A",
                default=1.0,
                default_reason="smooth running",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("tangential_force", "Tangential force on the working pitch circle.", "N", "F_t"),
            Output("radial_force", "Radial force, towards the axis.", "N", "F_r"),
            Output("axial_force", "Axial force.", "N", "F_a"),
            Output("normal_force", "Force normal to the flank.", "N", "F_n"),
            Output("transverse_force", "Resultant of tangential and radial force.", "N", "F_bt"),
            Output("tilting_moment", "Moment of the axial force about the shaft axis.", "N*m", "M_a"),
            Output("torque_result", "Torque on the gear, with the application factor.", "N*m", "T"),
            Output("working_diameter", "Working pitch diameter.", "mm", "d_w"),
            Output("pitch_line_speed", "Pitch line speed.", "m/s", "v"),
        ),
        formulas=(
            "T = K_A·P/ω, ω = 2·π·n/60",
            "F_bt = 2·T/d_b, d_b = z·m_n·cos α_t/cos β",
            "F_t = F_bt·cos α_wt, F_r = F_bt·sin α_wt",
            "F_a = F_bt·tan β_b, sin β_b = sin β·cos α_n",
            "F_n = F_bt/cos β_b",
            "d_w = d_b/cos α_wt, M_a = F_a·d_w/2",
        ),
        assumptions=(
            "Without a working pressure angle the gears run on their reference circles, so α_wt = α_t.",
            "Friction on the flanks is left out; it turns the force by a few degrees.",
        ),
        limitations=(
            "The direction of the axial force follows from hand of helix, direction of rotation and which gear drives.",
            "Internal dynamic loads and uneven load along the teeth are not in the application factor.",
        ),
        sources=(STATICS, INVOLUTE),
        related=("mechanical/M-2001", "mechanical/M-2006", "mechanical/M-3005", "mechanical/M-4005"),
        formula=_formula,
    )
)
