"""mechanical/C-6805 — Steel and crack width of a pile in tension (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, gb50010
from ._gb import jgj94, positive
from ._pile_body import SCOPE, tension_crack

CALC_ID = "mechanical/C-6805"


def _formula(v, ctx):
    size = v["pile_size"]
    area = math.pi * size**2 / 4.0 if v["shape"] == "round" else size**2
    bars, diameter = v["bar_count"], v["bar_diameter"]
    tensile = CONCRETE[v["concrete"]][2]
    steel = bars * math.pi * diameter**2 / 4.0
    capacity = steel * v["steel_strength"] / 1000.0
    pull = v["service_load"] * 1000.0
    names = ("prestress_area", "prestress_strength", "concrete_prestress")
    given = [n for n in names if v.get(n) is not None]
    result = {}
    if v["crack_level"] == "third":
        if given:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: prestressed piles belong to crack_level first or second.",
                hint="Leave the prestress out for crack_level third.",
            )
        bond = 1.0 if v["bar_surface"] == "ribbed" else 0.7
        data = (diameter, v["cover"], area, tensile, v["steel_modulus"], bond)
        width, stress, ratio, share = tension_crack(pull, bars, *data)
        limit = v["crack_limit"]
        result = {
            "crack_width": width,
            "crack_use": 100.0 * width / limit,
            "steel_stress": stress,
            "effective_ratio": 100.0 * ratio,
            "strain_factor": share,
        }
        if width > limit * (1.0 + 1e-9):
            ctx.warn("cracks_too_wide", f"The cracks are {width:.3g} mm wide, more than {limit:g} mm.")
        if v.get("load") is not None:
            for count in range(1, 1001):
                if count * steel / bars * v["steel_strength"] >= v["load"] * 1000.0 * (1.0 - 1e-9) and tension_crack(
                    pull, count, *data
                )[0] <= limit * (1.0 + 1e-9):
                    result["bars_needed"] = float(count)
                    break
    else:
        if len(given) < 3:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: crack_level first and second need the prestress.",
                hint="Give prestress_area, prestress_strength and concrete_prestress.",
            )
        capacity += v["prestress_area"] * v["prestress_strength"] / 1000.0
        left = pull / area - v["concrete_prestress"]
        allowed = 0.0 if v["crack_level"] == "first" else tensile
        result = {"net_stress": left, "allowed_stress": allowed}
        if left > allowed + 1e-9:
            ctx.warn("may_crack", f"The concrete is pulled by {left:.3g} MPa, more than {allowed:g} MPa.")
        if v["crack_level"] == "second":
            if v.get("permanent_load") is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: crack_level second also needs permanent_load.",
                    hint="Give the load of the quasi-permanent combination.",
                )
            result["permanent_net_stress"] = lasting = v["permanent_load"] * 1000.0 / area - v["concrete_prestress"]
            if lasting > 1e-9:
                ctx.warn(
                    "pulled_for_long",
                    f"The permanent load pulls the concrete by {lasting:.3g} MPa. It must not pull at all.",
                )
    if v.get("load") is not None:
        result["utilization"] = use = 100.0 * v["load"] / capacity
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of what the steel can take.")
    return {"capacity": capacity, **result, "steel_area": steel, "steel_ratio": 100.0 * steel / area}


register(
    Calculation(
        id=CALC_ID,
        name="Steel and crack width of a pile in tension (JGJ 94)",
        version="1.0.0",
        summary="Tension strength of a concrete pile, its crack width, and the number of bars that keeps both within the limits, to JGJ 94-2008, 5.8.7 and 5.8.8.",
        keywords=(
            "uplift pile",
            "tension pile",
            "crack width",
            "pile reinforcement",
            "crack control",
            "prestressed pile",
            "抗拔桩配筋",
            "抗拔桩裂缝",
            "桩身受拉承载力",
            "裂缝宽度",
            "裂缝控制等级",
            "抗浮桩配筋",
            "JGJ 94",
        ),
        inputs=(
            Param(
                "shape",
                "Section of the pile.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Diameter, or side of a square pile.", "mm", "d"),
            Param("concrete", "Concrete grade.", kind="choice", choices=tuple(CONCRETE), symbol="C"),
            Param("bar_count", "Number of bars along the pile.", unit="1", symbol="n", whole=True, hard_min=1.0),
            positive("bar_diameter", "Diameter of the bars.", "mm", "d_b"),
            positive(
                "cover", "Concrete from the surface to the bars along the pile. From 20 to 65 mm counts.", "mm", "c_s"
            ),
            positive(
                "steel_strength", "Design strength of the bars.", "MPa", "f_y", default=360.0, default_reason="HRB400"
            ),
            positive(
                "steel_modulus",
                "Elastic modulus of the bars.",
                "MPa",
                "E_s",
                default=200000.0,
                default_reason="ribbed bars (GB/T 50010)",
            ),
            Param(
                "bar_surface",
                "Surface of the bars.",
                kind="choice",
                choices=("ribbed", "plain"),
                default="ribbed",
                default_reason="usual for piles",
            ),
            positive("service_load", "Tension from the characteristic combination, for the cracks.", "kN", "N_k"),
            positive("load", "Design tension, for the strength and the number of bars.", "kN", "N", False),
            Param(
                "crack_level",
                "Level of crack control: third allows fine cracks, second allows a small tension, first allows none (Table 3.5.3).",
                kind="choice",
                choices=("third", "second", "first"),
                default="third",
                default_reason="piles without prestress",
            ),
            positive(
                "crack_limit",
                "Largest crack width that is allowed.",
                "mm",
                "w_lim",
                default=0.2,
                default_reason="Table 3.5.3; 0.3 mm in class 2a below a steady water table",
            ),
            positive("prestress_area", "Area of the prestressing steel.", "mm**2", "A_py", False),
            positive("prestress_strength", "Design strength of the prestressing steel.", "MPa", "f_py", False),
            positive(
                "concrete_prestress",
                "Pressure in the concrete from the prestress, after all losses.",
                "MPa",
                "σ_pc",
                False,
            ),
            positive(
                "permanent_load",
                "Tension from the quasi-permanent combination, for crack_level second.",
                "kN",
                "N_q",
                False,
            ),
        ),
        outputs=(
            Output("capacity", "Design strength of the pile in tension.", "kN", "N_R"),
            Output("utilization", "Load over strength.", "percent", "η"),
            Output("crack_width", "Largest crack width.", "mm", "w_max"),
            Output("crack_use", "Crack width over its limit.", "percent", "η_w"),
            Output("bars_needed", "Least number of these bars for the strength and the crack width.", "1", "n_min"),
            Output("steel_stress", "Stress in the bars under the service load.", "MPa", "σ_s"),
            Output("effective_ratio", "Steel ratio for the cracks, at least 1 %.", "percent", "ρ_te"),
            Output("strain_factor", "Factor for the strain of the steel between cracks.", "1", "ψ"),
            Output(
                "net_stress", "Tension in the concrete minus the prestress, characteristic combination.", "MPa", "σ_1"
            ),
            Output("permanent_net_stress", "The same for the quasi-permanent combination.", "MPa", "σ_2"),
            Output("allowed_stress", "Largest net tension that is allowed.", "MPa", "σ_a"),
            Output("steel_area", "Area of the bars.", "mm**2", "A_s"),
            Output("steel_ratio", "Steel over the area of the pile.", "percent", "ρ"),
        ),
        formulas=(
            "N_R = f_y·A_s + f_py·A_py, A_s = n·π·d_b²/4",
            "third: w_max = 2.7·ψ·σ_s/E_s·(1.9·c_s + 0.08·d_b/(ν·ρ_te)) ≤ w_lim",
            "ψ = 1.1 − 0.65·f_tk/(ρ_te·σ_s), from 0.2 to 1.0",
            "σ_s = N_k/A_s, ρ_te = A_s/A ≥ 0.01",
            "ν = 1.0 for ribbed, 0.7 for plain bars",
            "second: N_k/A − σ_pc ≤ f_tk, N_q/A − σ_pc ≤ 0",
            "first: N_k/A − σ_pc ≤ 0",
            "η = N/N_R, η_w = w_max/w_lim",
        ),
        assumptions=(
            "JGJ 94 asks for the characteristic combination for the crack width. GB/T 50010 uses the quasi-permanent one for reinforced concrete, which gives a smaller width.",
            "For prestressed piles the area without the share of the steel is used, on the safe side.",
        ),
        limitations=(
            SCOPE,
            "Only the pile itself. The soil may hold less; see C-6503 and C-6507.",
            "In strongly or moderately aggressive water or soil, take the next stricter level of crack control (note to Table 3.5.3).",
            "For pipe piles see C-6806 and C-6807.",
            "For an earthquake adjust the load to GB 50011 (5.8.9).",
        ),
        sources=(
            jgj94("5.8.7, 5.8.8, Table 3.5.3", "Tension strength, levels of crack control and limits."),
            gb50010("7.1.2, Tables 7.1.2-1 and 7.1.2-2", "Crack width of a member in tension."),
        ),
        related=(
            "mechanical/C-6503",
            "mechanical/C-6507",
            "mechanical/C-6806",
            "mechanical/C-6812",
        ),
        formula=_formula,
    )
)
