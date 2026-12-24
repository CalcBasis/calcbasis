"""mechanical/C-8004 — Dynamic stiffness of a machine foundation on piles (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, not_negative, positive
from ._machine import SCOPE

CALC_ID = "mechanical/C-8004"


def _formula(v, ctx):
    size = v["pile_size"]
    round_pile = v["pile_shape"] == "round"
    perimeter = math.pi * size if round_pile else 4.0 * size
    tip_area = math.pi * size**2 / 4.0 if round_pile else size**2
    shaft = sum(r["coefficient"] * perimeter * r["thickness"] for r in v["layers"])
    tip = v["tip_coefficient"] * tip_area
    single = shaft + tip
    if single <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the pile has no stiffness.", hint="Check layers and tip_coefficient."
        )
    piles = v["piles"]
    spacing = min(
        (math.hypot(p["x"] - q["x"], p["y"] - q["y"]) for i, p in enumerate(piles) for q in piles[:i]), default=None
    )
    if spacing is not None:
        if spacing < size:
            raise CalcError("invalid_value", f"{CALC_ID}: two piles overlap.", hint="Check x and y of the piles.")
        if not 4.0 * (1.0 - 1e-6) <= spacing / size <= 5.0 * (1.0 + 1e-6):
            ctx.warn(
                "spacing",
                f"The closest piles stand {spacing / size:.3g} pile sizes apart. The coefficients of the standard are for 4 to 5.",
            )
    result = {
        "pile_stiffness": single,
        "vertical_stiffness": single * len(piles),
        "rocking_stiffness_x": single * sum(p["y"] ** 2 for p in piles),
        "rocking_stiffness_y": single * sum(p["x"] ** 2 for p in piles),
        "tip_share": 100.0 * tip / single,
    }
    gain = v["embedment_factor"] * v["floor_factor"]
    for given, out, base in (
        ("ground_horizontal", "horizontal_stiffness", 0.6 if v["raked"] == "yes" else 0.4),
        ("ground_torsional", "torsional_stiffness", 0.4),
    ):
        ground = v[given]
        if ground is None:
            continue
        value = ground * (base + gain)
        if v["end_bearing"] == "yes" and base == 0.4:
            value = min(value, ground * gain)
        result[out] = value
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Dynamic stiffness of a machine foundation on piles (GB 50040)",
        version="1.0.0",
        summary="Springs of a machine foundation on piles against vertical, sliding, rocking and twisting vibration, from the soil along the shaft and at the tip, to GB 50040-2020, 3.4.13 to 3.4.18.",
        keywords=(
            "machine foundation on piles",
            "pile stiffness",
            "dynamic stiffness",
            "pile group",
            "raked piles",
            "动力机器基础",
            "桩基刚度",
            "单桩抗压刚度",
            "桩基抗弯刚度",
            "桩基抗剪刚度",
            "桩基抗扭刚度",
            "当量抗剪刚度系数",
            "斜桩",
            "GB 50040",
        ),
        inputs=(
            Param(
                "layers",
                "Soil along the pile, one row for each layer.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    Param("thickness", "Length of the pile in the layer.", unit="m", symbol="l_i", hard_min=0.0),
                    Param(
                        "coefficient",
                        "Coefficient of the shear stiffness along the shaft, from Table 3.4.14 (C_pτ in the standard).",
                        unit="kN/m**3",
                        symbol="C_si",
                        hard_min=0.0,
                    ),
                ),
            ),
            not_negative(
                "tip_coefficient", "Coefficient of the stiffness at the tip, from Table 3.4.15.", "kN/m**3", "C_pz"
            ),
            Param(
                "pile_shape",
                "Section of the piles.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Diameter or side of the piles.", "m", "d"),
            Param(
                "piles",
                "Places of all piles.",
                kind="table",
                min_rows=1,
                max_rows=400,
                fields=(
                    Param("x", "Place along x, from the centre of the base.", unit="m", symbol="x_i"),
                    Param("y", "Place along y, from the centre of the base.", unit="m", symbol="y_i"),
                ),
            ),
            positive(
                "ground_horizontal",
                "Stiffness of the same base on natural ground against sliding, without embedment and floor (C-8002).",
                "kN/m",
                "K_x",
                False,
            ),
            positive(
                "ground_torsional",
                "Stiffness of the same base on natural ground against twisting, without embedment and floor (C-8002).",
                "kN*m/rad",
                "K_ψ",
                False,
            ),
            Param(
                "embedment_factor",
                "Factor of embedment, (1 + 1.2·δ_d)² (C-8002 without a floor).",
                unit="1",
                symbol="α",
                default=1.0,
                default_reason="embedment is left out",
                hard_min=1.0,
                hard_max=2.96,
            ),
            Param(
                "floor_factor",
                "Factor for a base joined to a rigid floor, 1.0 to 1.4.",
                unit="1",
                symbol="α_1",
                default=1.0,
                default_reason="the block is not joined to a floor",
                hard_min=1.0,
                hard_max=1.4,
            ),
            Param(
                "raked",
                "Are the piles raked steeper than 1 in 6?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most piles are vertical",
            ),
            Param(
                "end_bearing",
                "Do the piles stand on their tips, or has the soil below the base 200 kPa or more? The stiffness then cannot exceed that of natural ground.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="friction piles in weaker soil",
            ),
        ),
        outputs=(
            Output("vertical_stiffness", "Stiffness against vertical movement.", "kN/m", "K_pz"),
            Output("rocking_stiffness_x", "Stiffness against rocking about the x axis.", "kN*m/rad", "K_pθ"),
            Output("rocking_stiffness_y", "Stiffness against rocking about the y axis.", "kN*m/rad", "K_pφ"),
            Output("horizontal_stiffness", "Stiffness against sliding.", "kN/m", "K_px"),
            Output("torsional_stiffness", "Stiffness against twisting.", "kN*m/rad", "K_pψ"),
            Output("pile_stiffness", "Vertical stiffness of one pile.", "kN/m", "k_pz"),
            Output("tip_share", "Part of the pile stiffness that comes from the tip.", "percent", "s_t"),
        ),
        formulas=(
            "k_pz = Σ C_si·u·l_i + C_pz·A_p, u the perimeter, A_p the section",
            "K_pz = n_p·k_pz",
            "K_pθ = k_pz·Σ y_i², K_pφ = k_pz·Σ x_i²",
            "K_px = K_x·(0.4 + α·α_1), raked piles: K_x·(0.6 + α·α_1)",
            "K_pψ = K_ψ·(0.4 + α·α_1)",
            "end_bearing: K_px ≤ K_x·α·α_1, K_pψ ≤ K_ψ·α·α_1",
        ),
        assumptions=(
            "Without embedment and floor the factors are 1.4 and 1.6, as the standard gives them.",
            "Along the shaft the table gives, in kN/m³: mud 6000 to 7000, muddy soil 8000, soft plastic clay 7000 to 10000, plastic clay 10000 to 15000, hard plastic clay 15000 to 25000, silt and fine sand 10000 to 15000, medium to gravelly sand 20000 to 25000, gravel 15000 to 30000.",
            "At the tip it gives about 500000 to 2000000 kN/m³, by soil and depth.",
            "The upper bound for end_bearing uses natural ground with the same embedment and floor.",
        ),
        limitations=(
            SCOPE,
            "The formula for sliding with embedment is a picture that the readable copy does not show. It follows here from the one for twisting and from the one for raked piles, and gives 1.4·K_x without embedment.",
            "These rules are for driven piles and for piles cast in a driven tube. Bored piles need tests on site (3.4.12).",
            "The mass that moves with the piles is not included here (3.4.19).",
        ),
        sources=(gb50040("3.4.12 to 3.4.18", "Stiffness of single piles and of pile foundations in all directions."),),
        related=(
            "mechanical/C-8001",
            "mechanical/C-8002",
            "mechanical/C-8101",
            "mechanical/C-6001",
        ),
        formula=_formula,
    )
)
