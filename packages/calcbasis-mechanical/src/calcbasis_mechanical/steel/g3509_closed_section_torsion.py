"""mechanical/G-3509 — torsion of a single-cell thin-walled closed section (Bredt's formulae)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3509"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

MECHANICS = Source(
    title="Torsion of thin-walled closed sections (theory of thin-walled members: Bredt's formulae)",
    license_status="public_domain",
    note="The shear flow q = T/(2·A_m) is constant round a single cell, so the shear stress is q/t and is largest "
    "where the wall is thinnest. The torsion constant is 4·A_m²/∮(ds/t), which is 4·A_m²·t/p for a uniform wall.",
)


def _formula(v, ctx):
    torque, area, t, perimeter = v["torque"], v["enclosed_area"], v["thickness"], v["perimeter"]
    flow = torque * 1.0e6 / (2.0 * area)
    stress = flow / t
    constant = 4.0 * area**2 * t / perimeter
    twist = torque * 1.0e6 / (v["shear_modulus"] * constant)
    out = {
        "shear_stress": stress,
        "shear_flow": flow,
        "torsion_constant": constant,
        "twist_rate": math.degrees(twist) * 1000.0,
    }
    if perimeter**2 < 4.0 * math.pi * area * (1.0 - 1e-6):
        ctx.warn(
            "geometry_inconsistent",
            "No closed outline of this perimeter can enclose this area (a circle encloses the most): check the inputs.",
        )
    if v["yield_strength"] is not None:
        out["utilization"] = stress / (v["yield_strength"] / math.sqrt(3.0))
        if out["utilization"] > 1.0:
            ctx.warn("shear_yield_exceeded", f"The shear stress is {out['utilization']:.2f} times f_y/√3.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsion of a thin-walled closed section (Bredt)",
        version="1.0.0",
        summary=(
            "Shear flow, shear stress, torsion constant and rate of twist of a single-cell closed section in "
            "uniform torsion, by Bredt's formulae. It suits welded boxes and hollow sections of any outline with "
            "a uniform wall. The area is the one enclosed by the mid-line of the wall, not the area of steel."
        ),
        keywords=(
            "Bredt",
            "closed section torsion",
            "box girder torsion",
            "shear flow",
            "torsion constant",
            "thin-walled",
            "St Venant torsion",
            "rate of twist",
            "闭口截面扭转",
            "箱形截面受扭",
            "剪力流",
            "扭转常数",
            "扭转角",
        ),
        inputs=(
            Param("torque", "Torque on the section.", unit="kN*m", symbol="T", hard_min=0.0),
            Param(
                "enclosed_area",
                "Area enclosed by the mid-line of the wall.",
                unit="mm**2",
                symbol="A_m",
                **_POS,
            ),
            Param("thickness", "Wall thickness, uniform round the cell.", unit="mm", symbol="t", **_POS),
            Param("perimeter", "Length of the mid-line of the wall.", unit="mm", symbol="p", **_POS),
            Param(
                "shear_modulus",
                "Shear modulus of steel.",
                unit="MPa",
                symbol="G",
                default=81000.0,
                default_reason="about 81,000 MPa, the value EN 1993-1-1 gives; AISC 360 uses 77,200 MPa "
                "(11,200 ksi) and GB 50017 79,000 MPa",
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield strength, to compare the shear stress with f_y/√3. Optional.",
                unit="MPa",
                symbol="f_y",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("shear_stress", "Shear stress in the wall.", "MPa", "τ"),
            Output("shear_flow", "Shear force per unit length of wall.", "N/mm", "q"),
            Output("torsion_constant", "St Venant torsion constant of the cell.", "mm**4", "I_t"),
            Output("twist_rate", "Twist per metre of length.", "deg/m"),
            Output("utilization", "τ·√3/f_y (when the yield strength is given).", "1"),
        ),
        formulas=(
            "q = T/(2·A_m)",
            "τ = q/t",
            "I_t = 4·A_m²·t/p",
            "twist per unit length = T/(G·I_t)",
        ),
        assumptions=(
            "One cell with a thin wall of uniform thickness; the stress is uniform through the wall.",
            "Uniform (St Venant) torsion: warping is free and the cross-section keeps its shape.",
        ),
        limitations=(
            "Sections with several cells, or with walls of different thickness, are not covered.",
            "Buckling of slender walls in shear is not checked.",
            "The comparison with f_y/√3 is a yield check without partial or resistance factors.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-3501", "mechanical/G-1202", "mechanical/G-1203"),
        formula=_formula,
    )
)
