"""mechanical/A-6501 — bonded lap joints (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, PROOF, bad, choice, en1999, load, need, optional, passes, positive

CALC_ID = "mechanical/A-6501"
STRENGTH = {"epoxy_1c": 35.0, "epoxy_2c": 25.0, "acrylic_2c": 20.0}  # table M.1, MPa


def _formula(v, ctx):
    kind = v["adhesive"]
    if kind == "tested":
        strength = need(v, "tested_strength", "A tested adhesive")
    else:
        strength = STRENGTH[kind]
        if v["tested_strength"] is not None:
            raise bad(
                "A tested strength is given, but not used.", "Set adhesive to tested, or leave tested_strength out."
            )
    design = strength / v["gamma_ma"]
    area = v["glue_lines"] * v["width"] * v["lap"]
    stress = v["force"] * 1.0e3 / area
    out = {
        "utilization": stress / design,
        "shear_stress": stress,
        "design_shear_strength": design,
        "resistance": design * area / 1.0e3,
        "lap_needed": v["force"] * 1.0e3 / (v["glue_lines"] * v["width"] * design),
    }
    passes(ctx, out["utilization"], "The joint")
    if v["thickness"] is not None:
        member = v["width"] * v["thickness"] * need(v, "proof_strength", "The check of the member")
        out["member_ratio"] = out["resistance"] * 1.0e3 / member
        if out["member_ratio"] <= 1.0:
            ctx.warn(
                "brittle_joint",
                "The glue fails before the part yields, so the joint gives no warning before it breaks.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bonded aluminium lap joints in shear (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Check of a glued aluminium joint in shear by annex M of Eurocode 9, with the strengths for "
            "three families of adhesive or your own test value."
        ),
        keywords=(
            "adhesive bonded aluminium joint Eurocode 9",
            "bonded lap joint shear strength aluminum epoxy",
            "EN 1999 annex M adhesive strength",
            "铝合金 胶接接头 抗剪",
            "欧标铝合金 结构胶 剪切强度",
        ),
        inputs=(
            load("force", "Design shear force of the joint.", "kN", "F_Ed"),
            positive("width", "Width of the joint across the force.", "mm", "b"),
            positive("lap", "Lap length along the force.", "mm", "L"),
            choice(
                "adhesive",
                (
                    "epoxy_1c: one-component modified epoxy, cured hot; epoxy_2c: two-component modified epoxy, "
                    "cured cold; acrylic_2c: two-component modified acrylic, cured cold; tested: your own test "
                    "value."
                ),
                "epoxy_1c",
                "epoxy_2c",
                "acrylic_2c",
                "tested",
            ),
            positive(
                "tested_strength",
                ("Characteristic shear strength from tests on the real alloy, surface treatment and ageing."),
                "MPa",
                "f_v,test",
                required=False,
            ),
            positive(
                "glue_lines",
                "Glued faces: 1 for a single lap, 2 for a double lap.",
                "1",
                "n",
                whole=True,
                hard_max=2.0,
                default=1,
                default_reason="Single lap.",
            ),
            positive(
                "gamma_ma",
                "Partial factor for bonded joints; at least 3.",
                "1",
                "γ_Ma",
                hard_min=3.0,
                hard_min_exclusive=False,
                hard_max=10.0,
                default=3.0,
                default_reason="Lowest value in table 8.1.",
            ),
            positive("thickness", "Thickness of the part, to compare the joint with it.", "mm", "t", required=False),
            optional(PROOF),
        ),
        outputs=(
            Output("utilization", "Stress over design strength; at most 1.", "1", "U"),
            Output("shear_stress", "Mean shear stress in the glue.", "MPa", "τ"),
            Output("design_shear_strength", "Design shear strength of the glue.", "MPa", "f_v,d"),
            Output("resistance", "Resistance of the joint.", "kN", "F_Rd"),
            Output("lap_needed", "Lap length needed.", "mm", "L_req"),
            Output(
                "member_ratio",
                ("Resistance of the joint over the yield force of the part; above 1 the part yields first."),
                "1",
                "r_y",
            ),
        ),
        formulas=(
            "f_v,adh = 35 (epoxy_1c), 25 (epoxy_2c), 20 (acrylic_2c) MPa, or f_v,test",
            "f_v,d = f_v,adh/γ_Ma",
            "τ = F_Ed/(n·b·L), U = τ/f_v,d",
            "F_Rd = f_v,d·n·b·L, L_req = F_Ed/(n·b·f_v,d)",
            "r_y = F_Rd/(b·t·f_o)",
        ),
        assumptions=(
            ("The joint passes only shear. Peeling and tension across the glue are kept away by the design."),
            "The surfaces are treated as the adhesive needs.",
        ),
        limitations=(
            EN_NOTE,
            ("The code does not accept glue for main joints without extensive tests, also for ageing and fatigue."),
            ("The stress peaks at the ends of the lap. A longer lap helps only while it is short: compare M-8302."),
            "Heat makes glue soft. This check holds for normal temperature.",
        ),
        sources=(en1999("Annex M and table 8.1", "Adhesive bonded connections."),),
        related=(
            "mechanical/M-8301",
            "mechanical/M-8302",
            "mechanical/A-7013",
        ),
        formula=_formula,
    )
)
