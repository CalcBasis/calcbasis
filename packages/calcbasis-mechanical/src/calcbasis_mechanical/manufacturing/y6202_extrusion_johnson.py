"""mechanical/Y-6202 — extrusion force by Johnson's equation with a shape factor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BASRA_EXTRUSION, mean_flow_stress, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-6202"


def _formula(v, ctx):
    diameter = v["billet_diameter"]
    area = math.pi / 4.0 * diameter**2
    ratio = area / v["extruded_area"]
    if ratio <= 1.0:
        raise scope_error(CALC_ID, "the bar is not thinner than the billet.", "Check diameter and section.")
    if v["method"] == "direct":
        need(CALC_ID, v, ("billet_length",), "direct extrusion")
    else:
        reject_unused(CALC_ID, v, ("billet_length",), "indirect extrusion")
    shape = 1.0
    if v["perimeter"] is not None:
        around = v["perimeter"] / (2.0 * math.sqrt(math.pi * v["extruded_area"]))
        if around < 1.0 - 1e-6:
            raise scope_error(CALC_ID, "no section of this area has so short a perimeter.", "Check area and perimeter.")
        if around > 6.0:
            raise scope_error(
                CALC_ID, "the shape factor only holds up to a perimeter ratio of 6.", "Use measured data."
            )
        shape = 0.98 + 0.02 * max(around, 1.0) ** 2.25
    strain = math.log(ratio)
    stress = mean_flow_stress(v["strength_coefficient"], v["hardening_exponent"], strain)
    extrusion = v["constant_a"] + v["constant_b"] * strain
    end = shape * stress * extrusion
    pressure = end + shape * stress * 2.0 * (v["billet_length"] or 0.0) / diameter
    out = {
        "extrusion_ratio": ratio,
        "extrusion_strain": extrusion,
        "mean_flow_stress": stress,
        "shape_factor": shape,
        "ram_pressure": pressure,
        "end_pressure": end,
        "force": pressure * area / 1000.0,
    }
    if v["ram_speed"] is not None:
        out["power"] = out["force"] * v["ram_speed"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Extrusion force by Johnson's equation with a shape factor",
        version="1.0.0",
        summary="Ram pressure, force and power for direct or indirect extrusion of round bars and profiles from the empirical extrusion strain, with the factor for the shape of the section.",
        keywords=(
            "Johnson equation",
            "extrusion force",
            "die shape factor",
            "ram pressure",
            "挤压力",
            "型材挤压",
            "形状系数",
            "挤压机吨位",
        ),
        inputs=(
            Param(
                "billet_diameter",
                "Diameter of the billet in the container.",
                unit="mm",
                symbol="D_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "extruded_area",
                "Section of the extruded bar or profile.",
                unit="mm**2",
                symbol="A_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "perimeter",
                "Perimeter of the extruded profile; leave out for a round bar.",
                unit="mm",
                symbol="C_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength_coefficient",
                "Strength coefficient of the flow curve K·εⁿ; with n = 0 simply the flow stress.",
                unit="MPa",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hardening_exponent",
                "Hardening exponent of the flow curve K·εⁿ.",
                symbol="n",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "constant_a",
                "Constant a of Johnson's equation.",
                symbol="a",
                required=False,
                default=0.8,
                default_reason="usual value",
                hard_min=0.0,
                hard_max=3.0,
            ),
            Param(
                "constant_b",
                "Constant b, 1.2 to 1.5, larger for flatter dies.",
                symbol="b",
                required=False,
                default=1.5,
                default_reason="flat die, upper end",
                hard_max=3.0,
                hard_min=1.0,
            ),
            Param(
                "method",
                "Direct extrusion pushes the billet through the container, indirect pushes the die into it.",
                kind="choice",
                choices=("direct", "indirect"),
            ),
            Param(
                "billet_length",
                "Length of the billet still in the container.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "ram_speed",
                "Speed of the ram.",
                unit="mm/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("extrusion_ratio", "Extrusion ratio.", "1", "R_e"),
            Output("extrusion_strain", "Extrusion strain after Johnson.", "1", "ε_x"),
            Output("mean_flow_stress", "Mean flow stress.", "MPa", "σ_m"),
            Output("shape_factor", "Factor for the shape of the section.", "1", "k_x"),
            Output("ram_pressure", "Pressure at the ram.", "MPa", "p"),
            Output("end_pressure", "Pressure at the end of the stroke, without billet friction.", "MPa", "p_e"),
            Output("force", "Force of the ram.", "kN", "F"),
            Output("power", "Power of the ram.", "kW", "P"),
        ),
        formulas=(
            "p = k_x·σ_m·(ε_x + 2·L/D_0)",
            "ε_x = a + b·ln R_e, σ_m = K·(ln R_e)ⁿ/(1 + n)",
            "k_x = 0.98 + 0.02·(C_x/C_c)^2.25, C_c = 2·√(π·A_1)",
            "F = p·π·D_0²/4, P = F·v",
        ),
        assumptions=(
            "The billet sticks to the container in direct extrusion, with a shear strength of half the flow stress.",
            "The metal is soft at the start.",
        ),
        limitations=(
            "The constants a and b are empirical and depend on die angle and lubrication.",
            "For hot extrusion enter the flow stress at the strain rate and temperature as K, with n = 0.",
            "A pressure above about 1500 MPa is out of reach of usual tools, even if the formula gives it.",
        ),
        sources=(BASRA_EXTRUSION,),
        related=(
            "mechanical/Y-6201",
            "mechanical/Y-6206",
            "mechanical/Y-5404",
        ),
        formula=_formula,
    )
)
