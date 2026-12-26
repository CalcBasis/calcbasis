"""mechanical/J-2302 — infill walls and parapets under earthquake forces across the wall (CECS 281)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import BED_STRENGTH, POISSON, cecs281, gb50003, gb55002, missing, panel_check, wrong

CALC_ID = "mechanical/J-2302"


_ALPHA = {"6": 0.04, "7": 0.08, "7_015g": 0.12, "8": 0.16, "8_030g": 0.24}  # frequent earthquakes, Table 5.1.4-1


def _formula(v, ctx):
    cantilever = v["support"] == "cantilever"
    if cantilever and v["flexible_joint"] == "yes":
        raise wrong(CALC_ID, "a cantilever cannot stand on a soft joint.", "Choose flexible_joint = no.")
    state = 2.0 if cantilever else 1.2 if v["flexible_joint"] == "yes" else 1.0
    place = 1.0 + v["level_ratio"]
    basic = state * place * _ALPHA[v["intensity"]] * v["surface_weight"]
    load = v["seismic_factor"] * basic
    if cantilever:
        moment = load * v["height"] ** 2 / 2.0
        use = 0.75 * moment / (v["bed_strength"] * v["thickness"] ** 2 / 6.0 / 1000.0)
        out = {"utilization": use, "upright_moment": moment, "upright_utilization": use}
    else:
        if v["length"] is None or v["toothed_strength"] is None:
            raise missing(CALC_ID, "four_edges needs length and toothed_strength.", "Give both.")
        out = panel_check(v, load, 1.0 / 0.75)
        del out["height_ratio"]
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("overloaded", "The wall fails in bending. Add posts, bands or ties, or use a thicker wall.")
    return out | {
        "seismic_load": load,
        "characteristic_load": basic,
        "place_factor": place,
        "state_factor": state,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Infill walls and parapets under earthquake forces across the wall (CECS 281)",
        version="1.0.0",
        summary="Equivalent earthquake force across a self-bearing wall by its place in the building, and its bending as a panel on four edges or as a cantilever.",
        keywords=(
            "infill wall",
            "parapet",
            "out-of-plane",
            "non-structural wall",
            "equivalent lateral force",
            "填充墙",
            "女儿墙",
            "平面外",
            "地震作用",
            "非结构构件",
            "CECS 281",
            "masonry",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "support",
                "four_edges: infill wall in a frame. cantilever: parapet or balcony wall.",
                kind="choice",
                choices=("four_edges", "cantilever"),
            ),
            Param(
                "intensity",
                "Seismic intensity with the design acceleration.",
                kind="choice",
                choices=("6", "7", "7_015g", "8", "8_030g"),
            ),
            Param(
                "surface_weight",
                "Weight of the wall per area, with plaster.",
                unit="kPa",
                symbol="g_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "level_ratio",
                "Height of the wall in the building over the height of the building.",
                symbol="r_z",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "flexible_joint",
                "yes: the wall is joined to the frame by a soft gap.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="rigid joint",
            ),
            Param("height", "Height of the wall.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "length",
                "Length of the wall between the columns, for four_edges.",
                unit="m",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            BED_STRENGTH,
            Param(
                "toothed_strength",
                "Design bending tensile strength along the toothed joints, for four_edges.",
                unit="MPa",
                symbol="f_tm2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "seismic_factor",
                "Partial factor of the earthquake action.",
                symbol="γ_Eh",
                required=False,
                default=1.4,
                default_reason="GB 55002; CECS 281 of 2010 has 1.3",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            POISSON,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("seismic_load", "Design earthquake load across the wall.", "kPa", "g_Eh"),
            Output("characteristic_load", "Characteristic earthquake load.", "kPa", "g_Ek"),
            Output("place_factor", "Factor for the place in the building.", "1", "ζ_2"),
            Output("state_factor", "Factor for the state of the wall.", "1", "ζ_1"),
            Output("upright_moment", "Moment along the height.", "kN*m/m", "M_y"),
            Output("sideways_moment", "Moment along the length, for four_edges.", "kN*m/m", "M_x"),
            Output("upright_utilization", "Use of the strength across the bed joints.", "1", "u_y"),
            Output("sideways_utilization", "Use of the strength along the toothed joints.", "1", "u_x"),
        ),
        formulas=(
            "g_Ek = ζ_1·ζ_2·α_max·g_k, ζ_2 = 1 + r_z",
            "g_Eh = γ_Eh·g_Ek",
            "M ≤ f_tm·h²/(6·γ_RE), γ_RE = 0.75",
            "M_y = g_Eh·H²/2 for a cantilever",
        ),
        assumptions=(
            "Factors for function and class of the wall are 1.0, as in B.1.1.",
            "A wall on four edges is an elastic plate with hinged edges; both directions are checked.",
        ),
        limitations=(
            "CECS 281:2010 is a standard of an association. Its load factors are older than GB 55001-2021 and GB 55002-2021, so the factors of today are used here.",
            "Not for sites of intensity 9 (1.0.2).",
            "The equations for bending are pictures in the public copy and were set up again from statics; the plate moments replace its table.",
            "The ties to the frame need a check of their own (mechanical/J-2307).",
        ),
        sources=(
            cecs281("Appendix B", "Earthquake load on self-bearing walls and the factor of 0.75."),
            gb55002("4.3.2", "Partial factor of 1.4."),
            gb50003("5.4.1", "Bending of plain masonry."),
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="plate on four edges",
                note="Series of single sines (Lévy) for a thin plate with an even load.",
            ),
        ),
        related=(
            "mechanical/J-2301",
            "mechanical/J-2204",
            "mechanical/J-2307",
        ),
        formula=_formula,
    )
)
