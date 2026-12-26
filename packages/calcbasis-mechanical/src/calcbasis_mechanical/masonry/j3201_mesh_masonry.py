"""mechanical/J-3201 — brick masonry with steel mesh in its bed joints in compression (GB 50003)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, SLENDERNESS_FACTOR, STRENGTH, gb50003, overloaded, scope_error

CALC_ID = "mechanical/J-3201"


def _factor(slender, relative, ratio):
    axial = 1.0 / (1.0 + (0.0015 + 0.45 * ratio) * slender**2)
    return 1.0 / (1.0 + 12.0 * (relative + math.sqrt((1.0 / axial - 1.0) / 12.0)) ** 2), axial


def _formula(v, ctx):
    h, b, relative = v["height"], v["width"], v["eccentricity"] / v["height"]
    if relative > 0.17 * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, "e/h is above 0.17, where a mesh hardly helps.", "Use composite masonry (mechanical/J-3203)."
        )
    correction = SLENDERNESS_FACTOR[v["masonry"]] * 1000.0
    slender = correction * v["effective_height"] / h
    other = None if v["other_effective_height"] is None else correction * v["other_effective_height"] / b
    if max(slender, other or 0.0) > 16.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the slenderness is above 16, where a mesh hardly helps.", "Use a thicker section.")
    first, second, spacing = v["mesh_a"], v["mesh_b"], v["mesh_spacing"]
    ratio = (first + second) * math.pi * v["bar_diameter"] ** 2 / 4.0 / (first * second * spacing)
    if ratio > 0.01 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, f"the steel ratio of {ratio:.4g} is above 1 %.", "Use a wider mesh.")
    if ratio < 0.001 * (1.0 - 1e-9):
        ctx.warn("little_steel", "The mesh should have at least 0.1 % of the volume of the masonry.")
    if max(first, second) > 120.0 or min(first, second) < 30.0 or spacing > 400.0:
        ctx.warn("mesh_size", "Wires stand 30 to 120 mm apart, and the meshes at most five courses and 400 mm.")
    steel, area = ratio * min(v["bar_strength"], 320.0), b * h / 1e6
    strength = v["strength"] + 2.0 * (1.0 - 4.0 * relative) * steel
    factor, axial = _factor(slender, relative, ratio)
    least = capacity = factor * strength * area * 1000.0
    out = {}
    if other is not None:
        least = out["other_capacity"] = _factor(other, 0.0, ratio)[0] * (v["strength"] + 2.0 * steel) * area * 1000.0
        least = min(least, capacity)
    if area < 0.2:
        ctx.warn(
            "small_section",
            "The section is below 0.2 m². The strength must contain the factor A + 0.8 (mechanical/J-1001).",
        )
    return out | {
        "capacity": capacity,
        "utilization": overloaded(v, ctx, least),
        "mesh_strength": strength,
        "factor": factor,
        "axial_factor": axial,
        "steel_ratio": ratio,
        "slenderness": slender,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Brick masonry with steel mesh in its bed joints in compression (GB 50003)",
        version="1.0.0",
        summary="Load that a brick column or wall carries with welded mesh in its bed joints, for a central load or a small eccentricity.",
        keywords=(
            "mesh reinforced masonry",
            "bed joint mesh",
            "steel mesh",
            "brick column",
            "网状配筋砖砌体",
            "网状配筋",
            "钢筋网",
            "横向配筋",
            "砖柱",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param(
                "force",
                "Design axial force at the section.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity",
                "Eccentricity of the force along the side h.",
                unit="mm",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="load in the axis",
                hard_min=0.0,
            ),
            Param(
                "height",
                "Side h of the section in the direction of the eccentricity: the thickness of a wall.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Other side of the section: 1000 mm for a strip of wall.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_height",
                "Effective height for bending along h (mechanical/J-1403).",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "other_effective_height",
                "Effective height for bending along b. Give it for columns; without it the other direction is not checked.",
                unit="m",
                symbol="H_0b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            STRENGTH,
            Param(
                "masonry",
                "Kind of brick, for the slenderness.",
                kind="choice",
                choices=("fired_brick", "concrete_brick_or_block", "autoclaved_brick"),
                required=False,
                default="fired_brick",
                default_reason="usual brick",
            ),
            Param(
                "bar_diameter",
                "Diameter of the wires of the mesh.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mesh_a",
                "Distance of the wires in one direction.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mesh_b",
                "Distance of the wires in the other direction.",
                unit="mm",
                symbol="b_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mesh_spacing",
                "Vertical distance of the meshes.",
                unit="mm",
                symbol="s_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_strength",
                "Design tensile strength of the wires. More than 320 MPa counts as 320 MPa.",
                unit="MPa",
                symbol="f_y",
                required=False,
                default=320.0,
                default_reason="cold-drawn wire at the limit of the code",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("capacity", "Load that the section carries.", "kN", "N_u"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("mesh_strength", "Compressive strength with the mesh.", "MPa", "f_n"),
            Output("factor", "Factor for slenderness, mesh and eccentricity.", "1", "φ_n"),
            Output("axial_factor", "The same without eccentricity.", "1", "φ_0n"),
            Output("steel_ratio", "Volume of steel over the volume of masonry.", "1", "ρ"),
            Output("slenderness", "Slenderness for the factor.", "1", "β"),
            Output("other_capacity", "Load that the section carries in the other direction.", "kN", "N_ub"),
        ),
        formulas=(
            "N ≤ N_u = φ_n·f_n·b·h",
            "f_n = f + 2·(1 - 2·e/y)·ρ·f_y, y = h/2, f_y ≤ 320 MPa",
            "ρ = (a + b_n)·A_s/(a·b_n·s_n), A_s = π·d²/4",
            "φ_n = 1/{1 + 12·[e/h + √((1/φ_0n - 1)/12)]²}",
            "φ_0n = 1/[1 + (0.0015 + 0.45·ρ)·β²], β = γ_β·H_0/h ≤ 16",
            "e/h ≤ 0.17, 0.1 % ≤ ρ ≤ 1 %",
        ),
        assumptions=(
            "The wires of both directions are alike, and every mesh covers the whole section.",
            "The mesh lies in mortar of at least M7.5 with 2 mm of cover above and below it.",
        ),
        limitations=(
            SCOPE,
            "Where the member stands on plain masonry, check the local pressure there (mechanical/J-2101).",
            "The wires should be 3 to 4 mm thick; thicker ones make the joints too thick.",
        ),
        sources=(
            gb50003(
                "8.1.1 to 8.1.3, Appendix D.0.2",
                "Equations 8.1.2-1 to 8.1.2-3, D.0.2-1 and D.0.2-2, Table D.0.2 and the rules for the mesh.",
            ),
        ),
        related=(
            "mechanical/J-1001",
            "mechanical/J-1403",
            "mechanical/J-2001",
            "mechanical/J-3202",
            "mechanical/J-3203",
        ),
        formula=_formula,
    )
)
