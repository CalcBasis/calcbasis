"""mechanical/C-8707 — Ductility of post-installed anchors in earthquakes (JGJ 145)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._anchors import ANCHOR, ANCHORS, SCOPE
from ._gb import jgj145, positive

CALC_ID = "mechanical/C-8707"
_MEMBER = {"6": 1.0, "7": 1.1, "8": 1.2}


def _formula(v, ctx):
    shear = v["direction"] == "shear"
    factor = v["reduction"] if v["reduction"] is not None else ANCHORS[v["anchor_type"]][1 if shear else 0]
    if v["anchor_type"] == "expansion":
        ctx.warn(
            "expansion_anchor",
            "In seismic areas expansion anchors must not hold structural members in tension or in shear near an edge (8.1.2).",
        )
    result = {"reduction_used": factor}

    def need(*names):
        if any(v[n] is None for n in names):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this mode needs {', '.join(names)}.",
                hint="C-8704 gives the characteristic resistances.",
            )

    if v["mode"] == "attached_member":
        need("member_resistance", "anchor_resistance", "intensity")
        demand = _MEMBER[v["intensity"]] * v["member_resistance"]
        result["demand"] = demand
        result["resistance"] = factor * v["anchor_resistance"]
        result["overstrength"] = _MEMBER[v["intensity"]]
    else:
        if shear:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the rule for yielding anchors is written for tension.",
                hint="For shear use mode attached_member.",
            )
        need("steel_resistance", "concrete_resistance", "ultimate_strength", "yield_strength")
        if v["ultimate_strength"] < v["yield_strength"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: ultimate_strength is below yield_strength.",
                hint="Give f_stk and f_yk of the anchor steel.",
            )
        over = 1.2 * v["ultimate_strength"] / v["yield_strength"]
        share = 1.0
        if v["group_tension"] is not None or v["highest_tension"] is not None:
            need("group_tension", "highest_tension")
            share = v["group_tension"] / v["highest_tension"]
            if share < 1.0 - 1e-9:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: group_tension is below highest_tension.",
                    hint="group_tension is the sum over all pulled anchors.",
                )
        result["demand"] = over * v["steel_resistance"] * share
        result["resistance"] = factor * v["concrete_resistance"]
        result["overstrength"] = over
        if v["bolt_diameter"] is not None:
            result["stretch_length"] = 8.0 * v["bolt_diameter"]
        if v["ultimate_strength"] < 1.25 * v["yield_strength"] * (1.0 - 1e-9):
            ctx.warn(
                "little_reserve",
                "The measured ultimate strength must be at least 1.25 times the yield strength (8.1.7).",
            )
    use = result["utilization"] = 100.0 * result["demand"] / result["resistance"]
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("not_ductile", f"The concrete or the bond breaks first: {use:.4g} %.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ductility of post-installed anchors in earthquakes (JGJ 145)",
        version="1.0.0",
        summary="Check that in an earthquake the steel of the anchor or the attached member yields before the concrete breaks, to JGJ 145-2013, 8.2.",
        keywords=(
            "地震时锚栓先断",
            "锚栓先断还是混凝土先坏",
            "steel fails before the concrete",
            "post-installed anchor",
            "seismic",
            "earthquake",
            "ductile failure",
            "anchor steel",
            "concrete breakout",
            "capacity design",
            "后锚固",
            "抗震验算",
            "锚栓抗震",
            "延性破坏",
            "钢材破坏",
            "群锚",
            "JGJ 145",
        ),
        inputs=(
            Param(
                "mode",
                "anchor_steel: the anchor yields first (8.2.2). attached_member: the member yields first (8.2.3).",
                kind="choice",
                choices=("anchor_steel", "attached_member"),
            ),
            ANCHOR,
            Param(
                "direction",
                "Direction of the force on the anchors.",
                kind="choice",
                choices=("tension", "shear"),
                default="tension",
                default_reason="the anchors are pulled",
            ),
            Param(
                "reduction",
                "Seismic factor of the anchor from its approval. Without it Table 4.3.9 is used.",
                unit="1",
                symbol="k",
                hard_min=0.1,
                hard_max=1.0,
                required=False,
            ),
            positive(
                "steel_resistance",
                "Characteristic resistance of the steel of one anchor (C-8704).",
                "kN",
                "N_Rks",
                False,
            ),
            positive(
                "concrete_resistance",
                "Smallest characteristic resistance of cone, splitting and pull-out: of the anchor, or of the group when group_tension is given.",
                "kN",
                "N_Rkm",
                False,
            ),
            positive(
                "ultimate_strength", "Characteristic ultimate strength of the anchor steel.", "MPa", "f_stk", False
            ),
            positive("yield_strength", "Characteristic yield strength of the anchor steel.", "MPa", "f_yk", False),
            positive(
                "group_tension",
                "Characteristic tension on all pulled anchors, for a group (C-8703).",
                "kN",
                "N_g",
                False,
            ),
            positive("highest_tension", "Characteristic tension of the most loaded anchor.", "kN", "N_h", False),
            positive(
                "bolt_diameter",
                "Diameter of the anchor rod, for the length that must stretch.",
                "mm",
                "d",
                False,
                metric_thread=True,
            ),
            positive(
                "member_resistance",
                "Design resistance of the attached member with its real section and bars, as a force on the anchors.",
                "kN",
                "R_L",
                False,
            ),
            positive(
                "anchor_resistance",
                "Design resistance of the anchors without earthquake, for the same force.",
                "kN",
                "R_d",
                False,
            ),
            Param("intensity", "Seismic design intensity.", kind="choice", choices=("6", "7", "8"), required=False),
        ),
        outputs=(
            Output("utilization", "Demand over resistance.", "percent", "η"),
            Output("demand", "Force at which the ductile part has reached its full strength.", "kN", "E_d"),
            Output("resistance", "Resistance of the brittle part in an earthquake.", "kN", "R_e"),
            Output("overstrength", "Factor for the overstrength of the ductile part.", "1", "η_o"),
            Output("reduction_used", "Seismic factor used.", "1", "k_e"),
            Output("stretch_length", "Least length of the anchor that can stretch.", "mm", "l_s"),
        ),
        formulas=(
            "E_d = 1.2·(f_stk/f_yk)·N_Rks·N_g/N_h, anchor_steel; N_g/N_h = 1 for one anchor",
            "R_e = k_e·N_Rkm, anchor_steel",
            "E_d = η_b·R_L, η_b = 1.0, 1.1, 1.2 for intensity 6, 7, 8, attached_member",
            "R_e = k_e·R_d/γ_RE, γ_RE = 1.0, attached_member",
            "η = E_d/R_e",
            "l_s = 8·d",
        ),
        assumptions=("The concrete counts as cracked (8.1.11). Enter resistances for cracked concrete.",),
        limitations=(
            SCOPE,
            "The standard covers intensities up to 8, and up to 0.2 g for undercut anchors and special bonded anchors (8.1.1).",
            "The normal check with the seismic load case comes on top of this one (C-8704, C-8705).",
            "Anchors must not stand in a zone where the concrete member forms a plastic hinge (8.1.9).",
            "The rod must not buckle over the length that stretches. When its thread is not upset, its ultimate strength must be more than 1.3 times its yield strength (8.2.2).",
        ),
        sources=(jgj145("8.2.1 to 8.2.3, 4.3.9", "Conditions for ductile failure, seismic factors."),),
        related=(
            "mechanical/C-8704",
            "mechanical/C-8705",
            "mechanical/C-8703",
        ),
        formula=_formula,
    )
)
