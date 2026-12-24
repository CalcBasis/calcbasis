"""mechanical/R-7112 — Least steel of a prestressed member (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    gb50010,
)
from .r7205_prestressed_deflection import SHAPE

CALC_ID = "mechanical/R-7112"


def _formula(v, ctx):
    grade, b, h = v["concrete"], v["width"], v["height"]
    plastic = (0.7 + 120.0 / min(max(h, 400.0), 1600.0)) * SHAPE[v["shape"]]
    crack = (v["prestress"] + plastic * CONCRETE[grade][2]) * v["section_modulus"] / 1e6
    result = {
        "cracking_moment": crack,
        "utilization": 100.0 * crack / v["strength_moment"],
        "plastic_factor": plastic,
    }
    if v["strength_moment"] < crack * (1.0 - 1e-9):
        ctx.warn(
            "brittle", "The member is weaker after cracking than before. It could break without warning. Add steel."
        )
    if v["member"] == "bonded":
        return result
    fy = STEEL[v["steel"]][1]
    if v["member"] == "unbonded_slab":
        least = 0.002 * b * h
    else:
        least = 0.003 * b * h
        if not (v["crack_class"] == "one" and v["tendon_share"] >= 75.0 * (1.0 - 1e-9)):
            names = ("tendon_area", "tendon_stress", "tendon_depth", "bar_depth")
            missing = [k for k in names if v[k] is None]
            if missing:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: an unbonded beam also needs {', '.join(missing)}.",
                    hint="They give the share of the ordinary bars in the pull.",
                )
            share = v["tendon_stress"] * v["tendon_depth"] / (fy * v["bar_depth"]) * v["tendon_area"] / 3.0
            result["share_steel"] = share
            least = max(least, share)
    result["least_steel"] = least
    if v["bar_area"] is not None:
        result["steel_utilization"] = 100.0 * least / v["bar_area"]
        if v["bar_area"] < least * (1.0 - 1e-9):
            ctx.warn("too_little_steel", "The ordinary bars are below the least area of 10.1.15.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Least steel of a prestressed member (GB/T 50010)",
        version="1.0.0",
        summary="Whether a prestressed beam or slab is stronger after cracking than before, and the least ordinary bars of an unbonded one, to GB/T 50010, 10.1.15 and 10.1.17.",
        keywords=(
            "cracking moment",
            "least steel",
            "prestressed concrete",
            "unbonded",
            "brittle failure",
            "GB/T 50010",
            "开裂弯矩",
            "最小配筋",
            "无粘结预应力",
            "普通钢筋最小面积",
            "预应力混凝土",
        ),
        inputs=(
            Param(
                "member",
                "bonded: grouted or pretensioned tendons. unbonded_slab: one-way slab with unbonded tendons. unbonded_beam: beam with unbonded tendons.",
                kind="choice",
                choices=("bonded", "unbonded_slab", "unbonded_beam"),
            ),
            positive(
                "strength_moment", "Bending strength of the section (mechanical/R-7101 or R-7102).", "kN*m", "M_u"
            ),
            CONCRETE_GRADE,
            BARS,
            positive("width", "Width of the section, 1000 mm for a strip of slab.", "mm", "b"),
            positive("height", "Height of the section.", "mm", "h"),
            positive(
                "section_modulus", "Section modulus of the transformed section for the pulled edge.", "mm**3", "W_0"
            ),
            not_negative(
                "prestress",
                "Compression at the pulled edge from the prestress after all losses (mechanical/R-7201).",
                "MPa",
                "σ_pc",
            ),
            Param(
                "shape",
                "top_flange: flange in compression. i_: I-section or box with equal flanges. bottom_flange_: flange in tension. thick: b_f/b up to 2. thin: b_f/b above 2 and h_f/h below 0.2.",
                kind="choice",
                choices=("rectangle", "top_flange", "i_thick", "i_thin", "bottom_flange_thick", "bottom_flange_thin"),
                default="rectangle",
                default_reason="the simplest section",
            ),
            positive("tendon_area", "Area of the unbonded tendons.", "mm**2", "A_p", False),
            positive("tendon_stress", "Stress of these tendons at failure (mechanical/R-7102).", "MPa", "σ_pu", False),
            positive("tendon_depth", "From the pressed edge to the centre of the tendons.", "mm", "h_p", False),
            positive("bar_depth", "From the pressed edge to the centre of the ordinary bars.", "mm", "h_s", False),
            positive("bar_area", "Area of the ordinary bars, for a check.", "mm**2", "A_s", False),
            Param(
                "crack_class",
                "Class of crack control (mechanical/R-7202).",
                kind="choice",
                choices=("one", "two", "three"),
                default="two",
                default_reason="the usual class of prestressed beams",
            ),
            Param(
                "tendon_share",
                "Part of the design moment that the unbonded tendons carry.",
                unit="percent",
                symbol="β_p",
                default=0.0,
                default_reason="unknown, on the safe side",
                hard_min=0.0,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("cracking_moment", "Moment that cracks the section.", "kN*m", "M_cr"),
            Output("utilization", "This moment over the strength. It must stay below 100 %.", "percent", "η"),
            Output("plastic_factor", "Factor for the plastic strain of the concrete in tension.", "1", "γ"),
            Output("least_steel", "Least area of ordinary bars of an unbonded member.", "mm**2", "A_min"),
            Output("share_steel", "Part of this rule that gives the bars a quarter of the pull.", "mm**2", "A_1"),
            Output("steel_utilization", "Least area over the given area.", "percent", "η_s"),
        ),
        formulas=(
            "M_cr = (σ_pc + γ·f_tk)·W_0, η = M_cr/M_u ≤ 100 %",
            "γ = (0.7 + 120/h)·γ_m, h from 400 to 1600 mm, γ_m = 1.35 to 1.55 by shape",
            "unbonded slab: A_min = 0.002·b·h",
            "unbonded beam: A_min = max(A_1, 0.003·b·h), A_1 = σ_pu·h_p/(f_y·h_s)·A_p/3; only 0.003·b·h in class one with β_p ≥ 75 %",
        ),
        assumptions=("b is the width of a rectangle or of the web.",),
        limitations=(
            SCOPE,
            "Bars of an unbonded slab: at least 8 mm thick, not more than 200 mm apart. Bars of an unbonded beam: at least 14 mm thick.",
            "Two-way flat slabs with unbonded tendons follow 10.1.16.",
            "In an earthquake GB/T 50010, 11.8 asks for more.",
        ),
        sources=(
            gb50010("10.1.15, 10.1.17", "Least bars and the cracking moment."),
            gb50010("7.2.3, 7.2.4", "Cracking moment."),
        ),
        related=(
            "mechanical/R-7101",
            "mechanical/R-7102",
            "mechanical/R-7205",
        ),
        formula=_formula,
    )
)
