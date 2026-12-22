"""mechanical/L-8101 — base shear method for horizontal seismic action, GB/T 50011-2010 (2024) 5.2.1 and 5.2.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._gb_seismic_sources import GB_50011_515
from .l8005_gb_seismic_coefficient_curve import seismic_coefficient

CALC_ID = "mechanical/L-8101"

EQUIVALENT = 0.85
STRUCTURES = ("rc_steel_multistorey", "masonry", "other")
ROOF_PROJECTION = 3.0

GB_50011 = Source(
    title="GB/T 50011-2010 (2024 edition), Standard for seismic design of buildings",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="5.2.1, expressions (5.2.1-1) to (5.2.1-3), Table 5.2.1; 5.2.4",
    note="F_Ek = α1 G_eq, G_eq the total gravity representative value for a single mass and 85 % of it for "
    "several; F_i = G_i H_i / Σ G_j H_j · F_Ek (1 − δn); ΔF_n = δn F_Ek; α1 = αmax for multi-storey masonry "
    "and masonry with a bottom frame; δn for multi-storey reinforced concrete and steel buildings 0.08T1 + "
    "0.07, 0.08T1 + 0.01 and 0.08T1 − 0.02 for Tg ≤ 0.35 s, 0.35 to 0.55 s and > 0.55 s when T1 > 1.4Tg, "
    "else 0, and 0 for other buildings; effects on penthouses, parapets and chimneys on the roof ×3, not "
    "carried down (5.2.4). Read from the formula images of a public full-text copy (yuanlin8.com building "
    "code library).",
)


def top_factor(t1: float, tg: float) -> float:
    if t1 <= 1.4 * tg:
        return 0.0
    if tg <= 0.35:
        return 0.08 * t1 + 0.07
    if tg <= 0.55:
        return 0.08 * t1 + 0.01
    return 0.08 * t1 - 0.02


def _formula(v, ctx):
    rows = v["storeys"]
    kind = v["structure_type"]
    t1, tg, amax = v["fundamental_period"], v["characteristic_period"], v["alpha_max"]
    heights = [r["height"] for r in rows]
    if any(b <= a for a, b in zip(heights[:-1], heights[1:], strict=True)):
        raise CalcError("invalid_value", f"{CALC_ID}: storey heights must rise from the base upwards.",
                        hint="height is the height of each mass point above the base, listed from the bottom.")  # fmt: skip
    alpha1 = v["alpha_1"]
    if alpha1 is None:
        if kind == "masonry":
            if amax is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: masonry takes α1 = αmax; give alpha_max or alpha_1.",
                    hint="mechanical/L-8003 gives αmax from the design acceleration.",
                )
            alpha1 = amax
        else:
            if None in (t1, tg, amax):
                raise CalcError("missing_input", f"{CALC_ID}: give alpha_1, or fundamental_period, "
                                "characteristic_period and alpha_max to read it from the curve.",
                                hint="mechanical/L-8005 gives α for any period and damping ratio.")  # fmt: skip
            alpha1, _ = seismic_coefficient(t1, tg, amax, v["damping_ratio"])
    delta = 0.0
    if kind == "rc_steel_multistorey":
        if t1 is None or tg is None:
            raise CalcError("missing_input", f"{CALC_ID}: δn of Table 5.2.1 needs fundamental_period and "
                            "characteristic_period.",
                            hint="mechanical/L-4204 estimates T1 and mechanical/L-8004 gives Tg.")  # fmt: skip
        delta = top_factor(t1, tg)
    total = sum(r["gravity"] for r in rows)
    geq = total if len(rows) == 1 else EQUIVALENT * total
    fek = alpha1 * geq
    sum_gh = sum(r["gravity"] * r["height"] for r in rows)
    forces = [r["gravity"] * r["height"] / sum_gh * fek * (1.0 - delta) for r in rows]
    extra = delta * fek
    n = len(rows)
    k = int(v["storey"]) if v["storey"] is not None else 1
    if k > n:
        raise CalcError("invalid_value", f"{CALC_ID}: storey {k} is above the top storey {n}.",
                        hint="storey counts the rows of storeys from 1 at the bottom.")  # fmt: skip
    shear = sum(forces[k - 1 :]) + extra
    if n > 1:
        ctx.warn("storey_forces", "Storey forces F_i: " + "; ".join(
            f"{i} {f:.4g} kN" for i, f in enumerate(forces, start=1)) + (f"; plus ΔF_n {extra:.4g} kN at the top" if extra else "") + ".")  # fmt: skip
    out = {
        "base_shear": fek,
        "storey_shear": shear,
        "storey_force": forces[k - 1] + (extra if k == n else 0.0),
        "top_additional_force": extra,
        "top_factor": delta,
        "seismic_coefficient": alpha1,
        "equivalent_weight": geq,
        "total_weight": total,
    }
    if v["roof_projection"] == "yes":
        if n < 2:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a roof projection needs at least two storeys.",
                hint="List the building storeys and the roof structure as the last row, or set roof_projection to no.",
            )
        out["roof_projection_force"] = ROOF_PROJECTION * forces[-1]
        ctx.warn("roof_projection", "The top row is a small structure on the roof: its seismic effects are ×3 "
                 "(5.2.4); the increase is for the projection and its connections and is not carried down.")  # fmt: skip
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Base shear method for horizontal seismic action (GB 50011)",
        version="1.0.0",
        summary=(
            "Total horizontal seismic action F_Ek = α1 G_eq of a regular building and its distribution to the "
            "storeys in proportion to G_i H_i, with the additional top force δn F_Ek of multi-storey "
            "reinforced concrete and steel buildings, by GB/T 50011-2010 (2024 edition) 5.2.1, and the ×3 "
            "factor for a small structure on the roof (5.2.4). α1 can be given or read from the response curve."
        ),
        keywords=(
            "GB 50011",
            "base shear method",
            "equivalent lateral force",
            "seismic base shear",
            "storey seismic force",
            "top additional seismic action",
            "底部剪力法",
            "水平地震作用标准值",
            "顶部附加地震作用系数",
            "楼层地震剪力",
            "各层地震力",
            "楼层水平地震力",
            "框架地震作用",
            "等效总重力荷载",
            "抗震",
        ),
        inputs=(
            Param(
                "storeys",
                "Mass points listed from the base upwards.",
                kind="table",
                fields=(
                    Param(
                        "gravity",
                        "Gravity load representative value of the mass point (L-8006).",
                        unit="kN",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),  # fmt: skip
                    Param(
                        "height",
                        "Height of the mass point above the base.",
                        unit="m",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),  # fmt: skip
                ),
                min_rows=1,
                max_rows=60,
            ),
            Param(
                "structure_type",
                "rc_steel_multistorey (δn of Table 5.2.1), masonry (α1 = αmax, δn = 0) or other (δn = 0).",
                kind="choice",
                choices=STRUCTURES,
            ),
            Param(
                "alpha_1",
                "Seismic influence coefficient at the fundamental period, if known.",
                symbol="α_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "fundamental_period",
                "Fundamental period of the structure.",
                unit="s",
                symbol="T_1",
                required=False,
                hard_min=0.0,
                hard_max=6.0,
                range_reason="the code curve ends at 6 s",
            ),  # fmt: skip
            Param(
                "characteristic_period",
                "Characteristic period of the site (L-8004).",
                unit="s",
                symbol="T_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "alpha_max",
                "Maximum seismic influence coefficient (L-8003).",
                symbol="α_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "damping_ratio",
                "Damping ratio, for α1 from the curve.",
                symbol="ζ",
                default=0.05,
                default_reason="GB 55002 4.2.2 takes 0.05 unless a code says otherwise",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.02,
                soft_max=0.30,
            ),
            Param(
                "storey",
                "Storey (row, from 1 at the base) whose force and shear are wanted.",
                symbol="i",
                required=False,
                whole=True,
                hard_min=1.0,
            ),  # fmt: skip
            Param(
                "roof_projection",
                "Whether the top row is a small structure on the roof (penthouse, parapet, chimney).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="no small structure on the roof",
            ),
        ),
        outputs=(
            Output("base_shear", "Total horizontal seismic action (base shear).", "kN", "F_Ek"),
            Output("storey_shear", "Seismic shear of the storey asked for (the base without it).", "kN", "V_i"),
            Output("storey_force", "Seismic force at the storey asked for (with ΔF_n at the top).", "kN", "F_i"),
            Output("roof_projection_force", "Force on the roof projection ×3.", "kN", "3F_n"),
            Output("top_additional_force", "Additional seismic action at the top.", "kN", "ΔF_n", intermediate=True),
            Output("top_factor", "Top additional seismic action factor.", "1", "δ_n", intermediate=True),
            Output("seismic_coefficient", "Seismic influence coefficient used.", "1", "α_1", intermediate=True),
            Output("equivalent_weight", "Equivalent total gravity load.", "kN", "G_eq", intermediate=True),
            Output("total_weight", "Total gravity representative value.", "kN", "G_E", intermediate=True),
        ),
        formulas=(
            "F_Ek = α_1 G_eq, G_eq = G_E (one mass), 0.85 Σ G_i (several)",
            "F_i = G_i H_i / Σ G_j H_j · F_Ek (1 − δ_n), ΔF_n = δ_n F_Ek",
            "δ_n = 0.08T_1 + 0.07, 0.08T_1 + 0.01, 0.08T_1 − 0.02 (T_g ≤ 0.35, ≤ 0.55, > 0.55 s; T_1 > 1.4T_g), else 0",
            "V_i = Σ_{j ≥ i} F_j + ΔF_n; roof projection: 3 F_n",
        ),
        assumptions=(
            "A building no higher than 40 m, deforming mainly in shear, with mass and stiffness evenly "
            "distributed over the height (GB 50011 5.1.2), so that the base shear method applies.",
            "One horizontal degree of freedom per storey.",
        ),
        limitations=(
            "Single-storey mill buildings have their own distribution in chapter 9; δn = 0 is taken for 'other'.",
            "The minimum shear check of GB 55002 4.2.3 is mechanical/L-8103.",
            "Torsional amplification of edge frames (GB 50011 5.2.3) is not applied.",
        ),
        sources=(GB_50011, GB_50011_515),
        related=("mechanical/L-8005", "mechanical/L-8006", "mechanical/L-8103", "mechanical/L-4204"),
        formula=_formula,
    )
)
