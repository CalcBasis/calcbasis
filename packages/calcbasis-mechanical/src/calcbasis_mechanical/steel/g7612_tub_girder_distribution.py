"""mechanical/G-7612 — live load distribution of straight tub girder bridges, AASHTO LRFD Table 4.6.2.2.2b-1."""

from __future__ import annotations

from math import atan, cos

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7612"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    lanes, tubs = v["design_lanes"], v["girders"]
    ratio = lanes / tubs
    if not 0.5 <= ratio <= 1.5:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: lanes over girders is {ratio:.2f}, outside 0.5 to 1.5. No result is returned.",
            hint="Use a grid or finite element analysis with torsion.",
        )
    strength = 0.05 + 0.85 * ratio + 0.425 / lanes
    single = 0.05 + 0.85 / tubs + 0.425
    out = {"distribution_factor": strength, "one_lane_factor": single, "lane_ratio": ratio}
    if v["lane_moment"] is not None:
        out["girder_moment"] = strength * v["lane_moment"]
    if v["lane_shear"] is not None:
        out["girder_shear"] = strength * v["lane_shear"]
        out["web_shear"] = out["girder_shear"] / (2.0 * cos(atan(v["web_slope"])))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Live load distribution factor of straight steel tub girders (AASHTO LRFD)",
        version="1.0.0",
        summary="Number of design lanes that each steel tub girder carries in a straight bridge, for strength and for one lane, with the moment of the girder and the shear along each sloped web.",
        keywords=(
            "tub girder live load distribution factor",
            "steel box girder bridge lanes per girder AASHTO",
            "Table 4.6.2.2.2b-1 multiple steel box girders",
            "钢箱梁桥 活载 横向分布系数",
            "槽形钢梁 车道 分布 AASHTO",
            "斜腹板 剪力 槽形梁",
        ),
        inputs=(
            Param(
                "design_lanes",
                "Number of design lanes on the roadway.",
                unit="1",
                symbol="N_L",
                whole=True,
                hard_min=1.0,
                hard_max=20.0,
            ),
            Param("girders", "Number of tub girders.", unit="1", symbol="N_b", whole=True, hard_min=1.0, hard_max=20.0),
            Param("lane_moment", "Live load moment of one lane.", unit="kN*m", symbol="M_1", required=False, **_POS),
            Param("lane_shear", "Live load shear of one lane.", unit="kN", symbol="V_1", required=False, **_POS),
            Param(
                "web_slope",
                "Slope of the webs: horizontal over vertical. 0.25 for 1:4.",
                unit="1",
                symbol="s_w",
                default=0.25,
                default_reason="Usual slope of 1:4.",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output(
                "distribution_factor",
                "Distribution factor for bending and shear of one tub girder, in lanes.",
                "1",
                "g",
            ),
            Output("one_lane_factor", "Factor with one lane loaded.", "1", "g_1"),
            Output("girder_moment", "Live load moment of one tub girder.", "kN*m", "M"),
            Output("girder_shear", "Live load shear of one tub girder.", "kN", "V"),
            Output("web_shear", "Shear along one sloped web.", "kN", "V_i"),
            Output("lane_ratio", "Lanes over girders.", "1", "N_L/N_b", intermediate=True),
        ),
        formulas=(
            "g = 0.05 + 0.85·N_L/N_b + 0.425/N_L",
            "0.5 ≤ N_L/N_b ≤ 1.5",
            "One lane: g_1 = 0.05 + 0.85/N_b + 0.425",
            "M = g·M_1, V = g·V_1",
            "V_i = V/(2·cos θ), tan θ = s_w",
        ),
        assumptions=(
            "The bridge is straight, with a concrete deck and tub girders of equal spacing.",
            "Both webs of a tub carry the same shear.",
        ),
        limitations=(
            "Torsion from curvature or skew is not included.",
            "The section rules for special restrictions of AASHTO 6.11.2.3 must be met.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("straight_tub", "7.1 (pages 24 to 25)", "Three lanes on two tubs give 1.467 lanes."),),
        related=(
            "mechanical/G-7611",
            "mechanical/G-7613",
            "mechanical/G-7180",
        ),
        formula=_formula,
    )
)
