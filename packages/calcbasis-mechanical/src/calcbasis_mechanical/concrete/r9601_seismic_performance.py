"""mechanical/R-9601 — Member strength for a seismic performance level (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    CONCRETE,
    gb50010,
    jgj3,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-9601"
FCK = {
    "C20": 13.4,
    "C25": 16.7,
    "C30": 20.1,
    "C35": 23.4,
    "C40": 26.8,
    "C45": 29.6,
    "C50": 32.4,
    "C55": 35.5,
    "C60": 38.5,
    "C65": 41.5,
    "C70": 44.5,
    "C75": 47.4,
    "C80": 50.2,
}  # Table 4.1.3-1
# equation of 3.11.3 for (moment, shear); 0: no strength check
RULES = {
    1: {"key": (1, 1), "vertical": (1, 1), "energy": (1, 1)},
    2: {"key": (1, 1), "vertical": (1, 1), "energy": (2, 1)},
    3: {"key": (2, 1), "vertical": (2, 1), "energy": (0, 2)},
    4: {"key": (2, 2), "vertical": (0, 4), "energy": (0, 0)},
    5: {"key": (2, 2), "vertical": (0, 4), "energy": (0, 0)},
}


def _formula(v, ctx):
    level, member = v["level"], v["member"]
    if v["long_span"] == "yes" and member != "key":
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: long_span is only for key members.",
            hint="Set member to key, or long_span to no.",
        )
    rules = RULES[int(level)][member]
    gravity_factor = 1.0 if v["gravity_helps"] == "yes" else 1.3
    result = {"moment_equation": float(rules[0]), "shear_equation": float(rules[1])}
    uses = []

    def need(name):
        if v[name] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: this level needs {name}.", hint="See the table of checks in the formulas."
            )
        return v[name]

    for kind, rule in zip(("moment", "shear"), rules, strict=True):
        gravity, side, up = v[f"gravity_{kind}"], v[f"quake_{kind}"], v[f"vertical_{kind}"]
        if rule == 0 or gravity + side + up <= 0.0:
            continue
        if rule == 1:
            effect = gravity_factor * gravity + 1.4 * side + 0.5 * up
            strength = need(f"design_{kind}") / v["resistance_factor"]
        elif rule == 2:
            effect = gravity + side + 0.4 * up
            if v["long_span"] == "yes" and kind == "moment" and level in (3, 4):
                effect = max(effect, gravity + 0.4 * side + up)
            strength = need(f"characteristic_{kind}")
        else:
            effect = gravity + side
            strength = 0.15 * FCK[need("concrete")] * need("width") * need("effective_depth") / 1e3
            steel = 0.25 * v["section_strength"] * v["section_area"] + 0.5 * v["plate_strength"] * v["plate_area"]
            if steel > 0.0:
                result["shear_equation"] = 5.0
                strength += steel / 1e3
        use = 100.0 * effect / strength
        uses.append(use)
        result.update({f"{kind}_effect": effect, f"{kind}_strength": strength, f"{kind}_utilization": use})
    if uses:
        result["utilization"] = max(uses)
        if max(uses) > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "too_weak",
                "The member does not reach this performance level. Add steel or a larger section, or lower the target.",
            )
    if 0 in rules:
        ctx.warn(
            "may_yield",
            "Members of this kind may yield at this level. Check the storey drift with an elastic-plastic analysis.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Member strength for a seismic performance level (JGJ 3)",
        version="1.0.0",
        summary="Picks the strength checks of a member for seismic performance levels 1 to 5, elastic, without yield or least section, and carries them out for moment and shear force, to JGJ 3, 3.11.3.",
        keywords=(
            "performance-based seismic design",
            "performance level",
            "key member",
            "elastic under design earthquake",
            "no yield",
            "least shear section",
            "性能化设计",
            "性能水准",
            "中震弹性",
            "大震不屈服",
            "关键构件",
            "耗能构件",
            "JGJ 3",
        ),
        inputs=(
            Param(
                "level",
                "Seismic performance level, 1 is the best.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
                hard_max=5,
            ),
            Param(
                "member",
                "key: its failure can bring down the building. vertical: other columns and walls. energy: frame beams, coupling beams and braces that take up energy.",
                kind="choice",
                choices=("key", "vertical", "energy"),
            ),
            Param(
                "long_span",
                "The member is a key member of a long cantilever or a large span.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="usual member",
            ),
            not_negative(
                "gravity_moment", "Moment from the gravity load that counts in an earthquake.", "kN*m", "M_GE"
            ),
            not_negative(
                "quake_moment",
                "Moment from the characteristic horizontal earthquake of the checked strength, without factors for the seismic grade.",
                "kN*m",
                "M_Eh",
            ),
            zero("vertical_moment", "Moment from the vertical earthquake.", "kN*m", "M_Ev", "no vertical earthquake"),
            not_negative("gravity_shear", "Shear force from the gravity load.", "kN", "V_GE"),
            not_negative("quake_shear", "Shear force from the horizontal earthquake.", "kN", "V_Eh"),
            zero("vertical_shear", "Shear force from the vertical earthquake.", "kN", "V_Ev", "no vertical earthquake"),
            positive("design_moment", "Bending strength with design values of the materials.", "kN*m", "M_Rd", False),
            positive("characteristic_moment", "Bending strength with characteristic values.", "kN*m", "M_Rk", False),
            positive("design_shear", "Shear strength with design values.", "kN", "V_Rd", False),
            positive("characteristic_shear", "Shear strength with characteristic values.", "kN", "V_Rk", False),
            Param(
                "resistance_factor",
                "Seismic factor of the strength, from Table 3.8.2.",
                unit="1",
                symbol="γ_RE",
                default=0.85,
                default_reason="largest usual value, on the safe side",
                hard_min=0.75,
                hard_max=1.0,
            ),
            Param(
                "gravity_helps",
                "The gravity load works against the earthquake in this section.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="both add up",
            ),
            Param(
                "concrete",
                "Strength grade of the concrete, for the least section.",
                kind="choice",
                choices=tuple(CONCRETE),
                required=False,
            ),
            positive("width", "Width of the section.", "mm", "b", False),
            positive("effective_depth", "Effective depth of the section.", "mm", "h_0", False),
            zero(
                "section_area", "Steel sections in the ends of a composite wall.", "mm**2", "A_a", "plain concrete wall"
            ),
            Param(
                "section_strength",
                "Characteristic strength of these sections.",
                unit="MPa",
                symbol="f_ak",
                default=345.0,
                default_reason="Q355, 16 to 40 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            zero("plate_area", "Steel plate inside a composite wall.", "mm**2", "A_sp", "plain concrete wall"),
            Param(
                "plate_strength",
                "Characteristic strength of the plate.",
                unit="MPa",
                symbol="f_spk",
                default=355.0,
                default_reason="Q355 up to 16 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Larger one of the checks.", "percent", "η"),
            Output("moment_equation", "Check for the moment: number of the equation 3.11.3, 0 for none.", "1", "e_M"),
            Output("moment_effect", "Moment in this check.", "kN*m", "M"),
            Output("moment_strength", "Strength in this check.", "kN*m", "M_R"),
            Output("moment_utilization", "Check of the moment.", "percent", "η_M"),
            Output(
                "shear_equation", "Check for the shear force: number of the equation 3.11.3, 0 for none.", "1", "e_V"
            ),
            Output("shear_effect", "Shear force in this check.", "kN", "V"),
            Output("shear_strength", "Strength in this check.", "kN", "V_R"),
            Output("shear_utilization", "Check of the shear force.", "percent", "η_V"),
        ),
        formulas=(
            "e = 1, elastic: γ_G·S_GE + 1.4·S_Eh + 0.5·S_Ev ≤ R_d/γ_RE, γ_G = 1.3 or 1",
            "e = 2, no yield: S_GE + S_Eh + 0.4·S_Ev ≤ R_k",
            "Long cantilever or large span, moment, levels 3 and 4 also: S_GE + 0.4·S_Eh + S_Ev ≤ R_k",
            "e = 4: V_GE + V_Eh ≤ 0.15·f_ck·b·h_0",
            "e = 5: V_GE + V_Eh − (0.25·f_ak·A_a + 0.5·f_spk·A_sp) ≤ 0.15·f_ck·b·h_0",
            "e_M, e_V for key members: 1,1 | 1,1 | 2,1 | 2,2 | 2,2 for n = 1 to 5",
            "Other vertical members: 1,1 | 1,1 | 2,1 | 0,4 | 0,4",
            "Members that take up energy: 1,1 | 2,1 | 0,2 | 0,0 | 0,0",
        ),
        assumptions=(
            "Levels 1 to 4 are checked with the design earthquake, levels 2 to 5 with the rare one. Enter the forces of the one you check.",
            "At level 5 not all vertical members of one storey should yield.",
        ),
        limitations=(
            SCOPE_WALL,
            "The partial factors are those of GB 55002-2021 (mechanical/L-8107), since GB 55008-2021 replaced 5.6.3 and 5.6.4 of JGJ 3.",
            "Level 1 needs the normal seismic design for the frequent earthquake as well.",
            "Levels 3 to 5 need an elastic-plastic analysis with the drift limits of 3.7.5.",
            "Columns with axial force: take the bending strength at that force.",
        ),
        sources=(
            jgj3("3.11.2, 3.11.3 and 3.8.2", "Performance levels and their strength checks."),
            gb50010("Table 4.1.3-1", "Characteristic strength of the concrete."),
        ),
        related=(
            "mechanical/R-5004",
            "mechanical/R-9501",
            "mechanical/R-1502",
        ),
        formula=_formula,
    )
)
