"""mechanical/Q-6203 — bending stress of a centrifugal fan blade."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BLADE_LOAD, G, scope_error

CALC_ID = "mechanical/Q-6203"


def _formula(v, ctx):
    width, thick, radius = v["width"] / 1000.0, v["thickness"] / 1000.0, v["radius"] / 1000.0
    if thick > 0.2 * width:
        raise scope_error(
            CALC_ID, "the blade is thicker than a fifth of its width.", "Beam bending does not hold for it."
        )
    if radius * math.pi * v["speed"] / 30.0 > 1000.0:
        raise scope_error(CALC_ID, "the blade would move at more than 1000 m/s.", "Check radius and speed.")
    pull = (math.pi * v["speed"] / 30.0) ** 2 * radius  # m/s²
    own = v["density"] * thick * pull * math.cos(math.radians(v["blade_angle"]))
    if v["blade_angle"] >= 90.0:
        own = 0.0
    load = own + v["air_pressure"]
    # largest moment over q·b²: 1/8 in the middle or 1/12 at the ends; deflection over q·b⁴/(384·E·I)
    moment, bow = (1.0 / 12.0, 1.0) if v["fixation"] == "clamped" else (1.0 / 8.0, 5.0)
    bending = 6.0 * moment * (width / thick) ** 2 / 1e6  # MPa per Pa
    stiffness = v["elastic_modulus"] * 1e9 * thick**3 / 12.0
    out = {
        "stress": bending * load,
        "deflection": 1000.0 * load * width**4 * bow / 384.0 / stiffness,
        "centrifugal_acceleration": pull / G,
        "load": load / 1000.0,
        "blade_force": v["density"] * thick * width * v["chord"] / 1000.0 * pull / 1000.0,
    }
    if out["deflection"] > v["thickness"]:
        ctx.warn("large_deflection", "The blade bends by more than its thickness: the linear theory no longer holds.")
    if v["chord"] < v["width"]:
        ctx.warn("short_blade", "The blade is shorter than wide: it bends as a strip only if its long edges are free.")
    if v["allowed_stress"] is not None:
        out["use"] = out["stress"] / v["allowed_stress"]
        room = v["allowed_stress"] / bending - v["air_pressure"]
        if own > 0.0 and room > 0.0:
            out["allowed_speed"] = v["speed"] * math.sqrt(room / own)
        if out["use"] > 1.0:
            ctx.warn("overstressed", "The blade is overstressed: use a thicker or narrower blade, or a middle plate.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending stress of a centrifugal fan blade",
        version="1.0.0",
        summary="Bending stress and deflection of a flat blade of a centrifugal fan between its back plate and shroud under its own centrifugal force and the air load, with the utilisation and the speed that the blade allows.",
        keywords=(
            "fan blade stress",
            "centrifugal fan wheel",
            "maximum safe speed",
            "blade bending",
            "风机叶片应力",
            "离心弯曲",
            "许用转速",
            "叶轮强度",
            "超速",
        ),
        inputs=(
            Param(
                "radius",
                "Radius of the middle of the blade.",
                unit="mm",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "width",
                "Width of the blade between back plate and shroud.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the blade.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "chord",
                "Length of the blade along the flow.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "blade_angle",
                "Angle between blade and circumference at this radius; 90° is radial.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "fixation",
                "hinged for ends that can turn, clamped for a blade welded all round into stiff plates.",
                kind="choice",
                choices=("hinged", "clamped"),
                required=False,
                default="hinged",
                default_reason="on the safe side",
            ),
            Param(
                "air_pressure",
                "Mean pressure difference over the blade, added on the safe side.",
                unit="Pa",
                symbol="Δp_b",
                required=False,
                default=0.0,
                default_reason="small beside the centrifugal load",
                hard_min=0.0,
            ),
            Param(
                "density",
                "Density of the blade material.",
                unit="kg/m**3",
                symbol="ρ_m",
                required=False,
                default=7850.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_stress",
                "Stress allowed in the blade.",
                unit="MPa",
                symbol="σ_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("stress", "Bending stress.", "MPa", "σ_b"),
            Output("use", "Stress over the allowed one.", "1", "y"),
            Output("allowed_speed", "Speed at which the allowed stress is reached.", "rpm", "N_z"),
            Output("deflection", "Deflection in the middle of the blade.", "mm", "f"),
            Output(
                "centrifugal_acceleration", "Acceleration at the middle of the blade over that of gravity.", "1", "a_g"
            ),
            Output("load", "Load of the blade per area, square to its surface.", "kPa", "q"),
            Output("blade_force", "Centrifugal force of one blade.", "kN", "F"),
        ),
        formulas=(
            "q = ρ_m·t·ω²·r·cos β + Δp_b",
            "σ_b = 3·q·b²/(4·t²) hinged, q·b²/(2·t²) clamped",
            "f = 5·q·b⁴/(32·E·t³) hinged, q·b⁴/(32·E·t³) clamped",
        ),
        assumptions=(
            "The blade is a flat strip that spans the width of the wheel.",
            "The centrifugal load is even over the blade and equal to that at its middle.",
            "The back plate and the shroud do not give way.",
        ),
        limitations=(
            "Back plate and shroud carry the blades and their own load: check them with mechanical/M-7311 or a finite element model.",
            "Welds at the ends of the blade carry the peak of the moment and fail by fatigue after many starts.",
            "Hot gas lowers the strength, and dust wears the blade thin.",
        ),
        sources=(BLADE_LOAD,),
        related=(
            "mechanical/M-7311",
            "mechanical/Q-6205",
            "mechanical/Q-3206",
        ),
        formula=_formula,
    )
)
