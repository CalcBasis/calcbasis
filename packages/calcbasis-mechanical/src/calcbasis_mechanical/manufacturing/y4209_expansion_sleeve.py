"""mechanical/Y-4209 — hydraulic expansion clamping."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SLEEVE, scope_error

CALC_ID = "mechanical/Y-4209"


def _formula(v, ctx):
    size, wall = v["clamping_diameter"], v["wall_thickness"]
    if wall > size / 10.0:
        raise scope_error(CALC_ID, "the sleeve is too thick for the formula of a thin ring.", "Use a wall below d/10.")
    stiff = 1000.0 * v["elastic_modulus"]
    closing = 2.0 * stiff * wall * v["clearance"] / size**2
    stress = stiff * v["clearance"] / size
    contact = v["oil_pressure"] - closing
    if contact <= 0.0:
        raise scope_error(CALC_ID, "the pressure does not close the clearance.", "Raise the pressure or fit closer.")
    grip = v["friction"] * math.pi * size * v["clamping_length"]  # force per contact pressure
    out = {
        "closing_pressure": closing,
        "contact_pressure": contact,
        "torque": grip * contact * size / 2000.0,
        "axial_force": grip * contact / 1000.0,
        "sleeve_stress": stress,
    }
    if v["wanted_torque"] is not None:
        out["pressure_for_torque"] = closing + 2000.0 * v["wanted_torque"] / (grip * size)
        if out["torque"] < v["wanted_torque"]:
            ctx.warn("may_slip", "The clamping slips below the torque wanted: raise the pressure.")
    if v["yield_strength"] is not None:
        out["stress_use"] = 100.0 * stress / v["yield_strength"]
        if stress > v["yield_strength"]:
            ctx.warn("sleeve_yields", "The sleeve is stretched beyond its yield strength before it touches.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic expansion clamping",
        version="1.0.0",
        summary="Oil pressure that closes the clearance of a thin clamping sleeve, the contact pressure and torque that are left, the stress in the sleeve, and the pressure needed for a torque.",
        keywords=(
            "hydraulic expansion",
            "expansion sleeve",
            "hydraulic chuck",
            "expansion arbor",
            "clamping torque",
            "液胀夹具",
            "液性塑料",
            "薄壁套筒",
            "胀套",
            "夹紧力矩",
        ),
        inputs=(
            Param(
                "clamping_diameter",
                "Diameter that clamps.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness", "Wall of the sleeve.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "clamping_length", "Length that clamps.", unit="mm", symbol="l", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("clearance", "Largest clearance on the diameter to the part.", unit="mm", symbol="X", hard_min=0.0),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the sleeve.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction",
                "Friction coefficient on the part.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("oil_pressure", "Oil pressure.", unit="MPa", symbol="p", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "wanted_torque",
                "Torque to hold, with its safety.",
                unit="N*m",
                symbol="M_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength of the sleeve.",
                unit="MPa",
                symbol="R_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("closing_pressure", "Pressure that closes the clearance.", "MPa", "p_0"),
            Output("contact_pressure", "Pressure on the part.", "MPa", "p_k"),
            Output("torque", "Torque that slips.", "N*m", "M"),
            Output("axial_force", "Axial force that slips.", "kN", "F_a"),
            Output("sleeve_stress", "Hoop stress of the sleeve once it touches.", "MPa", "σ_t"),
            Output("pressure_for_torque", "Oil pressure for the torque wanted.", "MPa", "p_w"),
            Output("stress_use", "Hoop stress over yield strength.", "percent", "u"),
        ),
        formulas=(
            "p_0 = 2·E·s·X/d²",
            "p_k = p − p_0",
            "M = μ·p_k·π·d²·l/2, F_a = μ·p_k·π·d·l",
            "σ_t = E·X/d",
        ),
        assumptions=(
            "The sleeve is thin, free at its ends, and pressed by oil over the clamping length; the part is rigid.",
        ),
        limitations=(
            "The thick ends of a real sleeve hold it back, so short sleeves need more pressure.",
            "Thin-walled parts are deformed by the pressure on them.",
        ),
        sources=(SLEEVE,),
        related=(
            "mechanical/Y-4103",
            "mechanical/Y-4201",
        ),
        formula=_formula,
    )
)
