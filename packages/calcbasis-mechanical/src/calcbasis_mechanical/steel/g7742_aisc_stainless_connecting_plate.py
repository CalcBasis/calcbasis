"""mechanical/G-7742 — stainless steel connecting plate, AISC 370-25 section J4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7742"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    fy, fu = v["yield_strength"], v["tensile_strength"]
    if fu <= fy:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tensile strength is not above the yield stress. No result is returned.",
            hint="Exchange the two values.",
        )
    checks = {}
    pairs = (("gross_tension_area", "effective_tension_area"), ("gross_shear_area", "net_shear_area"))
    for big, small in pairs:
        if v[big] is not None and v[small] is not None and v[small] > v[big]:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: {small} is above {big}. No result is returned.", hint="Check the areas."
            )
    if v["gross_tension_area"] is not None:
        checks["tension_yield"] = (fy * v["gross_tension_area"] / 1e3, 0.90, 1.67)
    if v["effective_tension_area"] is not None:
        checks["tension_rupture"] = (fu * v["effective_tension_area"] / 1e3, 0.75, 2.0)
    block = v["block_tension_area"] is not None
    if not block:
        if v["gross_shear_area"] is not None:
            checks["shear_yield"] = (0.72 * fy * v["gross_shear_area"] / 1e3, 0.90, 1.67)
        if v["net_shear_area"] is not None:
            checks["shear_rupture"] = (0.60 * fu * v["net_shear_area"] / 1e3, 0.75, 2.0)
    else:
        if v["gross_shear_area"] is None or v["net_shear_area"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: block shear needs the gross and the net shear area. No result is returned.",
                hint="Enter gross_shear_area and net_shear_area of the failure path.",
            )
        pull = (1.0 if v["tension_stress"] == "uniform" else 0.5) * fu * v["block_tension_area"]
        cut = min(0.60 * fu * v["net_shear_area"], 0.72 * fy * v["gross_shear_area"])
        checks["block_shear"] = ((cut + pull) / 1e3, 0.75, 2.0)
    if not checks:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: no area was given. No result is returned.",
            hint="Enter the areas for tension, shear or block shear.",
        )
    out = {name: phi * value for name, (value, phi, _) in checks.items()}
    out["design_strength"] = min(out.values())
    out["allowable_strength"] = min(value / omega for value, _, omega in checks.values())
    if v["force"] is not None:
        out["use"] = v["force"] / out["design_strength"]
        if out["use"] > 1.0:
            ctx.warn("strength_exceeded", "The factored force is above the design strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stainless steel connecting plate: tension, shear and block shear (AISC 370-25)",
        version="1.0.0",
        summary="Strength of a stainless steel plate, gusset or angle at a connection: yielding and rupture in tension and in shear, and block shear, ANSI/AISC 370-25 section J4.",
        keywords=(
            "AISC 370",
            "stainless steel connection",
            "不锈钢连接 美标",
            "stainless block shear",
            "stainless gusset plate strength",
            "stainless shear yielding plate",
            "stainless net section rupture plate",
            "AISC 370 J4",
            "stainless connection plate",
            "不锈钢 块状剪切",
            "不锈钢 节点板 强度",
            "不锈钢 连接板",
        ),
        inputs=(
            Param("yield_strength", "Specified minimum yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param("tensile_strength", "Specified minimum tensile strength.", unit="MPa", symbol="F_u", **_POS),
            Param("gross_tension_area", "Gross area in tension.", unit="mm^2", symbol="A_g", required=False, **_POS),
            Param(
                "effective_tension_area",
                "Effective net area in tension.",
                unit="mm^2",
                symbol="A_e",
                required=False,
                **_POS,
            ),
            Param(
                "gross_shear_area",
                "Gross area in shear. For block shear: of the failure path.",
                unit="mm^2",
                symbol="A_gv",
                required=False,
                **_POS,
            ),
            Param(
                "net_shear_area",
                "Net area in shear, holes deducted.",
                unit="mm^2",
                symbol="A_nv",
                required=False,
                **_POS,
            ),
            Param(
                "block_tension_area",
                "Block shear: net area in tension across the force. The shear areas then belong to the block, and shear alone is not checked.",
                unit="mm^2",
                symbol="A_nt",
                required=False,
                **_POS,
            ),
            Param(
                "tension_stress",
                "Block shear: uniform or nonuniform tension stress. nonuniform: for example a beam end with two lines of bolts.",
                kind="choice",
                choices=("uniform", "nonuniform"),
                default="uniform",
                default_reason="Gussets and most angles.",
            ),
            Param("force", "Factored force (LRFD).", unit="kN", symbol="R_u", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("design_strength", "Least design strength of the checks, LRFD.", "kN", "φ·R_n"),
            Output("allowable_strength", "Least allowable strength of the checks, ASD.", "kN", "R_n/Ω"),
            Output("use", "Force over design strength.", "1", "U"),
            Output("tension_yield", "Design strength for yielding in tension.", "kN", "R_ty"),
            Output("tension_rupture", "Design strength for rupture in tension.", "kN", "R_tu"),
            Output("shear_yield", "Design strength for yielding in shear.", "kN", "R_vy"),
            Output("shear_rupture", "Design strength for rupture in shear.", "kN", "R_vu"),
            Output("block_shear", "Design strength for block shear.", "kN", "R_bs"),
        ),
        formulas=(
            "R_ty = 0.90·F_y·A_g (Ω = 1.67)",
            "R_tu = 0.75·F_u·A_e (Ω = 2.00)",
            "R_vy = 0.90·0.60·C_v·F_y·A_gv, C_v = 1.2 (Ω = 1.67)",
            "R_vu = 0.75·0.60·F_u·A_nv (Ω = 2.00)",
            "R_bs = 0.75·(min(0.60·F_u·A_nv, 0.60·C_v·F_y·A_gv) + U_bs·F_u·A_nt) (Ω = 2.00)",
            "U_bs = 1.0 (uniform), 0.5 (nonuniform)",
            "φ·R_n = the least of the strengths that were checked",
        ),
        assumptions=(
            "Only the checks with given areas are made.",
            "The same force acts in all of the checks.",
        ),
        limitations=(
            "Compression, bending and buckling of the plate are not covered.",
            "Stainless steel can deform much before the net section breaks. Limit the stress there where movement matters.",
            "Check all possible block shear paths.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections J4.1 to J4.3, equations J4-1 to J4-5",
                note="Connecting elements in tension and shear, and block shear. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7740",
            "mechanical/G-7739",
            "mechanical/G-7741",
            "mechanical/G-7732",
        ),
        formula=_formula,
    )
)
