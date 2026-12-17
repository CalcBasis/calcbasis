"""mechanical/V-1015 — mass and plate blank of a vessel shell course, head or cone."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v1011_head_geometry import (
    CROWN_RADIUS,
    HALF_APEX_ANGLE,
    HEAD_DEPTH,
    INSIDE_DIAMETER,
    KNUCKLE_RADIUS,
    make_head,
)

CALC_ID = "mechanical/V-1015"

COMPONENTS = ("cylinder", "hemispherical", "ellipsoidal", "torispherical", "conical")

GEOMETRY = Source(
    title="Mass of a thin shell of revolution as mid-surface area times thickness times density; developed "
    "plate of a cylinder and of a cone frustum (solid geometry)",
    license_status="public_domain",
    note="The mid-surface is the inside surface moved outwards by half the thickness: diameter D + t, head "
    "depth h + t/2, crown and knuckle radii L + t/2 and r + t/2. The blank diameter of a head is the disc of "
    "the same area as the mid-surface (constant-volume forming), without trimming allowance.",
)


def _formula(v, ctx):
    kind, t, d, rho = v["component"], v["thickness"], v["inside_diameter"], v["density"]
    flange = v["straight_flange"] or 0.0
    dm = d + t
    out = {}
    if kind == "cylinder":
        if v["length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a cylinder needs its length.",
                hint="Give the length of the shell course.",
            )
        area = math.pi * dm * v["length"]
        out["developed_length"] = math.pi * dm
    elif kind == "conical":
        small = v["small_diameter"]
        mid = {**v, "small_diameter": None if small is None else small + t}
        head = make_head("conical", mid, CALC_ID, diameter=dm)
        slant = math.hypot(head.depth, head.r0 - head.end_radius)
        area = math.pi * (head.r0 + head.end_radius) * slant
        sin_a = math.sin(math.radians(v["half_apex_angle"]))
        out["developed_outer_radius"] = head.r0 / sin_a
        out["developed_inner_radius"] = head.end_radius / sin_a
        out["developed_sector_angle"] = 360.0 * sin_a
        area += math.pi * dm * flange
    else:
        mid = {
            **v,
            "head_depth": None if v["head_depth"] is None else v["head_depth"] + t / 2.0,
            "crown_radius": None if v["crown_radius"] is None else v["crown_radius"] + t / 2.0,
            "knuckle_radius": None if v["knuckle_radius"] is None else v["knuckle_radius"] + t / 2.0,
        }
        if kind == "ellipsoidal" and v["head_depth"] is None:
            mid["head_depth"] = d / 4.0 + t / 2.0
        head = make_head(kind, mid, CALC_ID, diameter=dm)
        area = head.area + math.pi * dm * flange
        out["blank_diameter"] = math.sqrt(4.0 * area / math.pi)
    out["mid_surface_area"] = area * 1e-6
    out["mass"] = area * t * 1e-9 * rho
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mass and plate blank of a shell course, head or cone",
        version="1.0.0",
        summary=(
            "Mass of a cylindrical shell course, a hemispherical, ellipsoidal or torispherical head or a "
            "conical section from its inside dimensions, thickness and density, with the developed plate: "
            "length of the shell plate, blank diameter of the head, or the sector of the cone."
        ),
        keywords=(
            "shell weight",
            "head weight",
            "dished end blank diameter",
            "cone development",
            "plate development",
            "vessel mass",
            "封头质量",
            "筒体质量",
            "封头下料直径",
            "锥壳展开",
            "坯料尺寸",
        ),
        inputs=(
            Param("component", "Component to weigh.", kind="choice", choices=COMPONENTS),
            INSIDE_DIAMETER,
            Param(
                "thickness",
                "Wall thickness of the component (nominal, for the mass as bought).",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the material; carbon and low-alloy steel about 7850 kg/m³, austenitic stainless "
                "steel about 7900 to 8000 kg/m³.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Cylinder: length of the shell course.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            HEAD_DEPTH,
            CROWN_RADIUS,
            KNUCKLE_RADIUS,
            HALF_APEX_ANGLE,
            Param(
                "small_diameter",
                "Conical section: inside diameter at the small end. Optional: left out, the cone runs to its apex.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "straight_flange",
                "Head or cone: length of the straight (cylindrical) flange, added to the area and the mass. Optional.",
                unit="mm",
                symbol="l_sf",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("mass", "Mass of the component.", "kg", "m"),
            Output("mid_surface_area", "Area of the mid-surface of the wall.", "m**2", "A_m"),
            Output(
                "developed_length", "Cylinder: length of the plate that rolls into the shell, π·(D + t).", "mm", "l_d"
            ),
            Output(
                "blank_diameter",
                "Head: diameter of the flat disc with the area of the mid-surface, without trimming allowance.",
                "mm",
                "D_b",
            ),
            Output("developed_outer_radius", "Cone: outer radius of the developed sector.", "mm", "R_s"),
            Output("developed_inner_radius", "Cone: inner radius of the developed sector.", "mm", "r_s"),
            Output("developed_sector_angle", "Cone: angle of the developed sector.", "deg", "θ"),
        ),
        formulas=(
            "m = ρ·t·A_m",
            "A_m = π·(D + t)·L, l_d = π·(D + t)   (cylinder)",
            "D_b = √(4·A_m/π)   (head, A_m of the head shape at the mid-surface, with the straight flange)",
            "A_m = π·(R_m + r_m)·s, R_s = R_m/sin α, r_s = r_m/sin α, θ = 360°·sin α   (cone, s = slant length)",
        ),
        assumptions=(
            "Uniform thickness; the wall is thin against the diameter, so the mid-surface area times the "
            "thickness is its volume.",
            "Forming keeps the plate volume: the blank has the area of the formed mid-surface.",
        ),
        limitations=(
            "No trimming, machining or weld-preparation allowance on the blank; head makers add their own.",
            "No nozzles, reinforcement, cladding or weld metal.",
        ),
        sources=(GEOMETRY,),
        formula=_formula,
    )
)
