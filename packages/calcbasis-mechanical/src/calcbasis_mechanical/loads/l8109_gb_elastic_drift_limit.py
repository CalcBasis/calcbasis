"""mechanical/L-8109 — elastic storey drift limit under the frequent earthquake, GB/T 50011 5.5.1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_seismic_sources import gb50011

CALC_ID = "mechanical/L-8109"

LIMIT = {
    "rc_frame": 550.0,
    "rc_frame_wall": 800.0,
    "rc_wall_tube_in_tube": 1000.0,
    "rc_frame_supported_storey": 1000.0,
    "steel": 250.0,
}

SOURCE = gb50011(
    "5.5.1, expression (5.5.1), Table 5.5.1",
    "Δu_e ≤ [θ_e] h under the frequent earthquake with all partial factors 1.0; [θ_e] = 1/550 reinforced "
    "concrete frames, 1/800 frame-shear wall, slab-column-wall and frame-core tube, 1/1000 shear wall and "
    "tube-in-tube, 1/1000 frame-supported storeys, 1/250 multi-storey and tall steel buildings.",
)


def _formula(v, ctx):
    denom = LIMIT[v["structure_type"]]
    theta = 1.0 / denom
    h = v["storey_height"]
    allowed = theta * h
    out = {"drift_ratio_limit": theta, "allowable_drift": allowed, "limit_denominator": denom}
    if v["storey_drift"] is not None:
        ratio = v["storey_drift"] / h
        out["drift_ratio"] = ratio
        out["utilisation"] = ratio / theta
        if ratio > theta:
            ctx.warn("drift_exceeded", f"Storey drift ratio 1/{1 / ratio:.0f} exceeds the limit 1/{denom:.0f}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Elastic drift ratio limit under the frequent earthquake (GB 50011)",
        version="1.0.0",
        summary=(
            "Limit of the elastic storey drift ratio under the frequent earthquake by GB/T 50011-2010 (2024 "
            "edition) Table 5.5.1 (1/550 to 1/1000 for concrete structures, 1/250 for steel), the allowable "
            "drift for the storey height, and the check of a computed drift."
        ),
        keywords=(
            "GB 50011",
            "drift ratio",
            "elastic drift",
            "弹性位移角限值",
            "层间变形验算",
            "多遇地震变形验算",
            "抗震",
        ),
        inputs=(
            Param(
                "structure_type",
                "rc_frame, rc_frame_wall (also slab-column-wall, frame-core tube), "
                "rc_wall_tube_in_tube, rc_frame_supported_storey or steel.",
                kind="choice",
                choices=tuple(LIMIT),
            ),  # fmt: skip
            Param("storey_height", "Storey height.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "storey_drift",
                "Largest elastic storey drift under the frequent earthquake (with torsion, partial factors 1.0).",
                unit="mm",
                symbol="Δu_e",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("drift_ratio_limit", "Elastic storey drift ratio limit.", "1", "[θ_e]"),
            Output("allowable_drift", "Allowable storey drift.", "mm", "[θ_e] h"),
            Output("drift_ratio", "Computed drift ratio.", "1", "Δu_e/h"),
            Output("utilisation", "Drift ratio over the limit.", "1", "θ/[θ_e]"),
            Output("limit_denominator", "Denominator of the limit.", "1", "1/[θ_e]", intermediate=True),
        ),
        formulas=(
            "Δu_e ≤ [θ_e] h",
            "[θ_e] = 1/550 frame, 1/800 frame-wall, 1/1000 wall and frame-supported storey (concrete); 1/250 steel",
        ),
        assumptions=("Drift from the frequent earthquake with partial factors 1.0, torsion included.",),
        limitations=(
            "For tall buildings deforming mainly in bending, the overall bending part may be deducted from Δu_e "
            "before the check; that is the analyst's step.",
            "The rare-earthquake elasto-plastic drift check (5.5.2 to 5.5.5) is not covered.",
        ),
        sources=(SOURCE,),
        related=("mechanical/L-8101",),
        formula=_formula,
    )
)
