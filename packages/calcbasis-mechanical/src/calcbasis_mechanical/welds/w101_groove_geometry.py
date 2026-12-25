"""mechanical/W-101 — cross-section of a groove (butt) weld from the joint preparation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._group import OWN_GEOMETRY

CALC_ID = "mechanical/W-101"

PREPS = ("square", "single_v", "double_v", "single_bevel", "double_bevel", "single_u", "single_j")
DOUBLE = ("double_v", "double_bevel")


def _reject(problem: str, hint: str) -> CalcError:
    return CalcError(
        "out_of_scope",
        f"{CALC_ID} does not apply to these inputs: {problem}. No result is returned.",
        hint=hint,
        details={"violations": [problem]},
    )


def _formula(v, ctx):
    prep, t, g = v["preparation"], v["thickness"], v["root_gap"]
    f = v["root_face"]
    angle = v["groove_angle"]
    radius = v["root_radius"]
    if g > max(t, 10.0):
        ctx.warn(
            "root_gap_unusually_wide",
            f"A root gap of {g:g} mm is wider than the plate is thick. The areas follow the geometry given; "
            "check that root_gap is the opening at the root and not another dimension.",
        )
    if prep != "square":
        if f >= t:
            raise _reject("root_face is not smaller than the thickness", "The root face must leave room for a groove.")
        if angle is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs groove_angle for the preparation {prep}.",
                hint="Give the included angle for V preparations, the bevel angle of one face otherwise.",
                details={"missing": ["groove_angle"]},
            )
        if prep not in ("single_v", "double_v") and angle >= 90.0:
            raise _reject(
                "a bevel angle of 90° or more is not a groove",
                "For this preparation groove_angle is the angle of one face from the plate normal, usually 10° to 50°.",
            )
    if prep in ("single_u", "single_j"):
        if radius is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs root_radius for the preparation {prep}.",
                hint="Give the radius at the bottom of the U or J.",
                details={"missing": ["root_radius"]},
            )
        if radius > t - f:
            raise _reject("root_radius is larger than the groove depth", "Check the root radius and root face.")

    h = t - f  # groove depth (single-sided) or total of both sides
    base = g * t
    if prep == "square":
        groove = 0.0
        top = bottom = g
    elif prep == "single_v":
        k = math.tan(math.radians(angle) / 2.0)
        groove = h * h * k
        top, bottom = g + 2.0 * h * k, g
    elif prep == "double_v":
        k = math.tan(math.radians(angle) / 2.0)
        groove = 2.0 * (h / 2.0) ** 2 * k
        top = bottom = g + h * k
    elif prep == "single_bevel":
        k = math.tan(math.radians(angle))
        groove = h * h * k / 2.0
        top, bottom = g + h * k, g
    elif prep == "double_bevel":
        k = math.tan(math.radians(angle))
        groove = (h / 2.0) ** 2 * k
        top = bottom = g + h * k / 2.0
    elif prep == "single_u":
        k = math.tan(math.radians(angle))
        groove = math.pi * radius**2 / 2.0 + 2.0 * radius * (h - radius) + (h - radius) ** 2 * k
        top, bottom = g + 2.0 * radius + 2.0 * (h - radius) * k, g
    else:  # single_j
        k = math.tan(math.radians(angle))
        groove = math.pi * radius**2 / 4.0 + radius * (h - radius) + (h - radius) ** 2 * k / 2.0
        top, bottom = g + radius + (h - radius) * k, g

    cap_h = v["reinforcement_height"]
    faces = (top, bottom) if prep in DOUBLE or prep == "square" else (top,)
    reinforcement = sum(2.0 / 3.0 * w * cap_h for w in faces)
    total = base + groove + reinforcement
    density = v["density"]
    out = {
        "groove_area": base + groove,
        "reinforcement_area": reinforcement,
        "total_area": total,
        "top_width": top,
        "volume_per_metre": total * 1000.0 / 1000.0,  # mm² × 1000 mm = mm³; reported in cm³ per m
        "mass_per_metre": total * 1.0e-6 * density,  # m² × kg/m³ → kg per m
    }
    if prep in DOUBLE or prep == "square":
        out["bottom_width"] = bottom
    if prep == "square" and t > 8.0 and g < t / 2.0:
        ctx.warn(
            "thick_square_butt",
            "A square butt joint thicker than about 8 mm is rarely fully fused from one side without a groove; "
            "check the welding procedure.",
        )
    return out


def _length(name: str, text: str, symbol: str, **kw) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_max=1000.0, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Groove weld cross-section from the joint preparation (V, X, bevel, K, U, J)",
        version="1.1.1",
        summary=(
            "Cross-section area of a full-penetration groove weld between two plates of equal thickness, from "
            "the joint preparation: square, single-V, double-V (X), single-bevel, double-bevel (K), single-U and "
            "single-J, with root gap, root face, groove angle, root radius and an optional weld cap. Gives the "
            "groove area, the cap area, the top width and the weld metal volume and mass per metre, which feed "
            "the filler and cost estimate (mechanical/W-22) and the shrinkage estimate (mechanical/W-800)."
        ),
        keywords=(
            "groove weld area",
            "joint preparation",
            "V groove",
            "U groove",
            "J groove",
            "K preparation",
            "weld metal volume",
            "坡口",
            "坡口面积",
            "填充金属",
            "V 形坡口",
            "U 形坡口",
            "焊缝截面积",
        ),
        inputs=(
            Param(
                "preparation",
                "Joint preparation. single_v: both plates bevelled from one side; double_v: from both sides, "
                "symmetric; single_bevel and double_bevel: only one plate bevelled; single_u and single_j: U "
                "groove, or J groove on one plate, with a round bottom.",
                kind="choice",
                choices=PREPS,
            ),
            _length("thickness", "Plate thickness t.", "t", hard_min=0.0, hard_min_exclusive=True),
            _length("root_gap", "Root gap (root opening) g between the plates.", "g", hard_min=0.0),
            Param(
                "root_face",
                "Root face (land) f: the unbevelled height at the root, in the middle for double preparations.",
                unit="mm",
                symbol="f",
                required=False,
                default=0.0,
                default_reason="A feather edge (no root face) unless given.",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            Param(
                "groove_angle",
                "Included angle α between the two faces for single_v and double_v; bevel angle β of one face for "
                "the other grooved preparations (the U and J side walls). Not used for square.",
                unit="deg",
                symbol="α, β",
                required=False,
                hard_min=0.0,
                hard_max=120.0,
            ),
            Param(
                "root_radius",
                "Radius R at the bottom of a U or J groove.",
                unit="mm",
                symbol="R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "reinforcement_height",
                "Height of the weld cap above the plate surface, on each grooved face (and on the root side of "
                "square and double preparations).",
                unit="mm",
                symbol="h_c",
                required=False,
                default=0.0,
                default_reason="No cap unless given; the cap adds weld metal but no strength.",
                hard_min=0.0,
                hard_max=20.0,
            ),
            Param(
                "density",
                "Density of the weld metal.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=7850.0,
                default_reason="Carbon and low-alloy steel; use about 7900 to 8000 kg/m³ for stainless steel and "
                "2700 kg/m³ for aluminium.",
                hard_min=1000.0,
                hard_max=20000.0,
            ),
        ),
        outputs=(
            Output(
                "groove_area", "Area between the plates up to their surfaces, including the root gap.", "mm**2", "A_g"
            ),
            Output("reinforcement_area", "Area of the weld caps, 2/3 × width × height per cap.", "mm**2", "A_c"),
            Output("total_area", "Groove area plus caps.", "mm**2", "A_w"),
            Output("top_width", "Width of the groove at the top surface.", "mm", "w_top"),
            Output("bottom_width", "Width at the bottom surface (square and double preparations).", "mm", "w_bot"),
            Output("volume_per_metre", "Weld metal volume per metre of weld.", "cm**3/m", "V/L"),
            Output("mass_per_metre", "Weld metal mass per metre of weld.", "kg/m", "m/L"),
        ),
        formulas=(
            "A_g = g · t + A_groove,  h = t − f",
            "single_v: A = h² tan(α/2) ;  double_v: A = 2 (h/2)² tan(α/2) ;  single_bevel: A = h² tan β / 2 ;  "
            "double_bevel: A = (h/2)² tan β",
            "single_u: A = π R²/2 + 2R (h − R) + (h − R)² tan β ;  single_j: A = π R²/4 + R (h − R) + (h − R)² tan β / 2",
            "A_c = 2/3 · w · h_c per cap ;  A_w = A_g + A_c ;  m/L = ρ · A_w",
        ),
        assumptions=(
            "Plates of equal thickness, aligned, with straight bevel faces.",
            "U and J grooves are idealised as a half (or quarter) circle of radius R at the bottom with straight "
            "walls from height R upwards; the real tangent transition adds a little area.",
            "The cap is a parabolic segment as wide as the groove at the surface; the slight overlap onto the "
            "plates is ignored.",
        ),
        limitations=(
            "No allowance for penetration into the plates, back-gouging or spatter; filler to buy also depends on "
            "the deposition efficiency (mechanical/W-22, W-700).",
            "Double preparations are taken as symmetric about mid-thickness.",
        ),
        sources=(OWN_GEOMETRY,),
        related=("mechanical/W-15", "mechanical/W-22", "mechanical/W-700", "mechanical/W-800"),
        formula=_formula,
    )
)
