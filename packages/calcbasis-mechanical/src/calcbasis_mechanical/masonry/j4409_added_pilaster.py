"""mechanical/J-4409 — masonry wall strengthened with new masonry pilasters (GB 50702)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    MASONRY,
    MORTAR_FACTOR,
    MORTAR_RANGE,
    OLD_STRENGTH,
    SLENDERNESS_FACTOR,
    STRENGTHENING_SCOPE,
    buckling,
    gb50003,
    gb50702,
    scope_error,
    wrong,
)

CALC_ID = "mechanical/J-4409"


def _formula(v, ctx):
    wide, wall, rib, out = v["flange_width"], v["wall_thickness"], v["pilaster_width"], v["projection"]
    if rib > wide:
        raise wrong(CALC_ID, "the pilaster is wider than the wall that belongs to it.", "Check flange_width.")
    if v["mortar"] == "fresh":
        raise scope_error(CALC_ID, "the pilaster carries only after its mortar has hardened.", "Choose another mortar.")
    both = v["faces"] == "both"
    # rectangles as width, depth and distance of their centre from the face y = 0
    parts = [(wide, wall, wall / 2.0), (rib, out, wall + out / 2.0)] + ([(rib, out, -out / 2.0)] if both else [])
    area = sum(b * d for b, d, _ in parts)
    centre = sum(b * d * y for b, d, y in parts) / area
    second = sum(b * d**3 / 12.0 + b * d * (y - centre) ** 2 for b, d, y in parts)
    thick = 3.5 * math.sqrt(second / area)
    flat = centre + out if both else centre
    edge = flat if v["side"] == "wall" or both else wall + out - centre
    e = v["eccentricity"]
    if e > 0.6 * edge * (1.0 + 1e-9):
        raise scope_error(CALC_ID, f"the eccentricity is above 0.6·y = {0.6 * edge:.4g} mm.", "Use a deeper pilaster.")
    ratio = 1000.0 * v["effective_height"] / thick
    factor = buckling(SLENDERNESS_FACTOR[v["masonry"]] * ratio, e / thick, MORTAR_FACTOR[v["mortar"]])[0]
    old, new = wide * wall, area - wide * wall
    resistance = factor * (v["strength"] * old + 0.8 * v["new_strength"] * new) / 1000.0
    if v["force"] > resistance * (1.0 + 1e-9):
        ctx.warn("overloaded", "The force is larger than the resistance.")
    return {
        "utilization": v["force"] / resistance,
        "resistance": resistance,
        "slenderness": ratio,
        "old_slenderness": 1000.0 * v["effective_height"] / wall,
        "factor": factor,
        "equivalent_thickness": thick,
        "centroid": flat,
        "old_area": old,
        "new_area": new,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Masonry wall strengthened with new masonry pilasters (GB 50702)",
        version="1.0.0",
        summary="Compression and slenderness of a masonry wall with new masonry pilasters on one or both faces.",
        keywords=(
            "pilaster",
            "buttress",
            "T section",
            "slenderness ratio",
            "扶壁柱",
            "增设扶壁柱",
            "壁柱加固",
            "高厚比",
            "折算厚度",
            "masonry strengthening",
            "retrofit",
            "GB 50702",
            "砌体加固",
            "加固",
        ),
        inputs=(
            Param(
                "force",
                "Design axial force on the wall that belongs to one pilaster.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity",
                "Eccentricity of the force from the centroid of the new section.",
                unit="mm",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="central load",
                hard_min=0.0,
            ),
            Param(
                "side",
                "Where the force acts: at the side of the wall or of the pilaster. It counts for a pilaster on one face.",
                kind="choice",
                choices=("wall", "pilaster"),
                required=False,
                default="wall",
                default_reason="load of the wall",
            ),
            Param(
                "flange_width",
                "Length of wall that works with one pilaster (4.2.8 of GB 50003), at most their spacing.",
                unit="mm",
                symbol="b_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness of the old wall.",
                unit="mm",
                symbol="t_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pilaster_width",
                "Width of the pilaster along the wall.",
                unit="mm",
                symbol="b_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "projection",
                "Projection of the pilaster from the wall, on each face where there is one.",
                unit="mm",
                symbol="d_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "faces",
                "one or both: faces of the wall with a pilaster.",
                kind="choice",
                choices=("one", "both"),
                required=False,
                default="one",
                default_reason="pilaster on one face",
            ),
            Param(
                "effective_height",
                "Effective height of the wall (mechanical/J-1403).",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            OLD_STRENGTH,
            Param(
                "new_strength",
                "Design compressive strength of the new masonry (mechanical/J-1001).",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            MASONRY,
            MORTAR_RANGE,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("resistance", "Axial resistance of the strengthened wall.", "kN", "N_R"),
            Output(
                "slenderness",
                "Height to thickness ratio with the new pilasters, to compare with the limit in mechanical/J-1401.",
                "1",
                "β",
            ),
            Output("old_slenderness", "The same without them.", "1", "β_0"),
            Output("factor", "Factor for slenderness and eccentricity.", "1", "φ"),
            Output("equivalent_thickness", "Equivalent thickness of the new section.", "mm", "h_T"),
            Output(
                "centroid",
                "Distance of the centroid from the face of the wall without a pilaster, or from the outer face of one pilaster.",
                "mm",
                "y_1",
            ),
            Output("old_area", "Area of the old masonry.", "mm**2", "A_m0"),
            Output("new_area", "Area of the new masonry.", "mm**2", "A_m"),
        ),
        formulas=(
            "N_R = φ·(f_m0·A_m0 + 0.8·f_m·A_m)",
            "β = H_0/h_T, h_T = 3.5·√(I/A)",
            "φ = 1/(1 + 12·(e/h_T + √((1/φ_0 - 1)/12))²)",
            "φ_0 = 1/(1 + α·(γ_β·β)²)",
            "U = N/N_R",
        ),
        assumptions=(
            "The new pilasters are tied to the wall with bars or toothing, so that the section works as one.",
            "The strength of the new masonry counts with 0.8, because it starts to carry later than the wall.",
        ),
        limitations=(
            STRENGTHENING_SCOPE,
            "Only for zones of intensity 6 or less.",
            "The mortar for the slenderness is the weaker one of the wall and the pilaster.",
        ),
        sources=(
            gb50702("11.1.1 to 11.1.4", "Equations 11.1.3 and 11.1.4."),
            gb50003("5.1.1, 5.1.2, 5.1.5, D.0.1", "Slenderness, limit of the eccentricity and factor φ."),
        ),
        related=(
            "mechanical/J-1305",
            "mechanical/J-1401",
            "mechanical/J-1402",
            "mechanical/J-2003",
            "mechanical/J-4401",
        ),
        formula=_formula,
    )
)
