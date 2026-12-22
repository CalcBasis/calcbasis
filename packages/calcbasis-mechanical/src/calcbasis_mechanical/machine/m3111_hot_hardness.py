"""mechanical/M-3111 — hardness, life and load rating of rolling bearings at high temperature."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._bearing import BEARING_TYPE, EXPONENT
from ._strength import optional

CALC_ID = "mechanical/M-3111"
ZARETSKY = Source(
    title="Zaretsky, E. V.: Rolling Bearing Steels - A Technical and Historical Perspective (NASA/TM-2012-217445)",
    publisher="NASA, 2012",
    license_status="public_domain",
    section="equations 6 and 7, table 4",
    url="https://ntrs.nasa.gov/api/citations/20120008557/downloads/20120008557.pdf",
    note="Straight-line fits of short-term hot hardness, and the life factor that is 1 at 60 HRC.",
)
ROOM = 22.0
# material: (α, β, highest temperature in °C)
STEELS = {
    "AISI_52100": (92e-5, 1.6, 260.0),
    "AISI_M50": (133e-5, 1.4, 538.0),
    "AISI_8620": (73e-5, 1.7, 316.0),
    "CBS_600": (0.75e-5, 2.4, 316.0),
    "CBS_1000": (93e-5, 1.5, 538.0),
    "CBS_1000M": (340e-5, 1.3, 538.0),
    "Vasco_X2": (1.4e-5, 2.2, 538.0),
    "Super_Nitralloy": (1.3e-5, 2.3, 327.0),
}


def _formula(v, ctx):
    alpha, beta, top = STEELS[v["steel"]]
    warm = v["temperature"]
    if not 21.0 <= warm <= top:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {warm:g} °C is outside the range of 21 to {top:g} °C of the hardness data for this steel.",
            hint="Choose a steel for higher temperatures, or lower the temperature of the bearing.",
        )
    hardness = v["room_hardness"] - alpha * max(0.0, warm - ROOM) ** beta
    life = math.exp(0.1 * (hardness - 60.0))
    share = life ** (1.0 / EXPONENT[v["bearing_type"]])
    out = {
        "hot_hardness": hardness,
        "hardness_loss": v["room_hardness"] - hardness,
        "life_factor": life,
        "rating_factor": share,
    }
    if hardness < 58.0:
        ctx.warn(
            "too_soft",
            f"The hardness of {hardness:.3g} HRC is below 58 HRC, the least that rolling bearings should have.",
        )
    if v["dynamic_load_rating"] is not None:
        out["hot_load_rating"] = share * v["dynamic_load_rating"]
    if v["basic_life"] is not None:
        out["hot_life"] = life * v["basic_life"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bearing steel hardness at high temperature",
        version="1.0.0",
        summary="Hardness of bearing steels at the operating temperature and the factors by which life and dynamic load rating of a rolling "
        "bearing change with it.",
        keywords=(
            "hot hardness",
            "bearing temperature factor",
            "high temperature bearing",
            "bearing steel hardness",
            "M50 bearing",
            "52100 hardness temperature",
            "高温轴承",
            "高温硬度",
            "轴承温度系数",
            "轴承钢硬度",
            "硬度系数",
        ),
        inputs=(
            Param(
                "steel",
                "Steel of rings and rolling elements. AISI_52100 is the usual bearing steel (100Cr6, GCr15); AISI_M50 is a tool steel for "
                "hot bearings; the others are case hardened or nitrided.",
                kind="choice",
                choices=tuple(STEELS),
            ),
            Param("temperature", "Temperature of the bearing in service.", unit="degC", symbol="t"),
            Param(
                "room_hardness",
                "Hardness at room temperature, Rockwell C.",
                symbol="HRC_0",
                default=60.0,
                default_reason="hardness at which the life factor is 1",
                hard_min=50.0,
                hard_max=68.0,
                range_reason="hardness of rolling bearing steels",
            ),
            BEARING_TYPE,
            optional("dynamic_load_rating", "Dynamic load rating of the bearing.", "kN", "C"),
            optional("basic_life", "Life at normal temperature, for example from mechanical/M-3101.", "h", "L_10h"),
        ),
        outputs=(
            Output("hot_hardness", "Hardness in service, Rockwell C.", "1", "HRC_t"),
            Output("hardness_loss", "Loss of hardness, Rockwell C points.", "1", "ΔHRC"),
            Output("life_factor", "Factor for the life.", "1", "LF"),
            Output("rating_factor", "Factor for the dynamic load rating.", "1", "f_t"),
            Output("hot_load_rating", "Dynamic load rating in service.", "kN", "C_t"),
            Output("hot_life", "Life in service.", "h", "L_t"),
        ),
        formulas=(
            "ΔHRC = α·(t − 22 °C)^β, HRC_t = HRC_0 − ΔHRC",
            "AISI 52100: α = 0.00092, β = 1.6, up to 260 °C",
            "AISI M-50: α = 0.00133, β = 1.4, up to 538 °C",
            "LF = exp[0.1·(HRC_t − 60)], f_t = LF^(1/p)",
            "C_t = f_t·C, L_t = LF·L_10h",
        ),
        assumptions=(
            "Rings and rolling elements have the same steel and hardness.",
            "The hardness is that of a short time at temperature and comes back after cooling.",
        ),
        limitations=(
            "Above its tempering temperature a steel softens for good and changes its size; ask the bearing maker how the rings are stabilised.",
            "The oil gets thinner too, which often costs more life than the hardness; see mechanical/M-3102.",
            "Cage, seals and grease may stand less heat than the steel. Makers' catalogues give their own temperature factors.",
        ),
        sources=(ZARETSKY,),
        related=("mechanical/M-3101", "mechanical/M-3102", "mechanical/M-3208"),
        formula=_formula,
    )
)
