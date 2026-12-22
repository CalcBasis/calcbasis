"""mechanical/L-1208 — minimum roof live load, ASCE 7-02 4.9."""

from __future__ import annotations

from math import radians, tan

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import FT, PSF, asce7_02, warn_edition

CALC_ID = "mechanical/L-1208"

SPECIAL = {"promenade": 60.0, "roof_garden_or_assembly": 100.0}  # lb/ft², 4.9.1


def _formula(v, ctx):
    warn_edition(ctx)
    if v["use"] != "ordinary":
        load = SPECIAL[v["use"]] * PSF
        return {"roof_live_load": load, "member_load": load * v["tributary_area"]}
    if v["shape"] == "pitched":
        if v["slope"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a pitched roof needs slope.", hint="Give 0 for a flat roof.")
        rise = 12.0 * tan(radians(v["slope"]))
    else:
        if v["rise"] is None or v["span"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: an arch or dome needs rise and span.", hint="Give both.")
        rise = 32.0 * v["rise"] / v["span"]
    area = v["tributary_area"] / FT**2
    r1 = min(1.0, max(0.6, 1.2 - 0.001 * area))
    r2 = min(1.0, max(0.6, 1.2 - 0.05 * rise))
    load = 20.0 * r1 * r2
    if load < 12.0:
        load = 12.0
        ctx.warn("least_value", "The roof live load was held at 12 lb/ft² (0.58 kN/m²).")
    return {
        "roof_live_load": load * PSF,
        "member_load": load * PSF * v["tributary_area"],
        "area_factor": r1,
        "slope_factor": r2,
        "rise_number": rise,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Minimum roof live load with reductions R1 and R2 (ASCE 7-02)",
        version="1.0.0",
        summary="Minimum roof live load to ASCE 7-02: 20 lb/ft² reduced for the tributary area and the roof slope, not below 12 lb/ft², and the loads for promenades, roof gardens and assembly roofs.",
        keywords=(
            "ASCE 7-02",
            "roof live load",
            "R1 R2 reduction",
            "20 psf roof",
            "roof garden live load",
            "arch roof live load",
            "美标活荷载",
            "屋面活荷载",
            "屋面活载折减",
            "屋顶花园",
        ),
        inputs=(
            Param(
                "tributary_area",
                "Tributary area of the member.",
                unit="m^2",
                symbol="A_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "use",
                "ordinary; promenade (60 lb/ft²); roof_garden_or_assembly (100 lb/ft²).",
                kind="choice",
                choices=("ordinary", "promenade", "roof_garden_or_assembly"),
                default="ordinary",
                default_reason="Roof used only for maintenance.",
            ),
            Param(
                "shape",
                "pitched (also flat) or arch_or_dome.",
                kind="choice",
                choices=("pitched", "arch_or_dome"),
                default="pitched",
                default_reason="Flat or pitched roof.",
            ),
            Param(
                "slope",
                "Pitched: roof slope, 0 for flat.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_max=80.0,
            ),
            Param("rise", "Arch or dome: rise.", unit="m", symbol="f", required=False, hard_min=0.0),
            Param(
                "span",
                "Arch or dome: span.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("roof_live_load", "Roof live load on the horizontal projection.", "kN/m^2", "L_r"),
            Output("member_load", "Roof live load of the member.", "kN", "P_Lr"),
            Output("area_factor", "Reduction for the tributary area.", "1", "R_1"),
            Output("slope_factor", "Reduction for the slope.", "1", "R_2"),
            Output("rise_number", "Rise in inches per foot, or 32 times rise over span.", "1", "F"),
        ),
        formulas=(
            "L_r = 20 R_1 R_2 lb/ft², 12 ≤ L_r ≤ 20",
            "R_1 = 1.2 − 0.001 A_t (ft²), between 0.6 and 1.0",
            "R_2 = 1.2 − 0.05 F, between 0.6 and 1.0",
            "F = 12 tan θ; arch or dome: F = 32 f/l",
            "promenade: L_r = 60 lb/ft²; roof garden or assembly: 100 lb/ft²",
        ),
        assumptions=("The load acts on the horizontal projection.",),
        limitations=(
            "Snow, rain and wind loads are separate; use the controlling combination.",
            "Greenhouses maintained from scaffolding may use a lower load only if the authority approves it.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(asce7_02("4.9.1, Eq. 4-2", "Minimum roof live load and special purpose roofs."),),
        related=(
            "mechanical/L-1205",
            "mechanical/L-1305",
            "mechanical/L-5002",
        ),
        formula=_formula,
    )
)
