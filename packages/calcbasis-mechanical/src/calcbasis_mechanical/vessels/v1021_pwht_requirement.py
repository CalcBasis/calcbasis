"""mechanical/V-1021 — whether post-weld heat treatment is required (GB/T 150.4, 8.4)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1021"

GB1504 = Source(
    title="GB/T 150.4-2024 压力容器 第4部分：制造、检验和验收, 8.4 焊后热处理",
    license_status="method_cited",
    note="Clauses 8.4.2 to 8.4.6 and Table 4 were read on 2026-12-24 in the official online reading copy at "
    "openstd.samr.gov.cn and are restated here by steel group in this project's own wording: post-weld heat treatment "
    "is required above the listed thickness, where the design documents note stress corrosion, and for non-alloy and "
    "low-alloy steel vessels holding media of extreme toxicity. Austenitic and duplex stainless steels need none "
    "unless the design documents ask for it. ASME UCS-56 and EN 13445-4 clause 10 were not read and are not "
    "included.",
)

# steel group -> (thickness above which PWHT is required, thickness with preheat >= 100 degC, low-temperature
# threshold in degC below which any thickness needs PWHT); thickness 0 means any thickness
GROUPS = {
    "carbon_q345r_q370r_q420r": (32.0, 38.0, None),
    "q490r_12mnnivr_08mnnimovd_10ni3movd": (32.0, 38.0, None),
    "16mndr": (25.0, 25.0, None),
    "20mnmod": (20.0, 20.0, -30.0),
    "09mnnidr_15mnninbdr": (20.0, 20.0, -45.0),
    "20mnmo_13mnnimor_18mnmonbr": (0.0, 0.0, None),
    "chromium_molybdenum": (0.0, 0.0, None),
    "08ni3dr": (0.0, 0.0, None),
    "ferritic_s11306_s11348_s11972": (10.0, 10.0, None),
    "austenitic_or_duplex_stainless": (None, None, None),
}
# the rule for media of extreme toxicity is for non-alloy and low-alloy steels only
HIGH_ALLOY = ("ferritic_s11306_s11348_s11972", "austenitic_or_duplex_stainless")
TOXICITY = ("extreme", "high", "moderate", "mild_or_none")
PREHEAT = ("below_100_degC", "100_degC_or_more")
CORROSION = ("stress_corrosion_noted", "none_noted")


def thickness_limit(group: str, preheat: str, design_temperature: float | None, calc_id: str) -> float | None:
    """Joint thickness above which PWHT is required (0 for any thickness, None if not set by thickness)."""
    plain, preheated, cold = GROUPS[group]
    if plain is None:
        return None
    if cold is not None:
        if design_temperature is None:
            raise CalcError(
                "missing_input",
                f"{calc_id}: this low-temperature steel needs design_temperature.",
                hint=f"Below {cold:g} °C the standard requires heat treatment at any thickness.",
            )
        if design_temperature < cold:
            return 0.0
    return preheated if preheat == "100_degC_or_more" else plain


def _formula(v, ctx):
    group, t = v["steel_group"], v["joint_thickness"]
    limit = thickness_limit(group, v["preheat"], v["design_temperature"], CALC_ID)
    stainless = limit is None
    reasons = []
    if not stainless and t > limit:
        reasons.append("any thickness of this steel" if limit == 0.0 else f"joint thicker than {limit:g} mm")
    if v["stress_corrosion"] == "stress_corrosion_noted":
        reasons.append("stress corrosion noted in the design documents")
    if group not in HIGH_ALLOY and v["toxicity"] == "extreme":
        reasons.append("non-alloy or low-alloy steel vessel for a medium of extreme toxicity")
    out = {"pwht_required": 1.0 if reasons else 0.0}
    if not stainless:
        out["thickness_limit"] = limit
    if reasons:
        ctx.warn("pwht_reasons", "Post-weld heat treatment is required: " + "; ".join(reasons) + ".")
    elif stainless:
        ctx.warn(
            "stainless_by_design_documents",
            "Austenitic and duplex stainless steels need no post-weld heat treatment unless the design documents "
            "ask for it.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Post-weld heat treatment requirement (GB/T 150.4)",
        version="2.0.0",
        summary=(
            "Tells whether GB/T 150.4 requires post-weld heat treatment of a vessel joint, from the steel "
            "group, the joint thickness, preheat, design temperature, stress corrosion and the toxicity of the "
            "medium, and gives the thickness limit that applies."
        ),
        keywords=(
            "post-weld heat treatment",
            "PWHT requirement",
            "PWHT thickness limit",
            "stress relief",
            "GB 150 heat treatment",
            "焊后热处理",
            "消除应力热处理",
            "热处理厚度界限",
            "是否需要热处理",
        ),
        inputs=(
            Param(
                "steel_group",
                "Steel group of the joint (the more demanding one for dissimilar steels).",
                kind="choice",
                choices=tuple(GROUPS),
            ),
            Param(
                "joint_thickness",
                "Post-weld heat treatment thickness of the joint: the plate thickness for a full-penetration butt "
                "joint of equal plates, the thinner one for unequal plates, the throat for a fillet weld, the base "
                "plate only for clad plate; clause 8.4.2 has the other joint types.",
                unit="mm",
                symbol="δ_PWHT",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("preheat", "Preheat before welding.", kind="choice", choices=PREHEAT),
            Param("toxicity", "Toxicity class of the medium.", kind="choice", choices=TOXICITY),
            Param(
                "stress_corrosion",
                "Whether the design documents note stress corrosion.",
                kind="choice",
                choices=CORROSION,
            ),
            Param(
                "design_temperature",
                "Design temperature (needed for 20MnMoD and the 09MnNiDR / 15MnNiNbDR group).",
                unit="degC",
                symbol="T",
                required=False,
                hard_min=-196.0,
                hard_max=700.0,
            ),
        ),
        outputs=(
            Output("pwht_required", "1 if post-weld heat treatment is required, 0 if not.", "1", "n_PWHT"),
            Output("thickness_limit", "Joint thickness above which it is required (0: any thickness).", "mm", "δ_lim"),
        ),
        formulas=(
            "PWHT required if δ_PWHT > δ_lim(steel, preheat, T), or stress corrosion, or extremely toxic medium in non-alloy or low-alloy steel",
        ),
        assumptions=("The joint thickness is taken as clause 8.4.2 defines it for the joint type.",),
        limitations=(
            "Heat treatment after forming, holding temperatures and times are not covered.",
            "A weld must be heat treated without causing reheat cracks; other standards or the design documents may ask "
            "for heat treatment where this rule does not.",
            "GB/T 150.4-2024 only; ASME UCS-56 and EN 13445-4 are not included.",
        ),
        sources=(GB1504,),
        related=("mechanical/V-1022", "mechanical/V-1019", "mechanical/V-1005"),
        formula=_formula,
    )
)
