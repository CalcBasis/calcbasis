"""mechanical/K-2101 — welded joint of a crane under bending, shear and axial force (IS 807)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import INDIAN, STATICS, is807, optional_zero, positive

CALC_ID = "mechanical/K-2101"


def _formula(v, ctx):
    inertia, depth = 1e4 * v["weld_inertia"], v["point_distance"]
    area = 1e2 * v["weld_area"]
    bending = 1e6 * v["moment"] * depth / inertia
    axial = 1e3 * v["axial_force"] / area
    normal = bending + axial
    static, throat = v["first_moment"], v["throat"]
    if (static is None) != (throat is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the shear flow needs first_moment and throat.",
            hint="Give both, or none for the mean shear stress.",
        )
    if static is not None:
        shear = 1e3 * v["shear_force"] * 1e3 * static / (inertia * throat)
    else:
        shear = 1e3 * v["shear_force"] / (1e2 * v["shear_area"] if v["shear_area"] is not None else area)
    combined = math.sqrt(normal**2 + 2.0 * shear**2)
    if combined == 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the joint has no load.", hint="Enter a moment or a force.")
    allowed = v["allowable_stress"]
    use = combined / allowed
    if use > 1.0 + 1e-9:
        ctx.warn("weld_overstressed", "The weld stress is above the allowable stress.")
    return {
        "utilization": 100.0 * use,
        "combined_stress": combined,
        "normal_stress": normal,
        "bending_stress": bending,
        "axial_stress": axial,
        "shear_stress": shear,
        "allowable_shear": allowed / math.sqrt(2.0),
        "shear_utilization": 100.0 * shear * math.sqrt(2.0) / allowed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Welded joint of a crane girder: combined stress",
        version="1.0.0",
        summary="Stress in the welds of a crane joint from bending moment, shear force and axial force, with the combined stress check of IS 807 for butt and fillet welds.",
        keywords=(
            "crane weld stress",
            "combined stress weld sqrt(sigma^2 + 2 tau^2)",
            "fillet weld throat crane girder",
            "web to flange weld shear flow",
            "IS 807 clause 15",
            "起重机焊缝强度",
            "焊缝复合应力",
            "翼缘 腹板 连接焊缝 剪应力",
        ),
        inputs=(
            positive("allowable_stress", "Basic allowable stress of the load case.", "MPa", "σ_a"),
            optional_zero("moment", "Bending moment in the joint.", "kN*m", "M", "no moment"),
            optional_zero("shear_force", "Shear force in the joint.", "kN", "V", "no shear force"),
            optional_zero("axial_force", "Axial force in the joint.", "kN", "N", "no axial force"),
            positive(
                "weld_inertia",
                "Moment of inertia of the weld throats, folded into the plane of the joint. For a weld along the girder: of the girder.",
                "cm**4",
                "I",
            ),
            positive("weld_area", "Area of all throats.", "cm**2", "A_w"),
            positive("point_distance", "Distance of the weld point from the neutral axis.", "mm", "y"),
            positive(
                "shear_area",
                "Throat area of the welds that carry the shear force. Empty: all throats.",
                "cm**2",
                "A_s",
                required=False,
            ),
            positive(
                "first_moment",
                "First moment of area outside the weld line, for the shear flow.",
                "cm**3",
                "S",
                required=False,
            ),
            positive("throat", "Sum of the throats at the weld line, for the shear flow.", "mm", "a", required=False),
        ),
        outputs=(
            Output("utilization", "Combined stress over allowable stress.", "percent", "η"),
            Output("combined_stress", "Combined stress in the weld.", "MPa", "σ_v"),
            Output("normal_stress", "Stress from moment and axial force.", "MPa", "σ"),
            Output("bending_stress", "Part from the moment.", "MPa", "σ_b"),
            Output("axial_stress", "Part from the axial force.", "MPa", "σ_n"),
            Output("shear_stress", "Shear stress in the weld.", "MPa", "τ"),
            Output("allowable_shear", "Allowable shear stress of the weld.", "MPa", "τ_wa"),
            Output("shear_utilization", "Shear stress over allowable shear stress.", "percent", "η_τ"),
        ),
        formulas=(
            "σ_b = M·y/I, σ_n = N/A_w, σ = σ_b + σ_n",
            "τ = V·S/(I·a) with S and a, otherwise τ = V/A_s",
            "σ_v = √(σ² + 2·τ²), η = σ_v/σ_a",
            "τ_wa = σ_a/√2, η_τ = τ/τ_wa",
        ),
        assumptions=(
            "Elastic stresses. The throats are folded into the plane of the joint.",
            "Moment and axial force act in the same direction at the point.",
        ),
        limitations=(
            INDIAN,
            "The largest bending stress and the largest shear stress are often at different points. Check the end of the flange weld and the end of the web weld.",
            "Fatigue, weld size limits and the plates next to the weld are separate checks.",
            "A wheel load on the rail above the weld adds stress. Use the page on wheel load below the rail.",
        ),
        sources=(
            is807("15.1, 15.2, table 16", "Stresses in welded joints, combined stress and allowable stresses."),
            STATICS,
        ),
        related=(
            "mechanical/K-2002",
            "mechanical/K-3101",
            "mechanical/K-2201",
        ),
        formula=_formula,
    )
)
