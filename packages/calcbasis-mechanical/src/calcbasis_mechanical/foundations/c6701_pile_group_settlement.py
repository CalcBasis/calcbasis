"""mechanical/C-6701 — Settlement of a pile group (JGJ 94, equivalent layers)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj94, not_negative, positive
from ._ground import _between as between
from ._ground import by_layers, corner

CALC_ID = "mechanical/C-6701"
SCOPE = "Follows JGJ 94-2008, with GB 55003-2021 where it replaces it. Regional codes may set other values."


def _formula(v, ctx):
    long, short, p = max(v["cap_length"], v["cap_width"]), min(v["cap_length"], v["cap_width"]), v["net_pressure"]
    count, size = v["pile_count"], v["pile_size"]
    row = v["short_row"] if v.get("short_row") is not None else math.sqrt(count * short / long)
    if row <= 1.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: this is a single pile or a single row.",
            hint="5.5.14 of the code covers single piles and single rows.",
        )
    spacing = (1.0 if v["shape"] == "round" else 0.886) * math.sqrt(long * short / count) / size
    if spacing > 6.0 * (1.0 + 1e-6):
        ctx.warn(
            "wide_spacing",
            f"The mean spacing is {spacing:.3g} diameters. The method is for up to 6; see 5.5.14 of the code.",
        )
    equal = v["factor_c0"] + (row - 1.0) / (v["factor_c1"] * (row - 1.0) + v["factor_c2"])

    def stress(z):
        return 4.0 * p * corner(short / 2.0, long / 2.0, z)

    found = by_layers(stress, v["layers"], short / 2.0, 0.0)
    factor = (
        v["experience_factor"]
        if v.get("experience_factor") is not None
        else between(found["modulus"], (10.0, 15.0, 20.0, 35.0, 50.0), (1.2, 0.9, 0.65, 0.5, 0.4))
    )
    own = v["tip_stress"] + sum(r["thickness"] * r["unit_weight"] for r in v["layers"])
    lowest = stress(found["depth"])
    if lowest > 0.2 * own * (1.0 + 1e-6):
        ctx.warn(
            "too_shallow",
            f"At the lowest layer the added stress is {100.0 * lowest / own:.3g} % of the weight of the soil. Add layers until it is 20 % or less (5.5.8).",
        )
    return {
        "settlement": factor * v["installation_factor"] * equal * found["settlement"],
        "block_settlement": found["settlement"],
        "equivalent_factor": equal,
        "experience_factor_used": factor,
        "mean_modulus": found["modulus"],
        "short_row_count": row,
        "mean_spacing": spacing,
        "slenderness": v["pile_length"] / size,
        "cap_ratio": long / short,
        "depth": found["depth"],
        "lowest_stress": lowest,
        "stress_ratio": 100.0 * lowest / own,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of a pile group (JGJ 94, equivalent layers)",
        version="1.0.0",
        summary="Final settlement at the middle of a pile group with a spacing of up to six diameters, by layers below the pile tips with the equivalent settlement factor, to JGJ 94-2008, 5.5.6 to 5.5.11.",
        keywords=(
            "打了桩的房子会沉降多少",
            "打桩后的房子沉降",
            "pile group settlement",
            "settlement of piles",
            "equivalent settlement factor",
            "layer method",
            "pile foundation",
            "桩基沉降",
            "群桩沉降",
            "等效作用分层总和法",
            "桩基等效沉降系数",
            "沉降计算经验系数",
            "ψe",
            "沉降量",
            "JGJ 94",
        ),
        inputs=(
            positive("cap_length", "Long side of the cap.", "m", "L_c"),
            positive("cap_width", "Short side of the cap.", "m", "B_c"),
            positive(
                "net_pressure", "Mean added pressure below the cap under the quasi-permanent loads.", "kPa", "p_0"
            ),
            Param("pile_count", "Number of piles.", unit="1", symbol="n", hard_min=2.0, whole=True),
            Param(
                "shape",
                "Section of the pile.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Diameter, or side of a square pile.", "m", "d"),
            positive("pile_length", "Length of the piles.", "m", "l"),
            Param(
                "short_row",
                "Number of piles along the short side, for a regular grid. Without it, from the number of piles.",
                unit="1",
                symbol="n_b0",
                required=False,
                hard_min=1.0,
            ),
            not_negative(
                "factor_c0",
                "Factor C_0 from Appendix E of the code, for the spacing, the slenderness and the sides of the cap.",
                "1",
                "C_0",
            ),
            positive("factor_c1", "Factor C_1 from Appendix E.", "1", "C_1"),
            positive("factor_c2", "Factor C_2 from Appendix E.", "1", "C_2"),
            positive("tip_stress", "Vertical stress from the own weight of the soil at the pile tips.", "kPa", "σ_c0"),
            Param(
                "layers",
                "Soil layers below the pile tips, down to the depth of the calculation.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    positive("thickness", "Thickness of the layer.", "m", "h_i"),
                    positive("modulus", "Compression modulus from the own weight to the full stress.", "MPa", "E_si"),
                    positive(
                        "unit_weight",
                        "Unit weight, the buoyant one below the water table.",
                        "kN/m**3",
                        "γ_i",
                        hard_max=30.0,
                    ),
                ),
            ),
            positive("experience_factor", "Regional factor. Without it, Table 5.5.11.", "1", "ψ_0", False),
            positive(
                "installation_factor",
                "Factor for the way the piles are made: 0.7 to 0.8 for bored piles with grouted tips, 1.3 to 1.8 for driven piles in saturated soil.",
                "1",
                "ψ_i",
                default=1.0,
                hard_max=3.0,
                default_reason="bored piles without grouting",
            ),
        ),
        outputs=(
            Output("settlement", "Final settlement at the middle of the cap.", "mm", "s"),
            Output("block_settlement", "Settlement of a solid block, without factors.", "mm", "s_1"),
            Output("equivalent_factor", "Equivalent settlement factor.", "1", "ψ_e"),
            Output("experience_factor_used", "Factor from experience.", "1", "ψ"),
            Output("mean_modulus", "Mean compression modulus.", "MPa", "E_m"),
            Output("short_row_count", "Number of piles along the short side.", "1", "n_b"),
            Output("mean_spacing", "Mean spacing over the diameter, for Appendix E.", "1", "s_a/d"),
            Output("slenderness", "Length over the diameter, for Appendix E.", "1", "l/d"),
            Output("cap_ratio", "Sides of the cap, for Appendix E.", "1", "L_c/B_c"),
            Output("depth", "Depth of the calculation below the tips.", "m", "z_n"),
            Output("lowest_stress", "Added stress at that depth.", "kPa", "σ_z"),
            Output("stress_ratio", "Added stress over the own weight there.", "percent", "σ_z/σ_c"),
        ),
        formulas=(
            "s = ψ·ψ_i·ψ_e·s_1",
            "s_1 = 4·p_0·Σ (z_i·a_i − z_(i−1)·a_(i−1))/E_si",
            "a_i: mean stress factor below the corner of L_c/2 by B_c/2, over the depth z_i",
            "ψ_e = C_0 + (n_b − 1)/(C_1·(n_b − 1) + C_2)",
            "n_b = √(n·B_c/L_c) without short_row",
            "E_m = Σ A_i/Σ (A_i/E_si), A_i: area of the stress in layer i",
            "ψ from E_m: 10 MPa 1.2; 15 MPa 0.9; 20 MPa 0.65; 35 MPa 0.5; 50 MPa 0.4",
            "round: s_a/d = √(A/n)/d; square: s_a/d = 0.886·√(A/n)/d",
            "depth: σ_z ≤ 0.2·σ_c",
        ),
        assumptions=(
            "The load acts on the plane of the pile tips, over the area of the cap and with the pressure below the cap. The shortening of the piles is left out.",
            "The mean stress factors come from the exact stress below a loaded rectangle, not from Appendix D.",
            "Between the values of Table 5.5.11 the calculation uses straight lines, as the code says.",
        ),
        limitations=(
            SCOPE,
            "The tables of Appendix E are not part of this calculation. Run it once with rough factors to see s_a/d, l/d and L_c/B_c, then read C_0, C_1 and C_2 from the code.",
            "Only for spacings up to six diameters and more than one row.",
            "Neighbouring footings add to the settlement; they are not included.",
            "The code sets the driving factor by the spacing, the number of piles, the soil and the speed of driving.",
        ),
        sources=(
            jgj94("5.5.6 to 5.5.11, Table 5.5.11", "Equivalent layer method for pile groups."),
            jgj94("Appendix E", "Tables of C_0, C_1 and C_2, not copied here."),
        ),
        related=(
            "mechanical/C-3001",
            "mechanical/C-6705",
            "mechanical/C-6706",
            "mechanical/C-6001",
        ),
        formula=_formula,
    )
)
