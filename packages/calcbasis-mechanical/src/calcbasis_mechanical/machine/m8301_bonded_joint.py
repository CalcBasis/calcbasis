"""mechanical/M-8301 — bonded joint: mean stress, overlap and strength."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._strength import need, optional

CALC_ID = "mechanical/M-8301"
STATICS = Source(
    title="Equilibrium of bonded lap, scarf and sleeve joints",
    license_status="own_derivation",
    note="Force over bonded area. In a scarf joint the force splits into a part along the glue line and a part across it. In a "
    "sleeve joint the torque acts at the radius of the glue line and adds to the axial force at right angles.",
)
FACES = {"single_lap": 1.0, "double_lap": 2.0}


def _formula(v, ctx):
    joint, force = v["joint"], v["force"] * 1e3
    limit, safety = v["shear_strength"], v["safety_factor"]
    out = {}
    scale = None
    if joint == "sleeve":
        need(CALC_ID, v, "a sleeve joint", "sleeve_diameter", "overlap")
        d, length = v["sleeve_diameter"], v["overlap"]
        area = math.pi * d * length
        along, around = force / area, 2e3 * v["torque"] / (d * area)
        shear = math.hypot(along, around)
    else:
        need(CALC_ID, v, "a sheet joint", "width")
        if joint == "scarf":
            need(CALC_ID, v, "a scarf joint", "scarf_angle", "thickness")
            angle = math.radians(v["scarf_angle"])
            area = v["width"] * v["thickness"] / math.sin(angle)
            shear, across = force * math.cos(angle) / area, force * math.sin(angle) / area
            out["normal_stress"] = across
            if v["tensile_strength"] is not None:
                scale = across * safety / v["tensile_strength"]
        else:
            need(CALC_ID, v, "a lap joint", "overlap")
            area = FACES[joint] * v["width"] * v["overlap"]
            shear = force / area
        if v["thickness"] is not None:
            out["sheet_stress"] = force / (v["width"] * v["thickness"])
    out |= {"shear_stress": shear, "bond_area": area}
    if limit is not None:
        uses = [shear * safety / limit] + ([scale] if scale is not None else [])
        out["utilization"] = max(uses)
        if out["utilization"] > 0.0:
            out["load_factor"] = 1.0 / out["utilization"]
        if joint != "scarf":
            out["required_overlap"] = v["overlap"] * out["utilization"]
        if joint in FACES and v["thickness"] is not None and v["sheet_yield_strength"] is not None:
            # overlap at which the bond holds as much as the sheet
            out["balanced_overlap"] = v["sheet_yield_strength"] * v["thickness"] * safety / (FACES[joint] * limit)
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("overloaded", "The bond is overloaded; the utilization is above 1.")
    if joint == "single_lap":
        ctx.warn("peel", "In a single lap joint the force is off centre and peels the ends apart; keep a good reserve.")
    if joint != "sleeve" and v["torque"] > 0.0:
        ctx.warn("torque_ignored", "The torque counts only for a sleeve joint.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bonded joint: mean stress and overlap",
        version="1.0.0",
        summary="Mean shear stress of an adhesive lap, double lap, scarf or sleeve joint, the overlap for a given strength and the overlap "
        "at which the bond is as strong as the sheet.",
        keywords=(
            "adhesive joint",
            "bonded lap joint",
            "glue overlap length",
            "scarf joint",
            "bonded shaft hub",
            "lap shear strength",
            "胶接强度",
            "搭接长度 胶",
            "粘接接头",
            "胶接剪切应力",
            "套接胶接",
        ),
        inputs=(
            Param(
                "joint",
                "single_lap and double_lap: sheets on top of each other. scarf: sloping butt joint. sleeve: tube or shaft in a hub.",
                kind="choice",
                choices=("single_lap", "double_lap", "scarf", "sleeve"),
                default="single_lap",
                default_reason="the most common joint",
            ),
            Param("force", "Force along the parts.", unit="kN", symbol="F", hard_min=0.0),
            Param(
                "torque",
                "Torque on a sleeve joint.",
                unit="N*m",
                symbol="T",
                default=0.0,
                default_reason="no torque",
                hard_min=0.0,
            ),
            optional("width", "Width of the sheets.", "mm", "b"),
            optional("overlap", "Length of the overlap or of the sleeve joint.", "mm", "l"),
            optional("thickness", "Thickness of the sheet; for a double lap the middle one.", "mm", "t"),
            optional("sleeve_diameter", "Diameter of the glue line of a sleeve joint.", "mm", "d"),
            Param(
                "scarf_angle",
                "Angle between the glue line and the force in a scarf joint.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            optional(
                "shear_strength",
                "Lap shear strength of the adhesive for this material, temperature and age.",
                "MPa",
                "τ_B",
            ),
            optional("tensile_strength", "Tensile strength of the bond, for a scarf joint.", "MPa", "σ_B"),
            Param("safety_factor", "Safety factor.", symbol="S", default=1.0, default_reason="no margin", hard_min=1.0),
            optional("sheet_yield_strength", "Yield strength of the sheet.", "MPa", "R_e"),
        ),
        outputs=(
            Output("shear_stress", "Mean shear stress in the bond.", "MPa", "τ"),
            Output("normal_stress", "Mean tensile stress across a scarf joint.", "MPa", "σ_n"),
            Output("utilization", "Stress times safety over strength.", "1", "u"),
            Output("load_factor", "Factor by which the load can grow.", "1", "λ"),
            Output("required_overlap", "Overlap for the load, the strength and the safety.", "mm", "l_req"),
            Output("balanced_overlap", "Overlap at which the bond is as strong as the sheet.", "mm", "l_0"),
            Output("sheet_stress", "Tensile stress in the sheet.", "MPa", "σ"),
            Output("bond_area", "Bonded area.", "mm**2", "A"),
        ),
        formulas=(
            "lap: A = n·b·l, τ = F/A, n = 1 single, 2 double",
            "scarf: A = b·t/sin θ, τ = F·cos θ/A, σ_n = F·sin θ/A",
            "sleeve: A = π·d·l, τ = √((F/A)² + (2·T/(d·A))²)",
            "u = max(S·τ/τ_B, S·σ_n/σ_B), λ = 1/u",
            "l_req = l·u, l_0 = S·R_e·t/(n·τ_B), σ = F/(b·t)",
        ),
        assumptions=(
            "The stress is taken as even over the bond. The strength has to come from a test with a similar overlap.",
            "The whole area is wetted with adhesive.",
        ),
        limitations=(
            "The ends of the overlap carry much more than the mean; see mechanical/M-8302. A longer overlap helps less and less.",
            "Peel, creep, moisture and ageing are not included; they need reduction factors from the maker.",
        ),
        sources=(STATICS,),
        related=("mechanical/M-8302", "mechanical/M-2401", "mechanical/M-2503"),
        formula=_formula,
    )
)
