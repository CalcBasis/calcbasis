"""mechanical/R-2801 — Design shear force of a frame beam in an earthquake (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    GRADES,
    SCOPE,
    STEEL,
    gb50010,
    gb50011,
    need_together,
)

CALC_ID = "mechanical/R-2801"
FACTOR = {"one": 1.3, "two": 1.2, "three": 1.1, "four": 1.0}
SENSES = (("left_top", "right_bottom"), ("left_bottom", "right_top"))


def _formula(v, ctx):
    grade, clear = v["seismic_grade"], v["clear_span"]
    strict = grade == "one" and (v["system"] == "frame" or v["intensity_9"] == "yes")
    result = {}
    if strict:
        names = tuple(f"{place}_steel" for pair in SENSES for place in pair)
        needed = {name: v[name] for name in (*names, "effective_depth", "compression_cover")}
        if any(value is None for value in needed.values()):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a beam of grade one in a frame structure or at intensity 9 needs {', '.join(needed)}.",
                hint="The real bars count here, at the top with the bars of the slab beside the beam.",
            )
        arm = v["effective_depth"] - v["compression_cover"]
        if arm <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: compression_cover must be below effective_depth.",
                hint="It is the distance from the edge to the centre of the other bars.",
            )
        fyk = STEEL[v["steel"]][0]
        sums = [sum(fyk * v[f"{place}_steel"] * arm / 0.75 / 1e6 for place in pair) for pair in SENSES]
        factor = 1.1
    else:
        factor = FACTOR[grade]
        sums = []
        for one, two in SENSES:
            if need_together(
                CALC_ID, "The two ends of one sense of the earthquake belong together.", **{one: v[one], two: v[two]}
            ):
                pair = sorted((v[one], v[two]), key=abs)
                sums.append(abs(pair[1]) if grade == "one" and pair[0] * pair[1] < 0.0 else abs(sum(pair)))
        if not sums:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give the moments of at least one sense of the earthquake.",
                hint="left_top with right_bottom, or left_bottom with right_top.",
            )
        if len(sums) == 1:
            ctx.warn("one_sense", "Only one sense of the earthquake is given. The other one may give more shear.")
    total = max(sums)
    from_moments = factor * total / clear
    shear = from_moments + v["gravity_shear"]
    if grade == "four":
        if v["combined_shear"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: for grade four the shear force of the load combination counts, give combined_shear.",
                hint="Shear force at the end of the beam from the combination with the earthquake.",
            )
        shear = v["combined_shear"]
    elif v["combined_shear"] is not None and v["combined_shear"] > shear:
        ctx.warn(
            "combination_governs", "The load combination gives more shear than this rule. The larger value is used."
        )
        shear = v["combined_shear"]
    result.update(
        {
            "design_shear": shear,
            "moment_shear": from_moments,
            "moment_sum": total,
            "factor": factor,
            "sense": 1.0 + sums.index(total),
        }
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Design shear force of a frame beam in an earthquake (GB/T 50010)",
        version="1.0.0",
        summary="Shear force for which the end of a concrete frame beam is designed in an earthquake, so that it bends before it fails in shear, to GB/T 50010, 11.3.2, and GB/T 50011, 6.2.4.",
        keywords=(
            "capacity design",
            "strong shear weak bending",
            "seismic beam shear",
            "frame beam",
            "overstrength",
            "强剪弱弯",
            "梁端剪力设计值",
            "剪力增大系数",
            "框架梁抗震",
            "实配钢筋",
            "抗震等级",
            "GB 50010",
            "GB 50011",
        ),
        inputs=(
            GRADES,
            Param(
                "system",
                "frame: a structure of frames alone. other: frames together with walls.",
                kind="choice",
                choices=("frame", "other"),
            ),
            Param(
                "intensity_9",
                "yes: the site has intensity 9.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most places have less",
            ),
            positive("clear_span", "Clear span between the columns.", "m", "l_n"),
            not_negative(
                "gravity_shear",
                "Shear force at the end of the beam as a simple beam under the representative gravity load, design value.",
                "kN",
                "V_Gb",
            ),
            Param(
                "left_top",
                "Sense 1: moment at the left end, positive with the top in tension.",
                unit="kN*m",
                symbol="M_lt",
                required=False,
            ),
            Param(
                "right_bottom",
                "Sense 1: moment at the right end, positive with the bottom in tension; negative if the top stays in tension.",
                unit="kN*m",
                symbol="M_rb",
                required=False,
            ),
            Param(
                "left_bottom",
                "Sense 2: moment at the left end, positive with the bottom in tension; negative if the top stays in tension.",
                unit="kN*m",
                symbol="M_lb",
                required=False,
            ),
            Param(
                "right_top",
                "Sense 2: moment at the right end, positive with the top in tension.",
                unit="kN*m",
                symbol="M_rt",
                required=False,
            ),
            not_negative(
                "combined_shear",
                "Shear force of the load combination with the earthquake. Needed for grade four.",
                "kN",
                "V_E",
                False,
            ),
            positive(
                "left_top_steel",
                "Real bars at the top of the left end, with the slab bars that work with the beam, for grade one in a frame structure or at intensity 9.",
                "mm**2",
                "A_lt",
                False,
            ),
            positive(
                "right_bottom_steel",
                "Real bars at the bottom of the right end, for grade one in a frame structure or at intensity 9.",
                "mm**2",
                "A_rb",
                False,
            ),
            positive(
                "left_bottom_steel",
                "Real bars at the bottom of the left end, for grade one in a frame structure or at intensity 9.",
                "mm**2",
                "A_lb",
                False,
            ),
            positive(
                "right_top_steel",
                "Real bars at the top of the right end, with the slab bars that work with the beam, for grade one in a frame structure or at intensity 9.",
                "mm**2",
                "A_rt",
                False,
            ),
            Param(
                "steel",
                "Grade of these bars.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade",
            ),
            positive("effective_depth", "Effective depth at the ends.", "mm", "h_0", False),
            positive(
                "compression_cover",
                "Distance from the edge to the centre of the bars on the other side.",
                "mm",
                "a'_s",
                False,
            ),
        ),
        outputs=(
            Output("design_shear", "Design shear force at the end of the beam.", "kN", "V_b"),
            Output("moment_shear", "Part from the end moments.", "kN", "V_M"),
            Output("moment_sum", "Larger sum of the two end moments.", "kN*m", "M_s"),
            Output("factor", "Factor on this sum.", "1", "η_v"),
            Output("sense", "Sense of the earthquake that governs, 1 or 2.", "1", "k_s"),
        ),
        formulas=(
            "V_b = V_M + V_Gb, V_M = η_v·M_s/l_n",
            "η_v = 1.3, 1.2, 1.1 for grades one, two, three",
            "M_s = max(|M_lt + M_rb|, |M_lb + M_rt|); grade one with both tops in tension: the smaller moment counts as 0",
            "grade one in a frame structure or at intensity 9: η_v = 1.1 with M = f_yk·A_s·(h_0 − a'_s)/γ_RE, γ_RE = 0.75, for each end",
            "grade four: V_b = V_E",
        ),
        assumptions=(
            "Plastic hinges form at the ends of the beam, not in the span.",
            "The end moments of one sense turn the beam the same way, so they add up.",
        ),
        limitations=(
            SCOPE,
            "Link beams between walls have their own rules (11.7).",
            "At intensity 9 the gravity shear of a tall building has the upright earthquake in it.",
            "A shear force of the load combination above the rule is taken over, on the safe side.",
        ),
        sources=(
            gb50010("11.3.2", "Shear force from the end moments, factors and real strength."),
            gb50010("Table 11.1.6", "Factor for the strength in bending in an earthquake."),
            gb50011("6.2.4", "The same rule in the seismic code."),
        ),
        related=(
            "mechanical/R-2802",
            "mechanical/R-2803",
            "mechanical/L-8116",
        ),
        formula=_formula,
    )
)
