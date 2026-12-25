"""mechanical/G-7711 — walking comfort of a light steel joist floor by point load deflection, after TI 809-07."""

from __future__ import annotations

from math import cos, pi

from calcbasis import CalcError, Calculation, Output, Param, register

from ._strap_panel import strap_manual

CALC_ID = "mechanical/G-7711"
POUND = 4.4482216152605  # N
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    span, spacing, modulus = v["span"], v["joist_spacing"], v["elastic_modulus"]
    single = 255.0 * POUND * span**3 / (48.0 * modulus * v["joist_inertia"])
    across = v["board_modulus"] * v["board_thickness"] ** 3 / 12.0
    along = modulus * v["joist_inertia"] / spacing
    reach = 1.06 * (across / along) ** 0.25 * span
    if reach > 10000.0 * spacing:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: more than 10000 joists would share the load.",
            hint="Check joist_spacing.",
        )
    side = int((reach - 1e-9) // spacing)
    if v["joists_each_side"] is not None:
        side = min(side, int(v["joists_each_side"]))
    number = 1.0 + 2.0 * sum(cos(pi * i * spacing / (2.0 * reach)) for i in range(1, side + 1))
    floor = single / number
    critical = 25.4 * 37.32 / (span / 25.4) ** 1.3
    ratio = floor / critical
    if ratio > 1.1:
        ctx.warn(
            "unacceptable",
            "The floor is likely to annoy people when somebody walks. Use stiffer joists, a smaller spacing or a thicker board.",
        )
    elif ratio >= 1.0:
        ctx.warn("marginal", "The floor is on the limit. Expect complaints from some people.")
    return {
        "use": ratio,
        "floor_deflection": floor,
        "critical_deflection": critical,
        "joist_deflection": single,
        "effective_joists": number,
        "effective_reach": reach,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Light steel joist floor: walking comfort from the deflection under a point load, TI 809-07",
        version="1.0.1",
        summary="Quick vibration check of a residential floor on cold-formed steel joists: deflection of the floor under 1.13 kN at mid-span, shared by the joists that act together, against the critical value for the span.",
        keywords=(
            "cold-formed joist floor vibration",
            "residential steel floor walking comfort",
            "Onysko criterion point load deflection",
            "effective number of joists floor",
            "轻钢搁栅 楼板 振动 舒适度",
            "冷弯搁栅 楼盖 集中荷载 挠度",
            "住宅 轻钢楼板 走动 颤动",
        ),
        inputs=(
            Param("span", "Span of the joists.", unit="mm", symbol="L", **_POS),
            Param("joist_spacing", "Spacing of the joists.", unit="mm", symbol="S", **_POS),
            Param("joist_inertia", "Second moment of area of one joist.", unit="mm^4", symbol="I", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the joists.",
                unit="MPa",
                symbol="E",
                default=203395.0,
                default_reason="Manual, 29,500 ksi.",
                **_POS,
            ),
            Param("board_thickness", "Thickness of the floor board.", unit="mm", symbol="t", **_POS),
            Param(
                "board_modulus",
                "Modulus of elasticity of the floor board across the joists.",
                unit="MPa",
                symbol="E_c",
                **_POS,
            ),
            Param(
                "joists_each_side",
                "Joists on each side of the middle one. Leave out for a wide floor.",
                unit="1",
                symbol="n_s",
                whole=True,
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output(
                "use",
                "Deflection of the floor over the critical one. Below 1 is good, up to 1.1 is marginal.",
                "1",
                "η",
            ),
            Output("floor_deflection", "Deflection of the floor under the point load.", "mm", "δ_o"),
            Output("critical_deflection", "Critical deflection for this span.", "mm", "y_c"),
            Output("joist_deflection", "Deflection of one joist alone.", "mm", "δ_1", intermediate=True),
            Output("effective_joists", "Number of joists that act together.", "1", "N_e"),
            Output(
                "effective_reach",
                "Distance from the middle joist to the edge of the part that helps.",
                "mm",
                "x_o",
                intermediate=True,
            ),
        ),
        formulas=(
            "δ_1 = F·L³/(48·E·I); F = 1.134 kN (255 lb)",
            "D_x = E_c·t³/12; D_y = E·I/S; x_o = 1.06·(D_x/D_y)^0.25·L",
            "N_e = 1 + 2·Σ cos(π·x_i/(2·x_o)); x_i = i·S < x_o",
            "δ_o = δ_1/N_e",
            "y_c = 37.32/L^1.3, in inches",
            "η = δ_o/y_c",
        ),
        assumptions=(
            "The joists span freely and all are alike.",
            "The floor board acts only by its bending across the joists.",
        ),
        limitations=(
            "The rule stands for floors in homes. Offices and long spans need a check of frequency and acceleration.",
            "Blocking, ceilings and glue between board and joist make the floor better than this.",
            "The board modulus is the one across the joists, along the stiff direction of plywood when it is laid so.",
            "The document dates from 1998 and is marked as cancelled. Compare the result with the current code and the data of the maker.",
        ),
        sources=(strap_manual("Chapter 2, paragraph 4m, equations 2-8 to 2-11, pages 2-10 and 2-11"),),
        related=(
            "mechanical/G-7160",
            "mechanical/G-8106",
        ),
        formula=_formula,
    )
)
