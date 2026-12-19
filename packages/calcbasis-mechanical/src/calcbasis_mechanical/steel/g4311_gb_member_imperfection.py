"""mechanical/G-4311 — GB 50017 member initial imperfection and equivalent uniform load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4311"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="5.2.2, expressions (5.2.2-1) and (5.2.2-2), Table 5.2.2",
    note="Member imperfection for direct analysis without material plasticity, including the effect of "
    "residual stress: half sine wave δ_0 = e_0·sin(π·x/l) with e_0/l of 1/400, 1/350, 1/300 and 1/250 for "
    "column curves a, b, c and d, or the equivalent uniform load q_0 = 8·N_k·e_0/l² with N_k the "
    "characteristic axial force. The commentary gives the balancing end reactions as q_0·l/2. Method cited; "
    "text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

# column curve -> l/e_0 of Table 5.2.2
BOW = {"a": 400.0, "b": 350.0, "c": 300.0, "d": 250.0}


def _formula(v, ctx):
    length = v["length"]
    bow = length / BOW[v["column_curve"]]
    out = {"bow": bow, "bow_ratio": 1.0 / BOW[v["column_curve"]]}
    x = v["position"]
    if x is not None:
        if x > length:
            raise CalcError(
                "invalid_value",
                "The position lies beyond the end of the member.",
                hint="Enter position as a distance from one end, not more than the member length.",
            )
        out["offset"] = 0.0 if x == length else bow * math.sin(math.pi * x / length)
    if v["axial_force"] is not None:
        q = 8.0 * v["axial_force"] * 1e3 * bow / length**2  # N/mm = kN/m
        out["equivalent_load"] = q
        out["end_reaction"] = q * length / 2.0 * 1e-3
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Member initial imperfection and equivalent load (GB 50017)",
        version="1.0.0",
        summary=(
            "Initial bow of a member for second-order direct analysis per GB 50017 clause 5.2.2: the "
            "mid-length value e_0 from the column curve, the half-sine offset at any point, and the "
            "equivalent uniform load with its end reactions."
        ),
        keywords=(
            "GB 50017 member initial imperfection",
            "initial bow e0 direct analysis",
            "equivalent uniform load member imperfection",
            "column curve imperfection e0/l",
            "构件初始缺陷",
            "构件综合缺陷代表值",
            "假想均布荷载",
            "直接分析法 初始弯曲",
        ),
        inputs=(
            Param(
                "column_curve",
                "Column curve a, b, c or d of the section for the axis considered (Tables 7.2.1-1 and 7.2.1-2).",
                kind="choice",
                choices=tuple(BOW),
            ),
            Param("length", "Length of the member.", unit="mm", symbol="l", **_POS),
            Param(
                "axial_force",
                "Characteristic axial force in the member, for the equivalent load.",
                unit="kN",
                symbol="N_k",
                required=False,
                **_POS,
            ),
            Param(
                "position",
                "Distance from one end at which the offset is wanted.",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("bow", "Initial deformation at mid-length.", "mm", "e_0"),
            Output("equivalent_load", "Equivalent uniform load.", "kN/m", "q_0"),
            Output("end_reaction", "Balancing reaction at each end, q_0·l/2.", "kN", "R_0"),
            Output("offset", "Initial deformation at the position x.", "mm", "δ_0"),
            Output("bow_ratio", "e_0/l.", "1", "e_0/l", intermediate=True),
        ),
        formulas=(
            "e_0/l = 1/400 (a), 1/350 (b), 1/300 (c), 1/250 (d)",
            "δ_0 = e_0·sin(π·x/l)",
            "q_0 = 8·N_k·e_0/l²",
            "R_0 = q_0·l/2",
        ),
        assumptions=("The imperfection is applied in the direction that is worst for the member.",),
        limitations=(
            "For direct analysis that does not follow the spread of plasticity. Plastic hinge and plastic zone "
            "analyses take member imperfections from clauses 5.5.8 and 5.5.9.",
            "The values combine geometric imperfection and residual stress; they are not erection tolerances.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4309", "mechanical/G-4310", "mechanical/G-4308", "mechanical/G-2302"),
        formula=_formula,
    )
)
