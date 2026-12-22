"""mechanical/L-9201 — construction loads during casting of concrete, EN 1991-1-6 4.11."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_accidental import en1991_1_6
from ._gb_live_sources import en1991_1_1

CALC_ID = "mechanical/L-9201"


def _formula(v, ctx):
    concrete = v["fresh_density"] * v["slab_thickness"] / 1000.0
    inside = min(max(0.10 * concrete, 0.75), 1.5)
    out = {
        "fresh_concrete_load": concrete,
        "working_area_load": inside,
        "outside_area_load": 0.75,
        "total_inside": concrete + v["formwork_load"] + inside,
        "total_outside": concrete + v["formwork_load"] + 0.75,
        "working_area_length": 3.0 if v["span"] is None else min(3.0, v["span"]),
    }
    if v["formwork_load"] < 0.5:
        ctx.warn(
            "light_formwork",
            "Table 4.1 recommends at least 0.5 kN/m² for non-permanent equipment unless better data are known.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Construction loads while casting concrete (EN 1991-1-6)",
        version="1.0.0",
        summary="Loads on formwork, decking and falsework while a slab is cast: fresh concrete, formwork, and the working load inside and outside the 3 m by 3 m working area, by EN 1991-1-6 4.11.2.",
        keywords=(
            "EN 1991-1-6",
            "construction loads",
            "casting of concrete",
            "formwork load",
            "fresh concrete",
            "working personnel",
            "decking construction stage",
            "施工荷载",
            "浇筑混凝土荷载",
            "模板支架荷载",
            "欧标施工阶段",
        ),
        inputs=(
            Param(
                "slab_thickness",
                "Design thickness of the slab, with the mean thickness of ribs.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fresh_density",
                "Weight of fresh concrete with reinforcement.",
                unit="kN/m^3",
                symbol="γ_c",
                default=26.0,
                default_reason="EN 1991-1-1 Table A.1: 24 for normal concrete, +1 for reinforcement, +1 while fresh.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "formwork_load",
                "Weight of formwork, decking and load-bearing elements.",
                unit="kN/m^2",
                symbol="q_cc",
                hard_min=0.0,
                default=0.5,
                default_reason="Recommended minimum in Table 4.1.",
            ),
            Param(
                "span",
                "Span, when it is shorter than 3 m.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("total_inside", "Total load inside the working area.", "kN/m^2", "q_in"),
            Output("total_outside", "Total load outside the working area.", "kN/m^2", "q_out"),
            Output(
                "working_area_load", "Working load inside the area, personnel and heaped concrete.", "kN/m^2", "q_ca,in"
            ),
            Output("outside_area_load", "Working load outside the area.", "kN/m^2", "q_ca"),
            Output("fresh_concrete_load", "Weight of the fresh concrete.", "kN/m^2", "q_cf"),
            Output("working_area_length", "Side of the working area.", "m", "L_w"),
        ),
        formulas=(
            "q_cf = γ_c h",
            "q_ca,in = 0.10 q_cf, 0.75 to 1.5 kN/m²; q_ca = 0.75 kN/m²",
            "q_in = q_cf + q_cc + q_ca,in",
            "q_out = q_cf + q_cc + q_ca",
            "L_w = min(3 m, L)",
        ),
        assumptions=("Place the working area where it gives the largest effect.",),
        limitations=(
            "Characteristic values without partial factors.",
            "Personnel without casting: 1.0 kN/m². Ponding of the decking, horizontal concrete pressure and wind are not included.",
            "Self-levelling concrete and precast units can need other values.",
        ),
        sources=(
            en1991_1_6(
                "4.11.1, Table 4.1; 4.11.2, Table 4.2",
                "0.75 kN/m² outside; 10 % of the concrete, 0.75 to 1.5 kN/m², inside 3 m by 3 m; 0.5 kN/m² for non-permanent equipment.",
            ),
            en1991_1_1(
                "Annex A, Table A.1", "Normal concrete 24 kN/m³, +1 for reinforcement and +1 for unhardened concrete."
            ),
        ),
        related=(
            "mechanical/L-1202",
            "mechanical/L-1007",
        ),
        formula=_formula,
    )
)
