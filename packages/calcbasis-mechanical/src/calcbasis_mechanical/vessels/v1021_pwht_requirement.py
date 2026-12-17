"""mechanical/V-1021 — whether post-weld heat treatment is required (GB/T 150.4, 8.2.2)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1021"

GB1504 = Source(
    title="GB 150.4-2011 压力容器 第4部分：制造、检验和验收, 8.2 焊后热处理",
    license_status="method_cited",
    note="Clause 8.2.2 and its table of joint thicknesses were read in the public copy of the standard at "
    "law.resource.org (the draft submitted for approval) and are restated here by steel group in this "
    "project's own wording: post-weld heat treatment is required above the listed joint thickness, where "
    "the drawing notes stress corrosion, and for carbon and low-alloy steel vessels holding media of extreme "
    "or high toxicity. For austenitic and duplex stainless steels the standard leaves it to the design "
    "documents. The 2024 edition, ASME UCS-56 and EN 13445-4 clause 10 were not read and are not included.",
)

# steel group -> (thickness above which PWHT is required, thickness with preheat >= 100 degC, low-temperature
# threshold in degC below which any thickness needs PWHT); thickness 0 means any thickness
GROUPS = {
    "carbon_q345r_q370r": (32.0, 38.0, None),
    "07mnmovr_07mnnivdr_12mnnivr": (32.0, 38.0, None),
    "16mndr": (32.0, 32.0, None),
    "20mnmod": (20.0, 20.0, -30.0),
    "15mnnidr_09mnnidr": (20.0, 20.0, -45.0),
    "18mnmonbr_13mnnimor_20mnmo": (0.0, 0.0, None),
    "chromium_molybdenum": (0.0, 0.0, None),
    "s11306_s11348": (10.0, 10.0, None),
    "08ni3dr": (0.0, 0.0, None),
    "austenitic_or_duplex_stainless": (None, None, None),
}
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
        reasons.append("stress corrosion noted on the drawing")
    if not stainless and v["toxicity"] in ("extreme", "high"):
        reasons.append("carbon or low-alloy steel vessel for a medium of extreme or high toxicity")
    out = {"pwht_required": 1.0 if reasons else 0.0}
    if not stainless:
        out["thickness_limit"] = limit
    if reasons:
        ctx.warn("pwht_reasons", "Post-weld heat treatment is required: " + "; ".join(reasons) + ".")
    elif stainless:
        ctx.warn(
            "stainless_by_design_documents",
            "For austenitic and duplex stainless steels the standard leaves heat treatment to the design "
            "documents; normally none is applied.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Post-weld heat treatment requirement (GB/T 150.4)",
        version="1.0.0",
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
                "Thickness of the welded joint.",
                unit="mm",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("preheat", "Preheat before welding.", kind="choice", choices=PREHEAT),
            Param("toxicity", "Toxicity class of the medium.", kind="choice", choices=TOXICITY),
            Param("stress_corrosion", "Whether the drawing notes stress corrosion.", kind="choice", choices=CORROSION),
            Param(
                "design_temperature",
                "Design temperature (needed for 20MnMoD and the 15MnNiDR / 09MnNiDR group).",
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
            "PWHT required if δ > δ_lim(steel, preheat, T), or stress corrosion, or toxic medium in carbon or low-alloy steel",
        ),
        assumptions=("The joint thickness is taken as the standard defines it for the joint type.",),
        limitations=(
            "Heat treatment after cold forming, holding temperatures and times are not covered.",
            "GB/T 150.4-2011 only; ASME UCS-56 and EN 13445-4 are not included.",
        ),
        sources=(GB1504,),
        related=("mechanical/V-1022", "mechanical/V-1019", "mechanical/V-1005"),
        formula=_formula,
    )
)
