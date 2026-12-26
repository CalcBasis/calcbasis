"""mechanical/J-4408 — shear resistance of a masonry wall strengthened with wire ropes in polymer mortar (GB 50702)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import OLD_SHEAR, SHEAR_DESIGN, STRENGTHENING_SCOPE, between, gb50702, scope_error, with_new_shear

CALC_ID = "mechanical/J-4408"


_STRENGTH = {  # Table 10.1.4, design strength in MPa
    "stainless_1800": 1100.0,
    "stainless_1700": 1050.0,
    "galvanized_1650": 1050.0,
    "galvanized_1560": 1000.0,
    "stainless_strand": 1050.0,
    "galvanized_strand": 1100.0,
}
_AREA = {  # Table 10.1.6, mm² of a rope 6x7+IWS
    "2.4": 2.81,
    "2.5": 3.02,
    "3.0": 3.94,
    "3.05": 4.45,
    "3.2": 4.71,
    "3.6": 6.16,
    "4.0": 7.45,
    "4.2": 7.79,
    "4.5": 9.62,
}
_SHARE = (0.40, 0.50, 0.55, 0.60, 0.60)  # Table 10.2.2, height over length 0.4, 0.6 ... 1.2


def _formula(v, ctx):
    ratio, size, rope = v["wall_ratio"], v["diameter"], v["rope"]
    if not 0.4 - 1e-9 <= ratio <= 1.2 + 1e-9:
        raise scope_error(CALC_ID, "Table 10.2.2 holds for a height over length of 0.4 to 1.2.", "Use another method.")
    if rope.endswith("strand") and size != "2.5":
        raise scope_error(CALC_ID, "the code has the strand 1x19 with 2.5 mm only.", "Choose 2.5 or a rope.")
    if rope.startswith("galvanized") and size == "2.4":
        raise scope_error(CALC_ID, "the code has galvanized ropes from 2.5 mm.", "Choose 2.5 or a stainless rope.")
    if rope.startswith("stainless") and float(size) > 4.0:
        raise scope_error(CALC_ID, "the design strengths of stainless ropes end at 4.0 mm.", "Choose a thinner rope.")
    place = min(max((ratio - 0.4) / 0.2, 0.0), 4.0)
    first = min(int(place), 3)
    factor = between(_SHARE[first], _SHARE[first + 1], place - first)
    area = 3.73 if rope.endswith("strand") else _AREA[size]
    strength = 0.28 * _STRENGTH[rope]
    out = with_new_shear(v, ctx, factor * strength * v["ropes"] * area / 1000.0, 0.9, 1.4)
    return out | {
        "rope_strength": strength,
        "rope_area": area,
        "work_factor": factor,
        "limit": 1.4 * v["masonry_resistance"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear resistance of a masonry wall strengthened with wire ropes in polymer mortar (GB 50702)",
        version="1.0.0",
        summary="Shear resistance, with or without an earthquake, of a masonry wall with a net of thin steel wire ropes in polymer mortar.",
        keywords=(
            "wire rope mesh",
            "steel wire rope",
            "polymer mortar",
            "钢丝绳网",
            "钢绞线网",
            "聚合物砂浆",
            "shear strengthening",
            "seismic strengthening",
            "抗剪加固",
            "抗震加固",
            "受剪承载力",
            "masonry strengthening",
            "retrofit",
            "GB 50702",
            "砌体加固",
            "加固",
        ),
        inputs=(
            Param(
                "force",
                "Design shear force in the plane of the wall.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            SHEAR_DESIGN,
            OLD_SHEAR,
            Param(
                "wall_ratio",
                "Height over length of the wall, 0.4 to 1.2.",
                symbol="r_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rope",
                "Rope 6x7+IWS of stainless or galvanized steel with its characteristic strength in MPa, or a strand 1x19 of 2.5 mm.",
                kind="choice",
                choices=(
                    "stainless_1800",
                    "stainless_1700",
                    "galvanized_1650",
                    "galvanized_1560",
                    "stainless_strand",
                    "galvanized_strand",
                ),
            ),
            Param(
                "diameter",
                "Nominal diameter of the rope in mm. The strand has 2.5.",
                kind="choice",
                choices=("2.4", "2.5", "3.0", "3.05", "3.2", "3.6", "4.0", "4.2", "4.5"),
            ),
            Param(
                "ropes",
                "Number of horizontal ropes that the inclined crack crosses, on both faces together.",
                symbol="n",
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("resistance", "Shear resistance of the strengthened wall.", "kN", "V_R"),
            Output(
                "added_resistance",
                "Part of the ropes, over the seismic factor of 0.9 with an earthquake.",
                "kN",
                "V_rw",
            ),
            Output("gain", "Resistance after strengthening over that of the old wall.", "1", "r_V"),
            Output(
                "rope_strength",
                "Strength of the ropes that counts for shear, 0.28 times the design strength.",
                "MPa",
                "f_rw",
            ),
            Output("rope_area", "Area of one rope, Table 10.1.6.", "mm**2", "A_rw"),
            Output("work_factor", "Share of the ropes that works, Table 10.2.2.", "1", "α_rw"),
            Output("limit", "Largest resistance that the code allows after strengthening.", "kN", "V_max"),
        ),
        formulas=(
            "V_rw = α_rw·f_rw·n·A_rw",
            "f_rw = 0.28·design strength of Table 10.1.4",
            "V_R = V_m + V_rw ≤ 1.4·V_m, with an earthquake V_m + V_rw/0.9",
            "U = V/V_R",
        ),
        assumptions=(
            "The ropes are anchored at the ends of the wall.",
            "The two design strengths of a rope belong to its two characteristic strengths, the higher to the higher.",
            "Between the values of Table 10.2.2 straight lines are used.",
        ),
        limitations=(
            STRENGTHENING_SCOPE,
            "The old units must reach MU7.5 and the old mortar M1.0. Not for decayed masonry.",
            "The temperature must stay below 60 °C, and the mortar needs protection against fire.",
            "The old wall alone must still carry the loads without the earthquake.",
        ),
        sources=(
            gb50702(
                "4.4.3, 10.1.2 to 10.1.6, 10.2.1 to 10.3.2",
                "Equations 10.2.1-1 to 10.3.2-2, Tables 4.4.3, 10.1.4, 10.1.6 and 10.2.2.",
            ),
        ),
        related=(
            "mechanical/J-2203",
            "mechanical/J-4005",
            "mechanical/J-4404",
            "mechanical/J-4407",
            "mechanical/J-4411",
        ),
        formula=_formula,
    )
)
