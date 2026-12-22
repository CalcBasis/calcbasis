"""mechanical/L-4409 — wind pressure, ring moments and cross-wind resonance of chimneys, GB 50051-2013 5.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

SOURCE = Source(
    title="GB 50051-2013, Code for design of chimneys",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="5.2.1, 5.2.4, 5.2.7, Eqs. 5.2.4-1 to 5.2.4-7, 5.2.7-1, 5.2.7-2",
    note="Least pressure 0.35 kN/m², factor 1.1 for safety class 1, Reynolds number, critical wind speed, resonance range and ring moments. "
    "Read from the text and formula images of a public full-text copy with commentary (yuanlin8.com).",
)

CALC_ID = "mechanical/L-4409"


def _formula(v, ctx):
    w0 = v["basic_wind_pressure"]
    if w0 < 0.35:
        ctx.warn("minimum_pressure", "The basic wind pressure is raised to 0.35 kN/m² (5.2.1).")
        w0 = 0.35
    design = 1.1 * w0 if v["safety_class"] == "1" else w0
    radius = v["outside_diameter"] / 2.0
    local = v["height_factor"] * design * radius**2
    out = {
        "design_pressure": design,
        "wind_pressure": v["gust_factor"] * v["shape_coefficient"] * v["height_factor"] * design,
        "inside_ring_moment": 0.314 * local,
        "outside_ring_moment": 0.272 * local,
    }
    out["wind_load"] = out["wind_pressure"] * v["outside_diameter"]
    if v["period"] is not None:
        names = ("chimney_height", "top_height_factor", "upper_diameter", "roughness_exponent")
        missing = [n for n in names if v[n] is None]
        if missing:
            raise CalcError("missing_input", f"{CALC_ID}: the resonance check needs {', '.join(missing)}.", hint="Leave period out if only the pressures are wanted.")  # fmt: skip
        d, h = v["upper_diameter"], v["chimney_height"]
        critical = d / (v["strouhal"] * v["period"])
        top = 40.0 * math.sqrt(v["top_height_factor"] * design)
        reynolds = 69000.0 * critical * d
        power = 1.0 / v["roughness_exponent"]
        out |= {"critical_speed": critical, "top_speed": top, "reynolds": reynolds}
        if reynolds < 3.0e5:
            ctx.warn(
                "subcritical",
                "Below Re = 3×10⁵ no resonance load is needed for concrete and free-standing steel chimneys (5.2.4).",
            )
        elif reynolds < 3.5e6:
            ctx.warn("supercritical", "Between Re = 3×10⁵ and 3.5×10⁶ the resonance load may be left out (5.2.4).")
        elif 1.2 * top > critical:
            out["resonance_start"] = min(h, h * (critical / (1.2 * top)) ** power)
            out["resonance_end"] = min(h, h * (1.3 * critical / top) ** power)
            ctx.warn("resonance", "The cross-wind resonance load must be checked between the two heights (5.2.4).")
        else:
            ctx.warn("no_resonance", "The critical speed is not reached at the top of the chimney.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind load, ring moments and resonance check of chimneys (GB 50051)",
        version="1.0.0",
        summary="Along-wind load, circumferential bending moments of the shell and the check for cross-wind resonance of round concrete and steel chimneys to GB 50051-2013.",
        keywords=(
            "GB 50051",
            "chimney wind load",
            "stack wind load",
            "ring moment of the shell",
            "critical wind speed",
            "cross-wind resonance",
            "烟囱风荷载",
            "环向风弯矩",
            "烟囱横风向共振",
            "钢烟囱",
            "钢筋混凝土烟囱",
        ),
        inputs=(
            Param(
                "basic_wind_pressure",
                "Basic wind pressure for 50 years (mechanical/L-4001); at least 0.35 kN/m² counts.",
                unit="kN/m^2",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "height_factor",
                "Height factor at the level (mechanical/L-4003).",
                symbol="μ_z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "outside_diameter",
                "Outside diameter of the shell at the level.",
                unit="m",
                symbol="d_z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "shape_coefficient",
                "Shape coefficient of the round shell, from GB 50009.",
                symbol="μ_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "gust_factor",
                "Along-wind vibration factor at the level (mechanical/L-4201).",
                symbol="β_z",
                hard_min=1.0,
                hard_max=6.0,
            ),
            Param(
                "safety_class",
                "Safety class of the chimney; class 1 raises the pressure by 10 %.",
                kind="choice",
                choices=("1", "2"),
                default="2",
                default_reason="Ordinary chimney.",
            ),
            Param(
                "period",
                "Period of the mode for the resonance check; leave it out for the pressures alone.",
                unit="s",
                symbol="T_j",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
            ),
            Param(
                "chimney_height",
                "Height of the chimney.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=500.0,
            ),
            Param(
                "top_height_factor",
                "Height factor at the top.",
                symbol="μ_H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "upper_diameter",
                "Outside diameter at two thirds of the height.",
                unit="m",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "roughness_exponent",
                "Exponent of the wind profile, for example from mechanical/L-4002.",
                symbol="α_r",
                required=False,
                hard_min=0.05,
                hard_max=0.5,
            ),
            Param(
                "strouhal",
                "Strouhal number; 0.2 to 0.3 for round sections.",
                symbol="S_t",
                default=0.2,
                default_reason="Lower value for round sections, which gives the highest critical speed.",
                hard_min=0.15,
                hard_max=0.3,
            ),
        ),
        outputs=(
            Output("wind_pressure", "Along-wind load per projected area.", "kN/m^2", "w_k"),
            Output("wind_load", "Along-wind load per metre of height.", "kN/m", "q_k"),
            Output(
                "inside_ring_moment", "Ring moment with tension on the inside, per metre of height.", "kN*m/m", "M_in"
            ),
            Output(
                "outside_ring_moment",
                "Ring moment with tension on the outside, per metre of height.",
                "kN*m/m",
                "M_out",
            ),
            Output("design_pressure", "Basic wind pressure used.", "kN/m^2", "w_d"),
            Output("critical_speed", "Critical wind speed of the mode.", "m/s", "v_cr"),
            Output("top_speed", "Wind speed at the top.", "m/s", "v_H"),
            Output("reynolds", "Reynolds number at the critical speed.", "1", "Re"),
            Output("resonance_start", "Height where the resonance load starts.", "m", "H_1"),
            Output("resonance_end", "Height where the resonance load ends.", "m", "H_2"),
        ),
        formulas=(
            "w_d = max(w_0, 0.35 kN/m²), × 1.1 for safety class 1",
            "w_k = β_z μ_s μ_z w_d, q_k = w_k d_z",
            "M_in = 0.314 μ_z w_d r², M_out = 0.272 μ_z w_d r², r = d_z / 2",
            "v_cr = d / (S_t T_j), v_H = 40 √(μ_H w_d), Re = 69000 v_cr d",
            "H_1 = H [v_cr / (1.2 v_H)]^(1/α_r), H_2 = H (1.3 v_cr / v_H)^(1/α_r), not above H",
        ),
        assumptions=(
            "Taper of the chimney not above 2 %, as the code asks for the resonance check.",
            "The wind speed at the top uses the pressure with the factor of the safety class.",
        ),
        limitations=(
            "The size of the resonance load needs the mode shape and the table of the code; for the general method see mechanical/L-4205.",
            "Resonance at lower speeds than the design wind can be worse and must be checked (5.2.5).",
            "Several flues in one tower, square chimneys and neighbours that disturb the flow need a wind tunnel test.",
        ),
        sources=(SOURCE,),
        related=(
            "mechanical/L-4001",
            "mechanical/L-4003",
            "mechanical/L-4201",
            "mechanical/L-4205",
        ),
        formula=_formula,
    )
)
