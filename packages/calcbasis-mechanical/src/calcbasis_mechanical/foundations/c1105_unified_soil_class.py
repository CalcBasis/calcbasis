"""mechanical/C-1105 — Soil group from grading and plasticity (USCS and IS 1498)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec5, is1498, not_negative, positive

CALC_ID = "mechanical/C-1105"
SCOPE = "Follows IS 1498:1970. The choice uscs joins its low and medium groups, as the foreword describes the original system; ASTM D 2487 has further rules for names and organic soils."
GROUPS = ("GW", "GP", "GM", "GC", "SW", "SP", "SM", "SC", "ML", "CL", "OL", "MI", "CI", "OI", "MH", "CH", "OH")


def _number(name: str) -> float:
    return GROUPS.index(name) + 1.0


def _formula(v, ctx):
    fines, gravel = v["fines"], v["gravel"]
    if gravel + fines > 100.0 * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: gravel and fines add up to more than 100 %.",
            hint="Both are shares of the whole dry sample.",
        )
    result = {}
    liquid, plastic = v["liquid_limit"], v["plastic_limit"]
    if (liquid is None) != (plastic is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: liquid_limit and plastic_limit go together.",
            hint="For fines that are not plastic give the same number twice.",
        )
    if fines >= 5.0 and liquid is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: with 5 % fines or more, liquid_limit and plastic_limit are needed.",
            hint="Test the part below 0.425 mm. For fines that are not plastic give the same number twice.",
        )
    kind = ""
    if liquid is not None:
        ip = liquid - plastic
        if ip < 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the plastic limit is above the liquid limit.",
                hint="Swap or check the two limits.",
            )
        line = 0.73 * (liquid - 20.0)
        result["plasticity_index"], result["a_line"] = ip, line
        if ip > max(0.9 * (liquid - 8.0), 0.0) * (1.0 + 1e-9):
            ctx.warn(
                "above_u_line",
                "The point lies above the U-line of the plasticity chart, where natural soils are not found. Check the two limits.",
            )
        above = ip >= line
        kind = "M" if not above or ip < 4.0 else "C" if ip > 7.0 else "MC"
    if fines > 50.0:
        level = "L" if liquid < 35.0 else "I" if liquid <= 50.0 else "H"
        if v["system"] == "uscs":
            level = "L" if liquid < 50.0 else "H"
        if v["organic"] == "yes":
            names = ("O" + level,)
        elif kind == "MC":
            names = ("CL", "ML")
        else:
            names = (kind + level,)
    else:
        first = "G" if gravel > 100.0 - fines - gravel else "S"
        names = ()
        if fines <= 12.0:
            sizes = [v["d10"], v["d30"], v["d60"]]
            if None in sizes:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: with 12 % fines or less, d10, d30 and d60 are needed.",
                    hint="Read them from the grading curve.",
                )
            if not sizes[0] <= sizes[1] <= sizes[2]:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: d10, d30 and d60 must not fall.",
                    hint="d60 is the largest: 60 % of the soil is finer.",
                )
            uniformity, curvature = sizes[2] / sizes[0], sizes[1] ** 2 / (sizes[0] * sizes[2])
            result["uniformity"], result["curvature"] = uniformity, curvature
            good = uniformity > (4.0 if first == "G" else 6.0) and 1.0 <= curvature <= 3.0
            names = (first + ("W" if good else "P"),)
        if fines >= 5.0:
            fine = "M" if kind == "MC" and fines <= 12.0 else kind
            names += tuple(first + letter for letter in fine)
    result["group"] = _number(names[0])
    result["second_group"] = _number(names[1]) if len(names) > 1 else 0.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Soil group from grading and plasticity (USCS and IS 1498)",
        version="1.0.0",
        summary="Group symbol of a soil from its fines, gravel, grain sizes and Atterberg limits, by IS 1498:1970 or by the Unified Soil Classification System that it is based on.",
        keywords=(
            "USCS",
            "Unified Soil Classification System",
            "soil classification",
            "plasticity chart",
            "A-line",
            "uniformity coefficient",
            "coefficient of curvature",
            "well graded gravel",
            "fat clay",
            "统一土分类",
            "塑性图",
            "土的分类",
            "不均匀系数",
            "曲率系数",
            "级配良好",
            "IS 1498",
        ),
        inputs=(
            Param(
                "fines",
                "Share of the dry sample that passes the 0.075 mm sieve.",
                unit="percent",
                symbol="p_f",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "gravel",
                "Share of the dry sample that stays on the 4.75 mm sieve. The rest is sand.",
                unit="percent",
                symbol="p_g",
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive(
                "d10", "Size that 10 % of the soil is finer than. Needed with 12 % fines or less.", "mm", "D_10", False
            ),
            positive("d30", "Size that 30 % of the soil is finer than.", "mm", "D_30", False),
            positive("d60", "Size that 60 % of the soil is finer than.", "mm", "D_60", False),
            positive(
                "liquid_limit",
                "Liquid limit of the part below 0.425 mm. Needed with 5 % fines or more.",
                "percent",
                "w_L",
                False,
            ),
            not_negative("plastic_limit", "Plastic limit of the same part.", "percent", "w_P", False),
            Param(
                "organic",
                "Whether the fines are organic: dark, with a smell, or with a liquid limit that drops below three quarters after drying in the oven.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most soils in the ground are inorganic",
            ),
            Param(
                "system",
                "is1498 splits fine soils at liquid limits of 35 and 50 %; uscs only at 50 %.",
                kind="choice",
                choices=("uscs", "is1498"),
            ),
        ),
        outputs=(
            Output(
                "group",
                "Group of the soil: 1 GW, 2 GP, 3 GM, 4 GC, 5 SW, 6 SP, 7 SM, 8 SC, 9 ML, 10 CL, 11 OL, 12 MI, 13 CI, 14 OI, 15 MH, 16 CH, 17 OH.",
                "1",
                "K_1",
            ),
            Output(
                "second_group",
                "Second symbol of a dual group such as GW-GM, with the same numbers; 0 when there is none.",
                "1",
                "K_2",
            ),
            Output("uniformity", "Uniformity coefficient.", "1", "C_u"),
            Output("curvature", "Coefficient of curvature.", "1", "C_c"),
            Output("plasticity_index", "Plasticity index.", "percent", "I_p"),
            Output("a_line", "Plasticity index of the A-line at this liquid limit.", "percent", "I_A"),
        ),
        formulas=(
            "C_u = D_60/D_10, C_c = D_30²/(D_10·D_60)",
            "I_p = w_L − w_P, I_A = 0.73·(w_L − 20)",
            "coarse for p_f ≤ 50 %, gravel when p_g is above half of the coarse part",
            "well graded: C_u > 4 for gravel, C_u > 6 for sand, 1 ≤ C_c ≤ 3",
            "silt for I_p < I_A or I_p < 4, clay for I_p > 7, both in between",
        ),
        assumptions=(
            "Grains above 75 mm are taken out before the shares are worked out.",
            "With 5 to 12 % fines the soil has two symbols; for a plasticity index of 4 to 7 the silt symbol is used then (3.5.2 of the standard).",
            "A point on the A-line counts as clay. The standard gives soils on a line a dual symbol.",
        ),
        limitations=(
            SCOPE,
            "Peat (Pt) and made ground are recognised by eye, not from these numbers.",
            "The group is a name, not a design value. Chinese codes sort soils in another way: see C-1102.",
        ),
        sources=(
            is1498(
                "3.1 to 3.5, Tables 3 and 4, Figure 1", "Shares, grading limits, plasticity chart and dual symbols."
            ),
            gec5("Equations 19 and 20", "A-line and U-line."),
        ),
        related=(
            "mechanical/C-1102",
            "mechanical/C-1103",
            "mechanical/C-1206",
        ),
        formula=_formula,
    )
)
