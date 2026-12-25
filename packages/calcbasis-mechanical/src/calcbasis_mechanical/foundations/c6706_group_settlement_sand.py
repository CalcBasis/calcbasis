"""mechanical/C-6706 — Settlement of a pile group in sand (Meyerhof)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import ufc_mechanics
from ._gb import fhwa_soils, gec12, positive, zero

CALC_ID = "mechanical/C-6706"
SCOPE = "Follows UFC 3-220-20 (2025) and FHWA GEC 12 (2016). A simple estimate for sand."
FOOT = 0.3048
KSF = 47.88025898


def _formula(v, ctx):
    width, length = min(v["group_width"], v["group_length"]), max(v["group_width"], v["group_length"])
    pressure = v["load"] / (width * length)
    influence = max(1.0 - v["pile_length"] / (12.0 * width), 0.5)
    blows, cone = v.get("blow_count"), v.get("cone_resistance")
    if (blows is None) == (cone is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give blow_count or cone_resistance, one of the two.",
            hint="Take the mean over a depth of one group width below the tips.",
        )
    double = 2.0 if v["soil"] == "silty_sand" else 1.0
    if blows is not None:
        coefficient = 4.0 if v["formula"] == "fhwa" else 1.0
        soil = 25.4 * coefficient * double * pressure / KSF * math.sqrt(width / FOOT) * influence / blows
        if v["formula"] == "fhwa":
            ctx.warn(
                "four_times",
                "The FHWA manuals print the factor 4 with the pressure in ksf. UFC 3-220-20 has the same formula without it, so this value is four times larger.",
            )
    else:
        if v["formula"] == "fhwa":
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: formula only belongs to blow counts.",
                hint="Leave it at ufc for cone tests.",
            )
        if double > 1.0:
            ctx.warn(
                "silty_sand",
                "The factor 2 for silty sand belongs to the blow count. It is not used with the cone resistance.",
            )
        soil = 1000.0 * pressure * width * influence / (2.0 * 1000.0 * cone)
    total = soil + v["pile_shortening"]
    result = {"settlement": total, "soil_settlement": soil, "pressure": pressure, "influence_factor": influence}
    if v.get("allowed_settlement") is not None:
        result["utilization"] = share = 100.0 * total / v["allowed_settlement"]
        if share > 100.0 * (1.0 + 1e-9):
            ctx.warn("settles_too_much", f"The settlement is {share:.4g} % of the allowed one.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of a pile group in sand (Meyerhof)",
        version="1.0.0",
        summary="Settlement of a pile group in sand from the blow count of the standard penetration test or from the cone resistance, by the method of Meyerhof in UFC 3-220-20 and FHWA GEC 12.",
        keywords=(
            "pile group settlement",
            "sand",
            "Meyerhof",
            "SPT",
            "N160",
            "CPT",
            "cone resistance",
            "equivalent footing",
            "群桩沉降",
            "砂土",
            "标贯击数",
            "静力触探",
            "梅耶霍夫",
            "等代墩基",
            "GEC 12",
        ),
        inputs=(
            positive("load", "Permanent load on the group, without factors.", "kN", "Q"),
            positive("group_width", "Short side of the group, around the outer piles.", "m", "B"),
            positive("group_length", "Long side of the group.", "m", "Z"),
            positive("pile_length", "Length of the piles in the ground.", "m", "D"),
            positive("blow_count", "Mean corrected blow count N1(60) over a depth B below the tips.", "1", "N", False),
            positive("cone_resistance", "Mean cone resistance over a depth B below the tips.", "MPa", "q_ca", False),
            Param(
                "soil",
                "Soil below the tips.",
                kind="choice",
                choices=("sand", "silty_sand"),
                default="sand",
                default_reason="clean sand",
            ),
            Param(
                "formula",
                "Formula for blow counts: ufc, or fhwa, which gives four times as much.",
                kind="choice",
                choices=("ufc", "fhwa"),
                default="ufc",
                default_reason="the newer manual; see the assumptions",
            ),
            zero(
                "pile_shortening", "Elastic shortening of the piles (C-6705).", "mm", "s_e", "the piles do not shorten"
            ),
            positive("allowed_settlement", "Settlement that the structure can take, for a check.", "mm", "s_a", False),
        ),
        outputs=(
            Output("settlement", "Settlement of the cap.", "mm", "s"),
            Output("utilization", "Settlement over the allowed one.", "percent", "η"),
            Output("soil_settlement", "Part of the soil.", "mm", "s_1"),
            Output("pressure", "Pressure on the area of the group.", "kPa", "p_f"),
            Output("influence_factor", "Factor for the depth of the group.", "1", "I_f"),
        ),
        formulas=(
            "s = s_1 + s_e, p_f = Q/(B·Z)",
            "I_f = 1 − D/(12·B), at least 0.5",
            "ufc: s_1 = 25.4 mm·(p_f/47.9 kPa)·√(B/0.3048 m)·I_f/N",
            "silty sand: 2·s_1; fhwa: 4·s_1",
            "cone: s_1 = p_f·B·I_f/(2·q_ca)",
            "η = s/s_a",
        ),
        assumptions=(
            "UFC 3-220-20 prints the settlement in inches as p·√B·I_f/N, with p in ksf and B in feet. FHWA GEC 12 and NHI-06-089 print the same formula with a factor 4. The formula for cone tests from the same author is closer to the one without the factor.",
            "The factor I_f of the two manuals is the same: GEC 12 writes 1 − D'/(8·B) with D' = 2·D/3.",
        ),
        limitations=(
            SCOPE,
            "Only for sand that no softer layer lies below. For clay below the tips calculate the consolidation of the layers (C-3105).",
            "Blow counts and cone tests only give a rough estimate. Real settlements can be half or twice as large.",
            "The group settles much more than a single pile under the same load for each pile.",
        ),
        sources=(
            ufc_mechanics("6-5.8.2, equations 6-46 and 6-47", "Settlement from blow counts."),
            gec12("7.3.5.2, equations 7-50 to 7-54", "Settlement from blow counts and cone tests."),
            fhwa_soils("9.6.2.2, equation 9-21", "The same formula with the factor 4."),
        ),
        related=(
            "mechanical/C-6701",
            "mechanical/C-6705",
            "mechanical/C-3102",
            "mechanical/C-6207",
        ),
        formula=_formula,
    )
)
