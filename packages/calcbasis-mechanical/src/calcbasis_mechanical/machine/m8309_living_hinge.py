"""mechanical/M-8309 — living hinge moulded in plastic."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-8309"
BAND = Source(
    title="Thin band bent evenly around an angle",
    license_status="own_derivation",
    note="A web of the length l that is bent by θ lies on a circle of the radius l/θ at mid-thickness. Its faces are strained by t·θ/(2·l). While it is "
    "elastic it needs the moment E·I·θ/l; once it yields through the whole thickness, R_e·b·t²/4.",
)


def _formula(v, ctx):
    thick, turn = v["web_thickness"], math.radians(v["fold_angle"])
    limit = None if v["allowable_strain"] is None else v["allowable_strain"] / 100.0
    if v["web_length"] is None:
        if limit is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: neither the length of the web nor an allowable strain is given.",
                hint="Give web_length to get the strain, or allowable_strain to get the length.",
            )
        length = thick * turn / (2.0 * limit)
    else:
        length = v["web_length"]
    radius = length / turn
    strain = thick / (2.0 * radius)
    out = {
        "strain": 100.0 * strain,
        "web_length_used": length,
        "bend_radius": radius,
        "inner_gap": 2.0 * (radius - thick / 2.0)
        if v["fold_angle"] >= 180.0
        else 2.0 * (radius - thick / 2.0) * math.sin(turn / 2.0),
    }
    if limit is not None:
        out["shortest_web"] = thick * turn / (2.0 * limit)
        out["thickest_web"] = 2.0 * limit * length / turn
        if strain > limit * (1.0 + 1e-9):
            ctx.warn("strain_too_high", "The web is strained too much. Make it longer or thinner.")
    if radius < thick / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the web is too short to be bent this far; its inner face would be folded into itself.",
            hint=f"Make it longer than {thick * turn / 2.0:.3g} mm.",
        )
    if v["hinge_width"] is not None and v["elastic_modulus"] is not None:
        width = v["hinge_width"]
        elastic = v["elastic_modulus"] * width * thick**3 / 12.0 / radius
        moment = elastic
        if v["yield_strength"] is not None:
            edge = v["yield_strength"] / v["elastic_modulus"]
            out["elastic_angle"] = min(math.degrees(2.0 * edge * length / thick), v["fold_angle"])
            if strain > edge:
                moment = v["yield_strength"] * width * thick**2 / 4.0 * (1.0 - (edge / strain) ** 2 / 3.0)
        out["moment"] = moment
        if v["lever"] is not None:
            out["closing_force"] = moment / v["lever"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Living hinge: web length, strain and closing force",
        version="1.0.0",
        summary="Strain in the thin web of a hinge that is moulded in one piece when it folds, the shortest web for an allowable strain, and the moment and "
        "force to close it.",
        keywords=(
            "living hinge",
            "integral hinge",
            "film hinge",
            "polypropylene hinge",
            "hinge web thickness",
            "flip top cap hinge",
            "活铰链",
            "塑料铰链",
            "薄膜铰链",
            "一体铰链",
            "PP 铰链厚度",
            "翻盖铰链",
        ),
        inputs=(
            positive("web_thickness", "Smallest thickness of the web.", "mm", "t"),
            Param(
                "fold_angle",
                "Angle by which the hinge folds from its moulded position.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=360.0,
            ),
            optional(
                "web_length",
                "Length of the thin web, across the hinge line. Left out: found from the allowable strain.",
                "mm",
                "l_0",
            ),
            optional("allowable_strain", "Allowable strain at the face of the web.", "percent", "ε_zul"),
            optional("hinge_width", "Width of the hinge along its line.", "mm", "b"),
            optional("elastic_modulus", "Modulus of elasticity of the plastic.", "MPa", "E"),
            optional("yield_strength", "Yield strength of the plastic.", "MPa", "R_e"),
            optional("lever", "Distance of the closing force from the hinge line.", "mm", "a"),
        ),
        outputs=(
            Output("strain", "Strain at the face of the web.", "percent", "ε"),
            Output("web_length_used", "Length of the web.", "mm", "l"),
            Output("shortest_web", "Shortest web for the allowable strain.", "mm", "l_min"),
            Output("thickest_web", "Thickest web for the allowable strain at this length.", "mm", "t_max"),
            Output("bend_radius", "Radius at mid-thickness.", "mm", "r"),
            Output("inner_gap", "Clear distance inside the bend between the ends of the web.", "mm", "g"),
            Output("moment", "Moment to hold the hinge folded.", "N*mm", "M"),
            Output("closing_force", "Force on the lid to hold it folded.", "N", "F"),
            Output("elastic_angle", "Angle up to which the web springs back.", "deg", "θ_e"),
        ),
        formulas=(
            "r = l/θ, ε = t/(2·r) = t·θ/(2·l)",
            "l_min = t·θ/(2·ε_zul), t_max = 2·ε_zul·l/θ",
            "g = (2·r − t)·sin(θ/2); from 180° on g = 2·r − t",
            "elastic: M = E·b·t³/(12·r), θ_e = 2·R_e·l/(E·t)",
            "yielding: M = (R_e·b·t²/4)·[1 − (R_e/(E·ε))²/3], F = M/a",
        ),
        assumptions=(
            "The web has an even thickness and bends evenly; the walls beside it stay stiff.",
            "The plastic yields at a constant stress.",
        ),
        limitations=(
            "Polypropylene and polyethylene stand far more strain in a web that is folded while still warm, because their chains are stretched into line.",
            "Life in cycles needs tests.",
        ),
        sources=(BAND,),
        related=("mechanical/M-8305", "mechanical/M-1213"),
        formula=_formula,
    )
)
