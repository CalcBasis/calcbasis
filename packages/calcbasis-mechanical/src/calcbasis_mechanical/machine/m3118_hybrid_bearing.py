"""mechanical/M-3118 — life and contact stress of hybrid bearings with ceramic rolling elements."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-3118"
HYBRID = Source(
    title="Zaretsky, E. V.; Vlcek, B. L.; Hendricks, R. C.: Effect of Silicon Nitride Balls and Rollers on Rolling Bearing Life "
    "(NASA/TM-2005-213061)",
    publisher="NASA, 2005",
    license_status="public_domain",
    section="equations 11 to 17, tables 1, 2, 5 and 6",
    url="https://ntrs.nasa.gov/api/citations/20050175860/downloads/20050175860.pdf",
    note="The stress on the steel rings rises because the ceramic is stiffer. The part of the life that belongs to the steel rolling "
    "elements is taken out (Zaretsky's rule) with a Weibull slope of 1.11. Table 6 is a verification case.",
)
SLOPE = 1.11
# type: (life exponent p, stress exponent z of the modulus, share of the outer ring, share of the inner ring in the rolling elements,
#        life of the outer over that of the inner ring in table 5)
KINDS = {
    "deep_groove_ball": (3.0, 2.0 / 3.0, 1.0, 0.0, 14029.0 / 4873.0),
    "angular_contact_ball": (3.0, 2.0 / 3.0, 0.0, 1.0, 4999.0 / 1613.0),
    "cylindrical_roller": (4.0, 0.5, 1.0, 0.0, 2.0),
}


def _formula(v, ctx):
    p, z, with_outer, with_inner, usual = KINDS[v["bearing_type"]]
    ratio = v["ring_life_ratio"] if v["ring_life_ratio"] is not None else usual
    steel = (1.0 - v["steel_poisson_ratio"] ** 2) / v["steel_modulus"]
    ceramic = (1.0 - v["ceramic_poisson_ratio"] ** 2) / v["ceramic_modulus"]
    stiffer = 2.0 * steel / (steel + ceramic)
    stress = stiffer**z
    exponent = p / (1.0 / 3.0 if z > 0.6 else 0.5)
    rings = stress**-exponent
    outer = ratio**-SLOPE
    whole = 1.0 + outer + with_outer * outer + with_inner
    life = rings * (whole / (1.0 + outer)) ** (1.0 / SLOPE)
    out = {
        "stress_ratio": stress,
        "ring_life_factor": rings,
        "life_factor": life,
        "rating_factor": life ** (1.0 / p),
        "static_factor": stress ** (-3.0 if z > 0.6 else -2.0),
        "modulus_ratio": stiffer,
    }
    if v["dynamic_load_rating"] is not None:
        out["hybrid_load_rating"] = out["rating_factor"] * v["dynamic_load_rating"]
    if v["static_load_rating"] is not None:
        out["hybrid_static_rating"] = out["static_factor"] * v["static_load_rating"]
    if v["steel_life"] is not None:
        out["hybrid_life"] = life * v["steel_life"]
    if v["steel_pressure"] is not None:
        out["hybrid_pressure"] = stress * v["steel_pressure"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hybrid ceramic bearing life and stress",
        version="1.0.0",
        summary="Contact stress, theoretical life and load ratings of a hybrid rolling bearing with silicon nitride balls or rollers in steel "
        "rings, compared with the same bearing all in steel.",
        keywords=(
            "hybrid bearing",
            "ceramic ball bearing",
            "silicon nitride",
            "Si3N4 balls",
            "hybrid bearing life",
            "ISO 20056",
            "混合陶瓷轴承",
            "陶瓷球轴承",
            "氮化硅",
            "陶瓷轴承寿命",
            "陶瓷滚动体",
        ),
        inputs=(
            Param(
                "bearing_type",
                "Type of the bearing; it sets the contact (point or line) and which ring the rolling elements are like in life.",
                kind="choice",
                choices=tuple(KINDS),
            ),
            optional("dynamic_load_rating", "Dynamic load rating of the bearing in steel.", "kN", "C"),
            optional("static_load_rating", "Static load rating of the bearing in steel.", "kN", "C_0"),
            optional("steel_life", "Life of the bearing in steel at the same load.", "h", "L_s"),
            optional("steel_pressure", "Largest Hertz pressure of the bearing in steel.", "MPa", "p_s"),
            optional(
                "ring_life_ratio",
                "Life of the outer ring over that of the inner ring. Left out, the value of the example of the same type in the source is "
                "used: 2.88, 3.10 and 2.",
                None,
                "λ_L",
            ),
            positive(
                "ceramic_modulus",
                "Modulus of elasticity of the ceramic.",
                "GPa",
                "E_c",
                required=False,
                default=310.0,
                default_reason="silicon nitride",
            ),
            Param(
                "ceramic_poisson_ratio",
                "Poisson's ratio of the ceramic.",
                symbol="ν_c",
                default=0.29,
                default_reason="silicon nitride",
                hard_min=0.0,
                hard_max=0.5,
            ),
            positive(
                "steel_modulus",
                "Modulus of elasticity of the rings.",
                "GPa",
                "E_s",
                required=False,
                default=210.0,
                default_reason="bearing steel",
            ),
            Param(
                "steel_poisson_ratio",
                "Poisson's ratio of the rings.",
                symbol="ν_s",
                default=0.3,
                default_reason="bearing steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output(
                "life_factor",
                "Life of the hybrid bearing over that of the bearing in steel at the same load.",
                "1",
                "LF",
            ),
            Output("stress_ratio", "Contact stress over that in the bearing in steel.", "1", "s"),
            Output("rating_factor", "Factor for the dynamic load rating.", "1", "f_C"),
            Output("static_factor", "Load over that in steel at the same contact stress.", "1", "f_0"),
            Output("hybrid_life", "Life of the hybrid bearing.", "h", "L_h"),
            Output("hybrid_load_rating", "Dynamic load rating of the hybrid bearing.", "kN", "C_h"),
            Output("hybrid_static_rating", "Static load rating at the same stress on the rings.", "kN", "C_0h"),
            Output("hybrid_pressure", "Largest Hertz pressure of the hybrid bearing.", "MPa", "p_h"),
            Output("ring_life_factor", "Life factor of the rings alone.", "1", "LF_r"),
            Output("modulus_ratio", "Stiffness of the pair over that of steel on steel.", "1", "e", intermediate=True),
        ),
        formulas=(
            "e = 2·a_s/(a_s + a_c), a_s = (1 − ν_s²)/E_s, a_c = (1 − ν_c²)/E_c",
            "balls: s = e^(2/3), LF_r = s^(−9); rollers: s = e^(1/2), LF_r = s^(−8)",
            "x = λ_L^(−1.11)",
            "deep groove and roller bearings: LF = LF_r·[(1 + 2·x)/(1 + x)]^(1/1.11)",
            "angular contact bearings: LF = LF_r·[(2 + x)/(1 + x)]^(1/1.11)",
            "f_C = LF^(1/p), p = 3 (balls), 4 (rollers); f_0 = s^(−3) (balls), s^(−2) (rollers)",
            "L_h = LF·L_s, C_h = f_C·C, C_0h = f_0·C_0, p_h = s·p_s",
        ),
        assumptions=(
            "Same geometry and load; the ceramic rolling elements do not fail.",
            "The roller bearing uses the exponent 4 of the source instead of 10/3.",
        ),
        limitations=(
            "The factors are theoretical. The source itself reports that hybrid bearings in service last longer than calculated.",
            "At high speed the light rolling elements load the outer ring less; that gain is not counted here.",
            "ISO 20056-1 and -2 were not read; ratings by these standards may differ.",
        ),
        sources=(HYBRID,),
        related=("mechanical/M-3003", "mechanical/M-3101", "mechanical/M-3117"),
        formula=_formula,
    )
)
