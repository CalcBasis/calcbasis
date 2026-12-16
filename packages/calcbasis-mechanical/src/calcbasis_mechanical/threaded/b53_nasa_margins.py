"""mechanical/B-53 — margins of safety of a preloaded bolt (NASA-STD-5020)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Check, Output, Param, register

from ._common import NASA_STD_5020

_EXPONENTS = {"body": (2.5, 1.5), "threads": (1.2, 2.0)}


def _formula(v, ctx):
    ff, fs_u = v["fitting_factor"], v["ultimate_factor"]
    p_tl = v["limit_tensile_load"]
    n_phi = v["load_introduction_factor"] * v["stiffness_factor"]
    p_max = v["max_preload"]
    p_tu_allow = v["allowable_ultimate_tensile_load"]
    if p_max >= p_tu_allow:
        raise CalcError(
            "out_of_scope",
            "mechanical/B-53 does not apply to these inputs: max_preload is not smaller than "
            "allowable_ultimate_tensile_load, so the bolt would break while being tightened. No result is returned.",
            hint="Check the preload range (mechanical/B-52) and the allowable load of the fastener.",
        )
    # Applied load at which the joint separates, and at which the still-clamped bolt reaches its allowable.
    separation_load = p_max / (1.0 - n_phi)
    rupture_load = (p_tu_allow - p_max) / n_phi
    ultimate_capacity = p_tu_allow if separation_load < rupture_load else rupture_load
    design_tension = ff * fs_u * p_tl
    out = {
        "ultimate_tension_margin": ultimate_capacity / design_tension - 1.0,
        "separation_margin": v["min_preload"] / (ff * v["separation_factor"] * p_tl) - 1.0,
        "separation_load": separation_load,
        "ultimate_tensile_capacity": ultimate_capacity,
        "design_ultimate_tensile_load": design_tension,
        "bolt_load_at_limit": max(p_max + n_phi * p_tl, p_tl),
    }
    p_ty_allow, fs_y = v["allowable_yield_tensile_load"], v["yield_factor"]
    if (p_ty_allow is None) != (fs_y is None):
        raise CalcError(
            "missing_input",
            "mechanical/B-53 needs allowable_yield_tensile_load and yield_factor together for the yield margin.",
            hint="Give both, or neither to skip the yield check.",
        )
    if p_ty_allow is not None:
        if p_max >= p_ty_allow:
            ctx.warn(
                "preload_above_yield_allowable",
                "max_preload is not smaller than allowable_yield_tensile_load: the bolt may yield during "
                "tightening. The yield margin is reported as −1.",
            )
            out["yield_tension_margin"] = -1.0
        else:
            yield_load = (p_ty_allow - p_max) / n_phi
            yield_capacity = p_ty_allow if separation_load < yield_load else yield_load
            out["yield_tension_margin"] = yield_capacity / (ff * fs_y * p_tl) - 1.0
    p_sl, p_su_allow = v["limit_shear_load"], v["allowable_ultimate_shear_load"]
    if p_sl is not None:
        missing = [
            name
            for name, value in (("allowable_ultimate_shear_load", p_su_allow), ("shear_plane", v["shear_plane"]))
            if value is None
        ]
        if missing:
            raise CalcError(
                "missing_input",
                "mechanical/B-53 needs " + " and ".join(missing) + " when limit_shear_load is given.",
                hint="shear_plane says whether the full-diameter body or the thread lies in the shear plane; the "
                "allowable shear load must belong to that section.",
                details={"missing": missing},
            )
        design_shear = ff * fs_u * p_sl
        a, b = _EXPONENTS[v["shear_plane"]]
        out["ultimate_shear_margin"] = p_su_allow / design_shear - 1.0
        out["interaction_sum"] = (design_shear / p_su_allow) ** a + (design_tension / p_tu_allow) ** b
        out["design_ultimate_shear_load"] = design_shear
    failed = sorted(name for name, value in out.items() if name.endswith("_margin") and value < 0.0)
    if out.get("interaction_sum", 0.0) > 1.0:
        failed.append("interaction_sum")
    if failed:
        ctx.warn(
            "check_not_met",
            "Not met: " + ", ".join(failed) + ". A margin of safety below 0, or an interaction sum above 1, does "
            "not satisfy the standard.",
        )
    return out


register(
    Calculation(
        id="mechanical/B-53",
        name="Bolt margins of safety (NASA-STD-5020)",
        version="1.1.0",
        summary=(
            "Margins of safety of a preloaded bolt by NASA-STD-5020: ultimate and yield tension (deciding whether "
            "the joint separates before the bolt reaches its allowable, and counting preload only when it does "
            "not), joint separation with the minimum preload, ultimate shear, and the tension–shear interaction. "
            "Loads are limit loads multiplied by the fitting factor and the factors of safety. Preloads come "
            "from mechanical/B-52."
        ),
        keywords=(
            "NASA-STD-5020",
            "margin of safety",
            "fitting factor",
            "factor of safety",
            "joint separation",
            "ultimate margin",
            "yield margin",
            "tension shear interaction",
            "spaceflight fastener",
            "安全裕度",
            "接头分离",
            "航天紧固件",
        ),  # fmt: skip
        inputs=(
            Param(
                "limit_tensile_load",
                "Limit (maximum expected) external tensile load on the bolt.",
                unit="N",
                symbol="P_tL",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_ultimate_tensile_load",
                "Allowable ultimate tensile load of the fastener (weakest of bolt, nut or insert).",
                unit="N",
                symbol="P_tu,allow",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "max_preload",
                "Maximum preload, from mechanical/B-52.",
                unit="N",
                symbol="P_p,max",
                hard_min=0.0,
            ),
            Param(
                "min_preload",
                "Minimum preload, from mechanical/B-52.",
                unit="N",
                symbol="P_p,min",
                hard_min=0.0,
            ),
            Param(
                "stiffness_factor",
                "Stiffness factor φ = k_b / (k_b + k_c): the share of an external load that the bolt takes "
                "(hosted mechanical/B-04, or measured).",
                unit="1",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                range_reason="A share of the load: k_b / (k_b + k_c) cannot exceed 1.",
            ),
            Param(
                "load_introduction_factor",
                "Load-introduction factor n: 1 when the load enters under the head and nut, smaller when it enters "
                "inside the clamped parts.",
                unit="1",
                symbol="n",
                default=1.0,
                default_reason="Load introduced at the outer faces: the largest bolt load.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "fitting_factor",
                "Fitting factor FF. No default: the standard requires at least 1.15 unless the joint analysis is "
                "verified by test or the load paths are redundant.",
                unit="1",
                symbol="FF",
                hard_min=1.0,
            ),
            Param(
                "ultimate_factor",
                "Ultimate factor of safety. No default: set by the programme.",
                unit="1",
                symbol="FS_u",
                hard_min=1.0,
            ),
            Param(
                "separation_factor",
                "Factor of safety for joint separation. No default: set by the programme and by whether the "
                "joint is separation-critical.",
                unit="1",
                symbol="FS_sep",
                hard_min=1.0,
            ),
            Param(
                "yield_factor",
                "Yield factor of safety. Optional: needed with allowable_yield_tensile_load for the yield margin.",
                unit="1",
                symbol="FS_y",
                required=False,
                hard_min=1.0,
            ),
            Param(
                "allowable_yield_tensile_load",
                "Allowable yield tensile load. Optional. If not specified for the fastener, the standard takes "
                "the ultimate allowable times the ratio of yield to ultimate strength.",
                unit="N",
                symbol="P_ty,allow",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "limit_shear_load",
                "Limit external shear load on the bolt per shear plane. Optional.",
                unit="N",
                symbol="P_sL",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_ultimate_shear_load",
                "Allowable ultimate shear load per shear plane, for the section in the shear plane. Needed with "
                "limit_shear_load.",
                unit="N",
                symbol="P_su,allow",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_plane",
                "body: the full-diameter shank lies in the shear plane. threads: the thread does. Needed with "
                "limit_shear_load; it sets the interaction exponents.",
                kind="choice",
                choices=("body", "threads"),
                required=False,
            ),
        ),  # fmt: skip
        checks=(
            Check(
                "stiffness_product",
                "hard",
                "load_introduction_factor × stiffness_factor must be smaller than 1",
                lambda v: v["load_introduction_factor"] * v["stiffness_factor"] < 1.0,
                hint="stiffness_factor is k_b / (k_b + k_c), always below 1.",
            ),
            Check(
                "preload_order",
                "hard",
                "min_preload must not be larger than max_preload",
                lambda v: v["min_preload"] <= v["max_preload"],
                hint="Take both from mechanical/B-52.",
            ),
        ),
        outputs=(
            Output("ultimate_tension_margin", "Margin of safety on ultimate tension.", "1", "MS_u"),
            Output("yield_tension_margin", "Margin of safety on yield in tension.", "1", "MS_y"),
            Output("separation_margin", "Margin of safety on joint separation.", "1", "MS_sep"),
            Output("ultimate_shear_margin", "Margin of safety on ultimate shear.", "1", "MS_su"),
            Output("interaction_sum", "Tension–shear interaction at ultimate; must not exceed 1.", "1"),
            Output(
                "separation_load",
                "External load that separates the joint at maximum preload.",
                "N",
                "P'_sep",
                intermediate=True,
            ),
            Output(
                "ultimate_tensile_capacity",
                "External load the bolt can carry at ultimate: the allowable itself if the joint separates "
                "first, otherwise reduced by the preload.",
                "N",
                intermediate=True,
            ),
            Output("design_ultimate_tensile_load", "FF · FS_u · limit tensile load.", "N", "P_tu", intermediate=True),
            Output("design_ultimate_shear_load", "FF · FS_u · limit shear load.", "N", "P_su", intermediate=True),
            Output(
                "bolt_load_at_limit",
                "Bolt tension at limit load with maximum preload (the external load itself once separated).",
                "N",
                "P_tb",
                intermediate=True,
            ),
        ),  # fmt: skip
        formulas=(
            "P'_sep = P_p,max / (1 − n · φ),   P'_tu = (P_tu,allow − P_p,max) / (n · φ)",
            "MS_u = P_tu,allow / (FF · FS_u · P_tL) − 1 if P'_sep < P'_tu, else MS_u = P'_tu / (FF · FS_u · P_tL) − 1",
            "MS_y: the same with P_ty,allow and FS_y",
            "MS_sep = P_p,min / (FF · FS_sep · P_tL) − 1",
            "MS_su = P_su,allow / (FF · FS_u · P_sL) − 1",
            "(P_su / P_su,allow)^a + (P_tu / P_tu,allow)^b ≤ 1;   body: a = 2.5, b = 1.5;   threads: a = 1.2, b = 2",
            "P_tb = P_p,max + n · φ · P_tL",
        ),
        assumptions=(
            "Concentric joint with the external tension along the bolt axis; linear stiffness until separation.",
            "Preload is left out of the interaction check at ultimate, as the standard allows.",
            "No bending in the bolt.",
        ),
        limitations=(
            "The factors of safety, the fitting factor and the allowable loads are inputs; the standard's tables "
            "and its rules for choosing them are not applied here.",
            "No bending term in the interaction, no joint-slip check (hosted mechanical/B-06), no fatigue or "
            "fracture check, no thread shear-out (mechanical/B-07, B-27).",
            "Pure shear joints with no external tension are outside this calculation.",
        ),
        sources=(NASA_STD_5020,),
        related=("mechanical/B-52", "mechanical/B-05", "mechanical/B-18", "mechanical/B-07"),
        formula=_formula,
    )
)
