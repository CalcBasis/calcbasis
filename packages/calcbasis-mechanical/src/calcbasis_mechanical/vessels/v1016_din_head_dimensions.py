"""mechanical/V-1016 — dimensions of standard DIN dished heads (Klöpper DIN 28011, Korbbogen DIN 28013)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v1011_head_geometry import Head

CALC_ID = "mechanical/V-1016"

DIN = Source(
    title="DIN 28011 (torispherical heads, Klöpper form) and DIN 28013 (semi-ellipsoidal heads, Korbbogen form)",
    license_status="method_cited",
    note="Klöpper: crown radius equal to the outside diameter D_a and knuckle radius 0.1·D_a; Korbbogen: crown "
    "radius 0.8·D_a and knuckle radius 0.154·D_a. The standards were not read. The Klöpper proportions, its "
    "depth formula h_2 = 0.1935·D_a − 0.455·s and the minimum straight flange of 3.5·s were read on a head "
    "maker's public data page (Jünger, juenger.com), and the Korbbogen proportions on an inspection body's "
    "page (CIS, cis-inspector.com). Depth, volume and area are computed here from the geometry of the two "
    "arcs taken on the inside surface; the unit tests compare the depth with the maker's formula and the "
    "volume with its approximation 0.1·(D_a − 2·s)³. The Chinese series of GB/T 25198 (EHA, EHB, THA, DHA) "
    "was not found in a readable public source and is not included.",
)
GEOMETRY = Source(
    title="Solid geometry of a torispherical head (spherical cap joined to a torus segment)",
    license_status="public_domain",
    note="The same body of revolution as in V-1011, whose volumes and areas were compared with the fluids library.",
)

# head type -> (crown radius / D_a, knuckle radius / D_a)
FORMS = {"klopper_din_28011": (1.0, 0.1), "korbbogen_din_28013": (0.8, 0.154)}


def din_head(form: str, outside_diameter: float, wall: float) -> Head:
    crown, knuckle = (k * outside_diameter for k in FORMS[form])
    r0 = outside_diameter / 2.0 - wall
    sin_t = (r0 - knuckle) / (crown - knuckle)
    cos_t = math.sqrt(1.0 - sin_t * sin_t)
    return Head(
        "torispherical",
        r0,
        crown - (crown - knuckle) * cos_t,
        crown=crown,
        knuckle=knuckle,
        knuckle_height=knuckle * cos_t,
    )


def _formula(v, ctx):
    da, s, h1 = v["outside_diameter"], v["wall_thickness"], v["straight_flange"]
    crown, knuckle = (k * da for k in FORMS[v["head_type"]])
    if da / 2.0 - s <= knuckle:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the wall is so thick that the inside radius is not "
            "larger than the knuckle radius. No result is returned.",
            hint="Check the outside diameter and the wall thickness.",
        )
    head = din_head(v["head_type"], da, s)
    r0 = da / 2.0 - s
    if v["head_type"] == "klopper_din_28011" and h1 < 3.5 * s * (1.0 - 1.0e-9):
        ctx.warn(
            "straight_flange_below_usual_minimum",
            f"The straight flange is shorter than 3.5·s = {3.5 * s:g} mm, the minimum the head maker's data "
            "give for this form.",
        )
    return {
        "inside_depth": head.depth,
        "inside_height": head.depth + h1,
        "overall_height": head.depth + h1 + s,
        "volume": (head.volume + math.pi * r0**2 * h1) / 1.0e9,
        "inside_area": (head.area + 2.0 * math.pi * r0 * h1) / 1.0e6,
        "crown_radius": crown,
        "knuckle_radius": knuckle,
        "inside_diameter": 2.0 * r0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Dimensions of DIN dished heads (Klöpper and Korbbogen)",
        version="1.0.0",
        summary=(
            "Crown and knuckle radius, inside depth, heights, volume and inside area of a standard German "
            "dished head from its outside diameter, wall thickness and straight flange: Klöpper form to "
            "DIN 28011 and Korbbogen form to DIN 28013."
        ),
        keywords=(
            "Klöpper head",
            "Korbbogen head",
            "DIN 28011",
            "DIN 28013",
            "dished head dimensions",
            "head depth and volume",
            "封头标准尺寸",
            "碟形封头尺寸",
            "克罗伯封头",
            "封头深度",
            "封头容积",
        ),
        inputs=(
            Param("head_type", "Form of the head.", kind="choice", choices=tuple(FORMS)),
            Param(
                "outside_diameter",
                "Outside diameter of the head.",
                unit="mm",
                symbol="D_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Wall thickness of the head.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "straight_flange",
                "Height of the cylindrical straight flange. Give 0 for the dished part alone; no default.",
                unit="mm",
                symbol="h_1",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("inside_depth", "Inside depth of the dished part.", "mm", "h_2"),
            Output("inside_height", "Inside height including the straight flange.", "mm", "h_3"),
            Output("overall_height", "Overall height including the wall.", "mm", "H"),
            Output("volume", "Inside volume including the straight flange.", "m**3", "V"),
            Output("inside_area", "Inside surface area including the straight flange.", "m**2", "A_i"),
            Output("crown_radius", "Inside crown radius.", "mm", "R", intermediate=True),
            Output("knuckle_radius", "Inside knuckle radius.", "mm", "r", intermediate=True),
            Output("inside_diameter", "Inside diameter.", "mm", "D_i", intermediate=True),
        ),
        formulas=(
            "Klöpper: R = D_a, r = 0.1·D_a; Korbbogen: R = 0.8·D_a, r = 0.154·D_a",
            "h_2 = R − √[(R − r)² − (D_a/2 − s − r)²]",
            "h_3 = h_1 + h_2, H = h_3 + s",
        ),
        assumptions=(
            "The crown and knuckle radii are those of the inside surface, as the head makers' data give them.",
        ),
        limitations=(
            "Dimensions only; the wall thickness for pressure comes from the head formulas of the design code.",
            "The preferred sizes, tolerances and blank diameters of the standards are not included.",
        ),
        sources=(DIN, GEOMETRY),
        related=("mechanical/V-1011", "mechanical/V-2102", "mechanical/V-1015", "mechanical/V-1012"),
        formula=_formula,
    )
)
