"""mechanical/L-9107 — horizontal and vertical ties, EN 1991-1-7 Annex A."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_accidental import en1991_1_7

CALC_ID = "mechanical/L-9107"

NEEDS = {
    "framed": ("permanent_load", "imposed_load", "combination_factor", "tie_spacing", "span"),
    "wall_floor": ("permanent_load", "imposed_load", "combination_factor", "storeys", "span", "storey_height"),
    "wall_vertical": ("wall_thickness", "storey_height"),
}


def _formula(v, ctx):
    kind = v["construction"]
    missing = [n for n in NEEDS[kind] if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input", f"{CALC_ID}: {kind} needs {', '.join(missing)}.", hint="See the list of inputs."
        )
    if kind == "wall_vertical":
        thickness, height = v["wall_thickness"], v["storey_height"]
        if height > 20.0 * thickness / 1000.0 * (1 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the clear height is more than 20 times the wall thickness.",
                hint="The vertical ties are then not effective by A.6(3).",
            )
        if v["masonry"] == "yes" and thickness < 150.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a masonry wall with vertical ties must be at least 150 mm thick.",
                hint="See A.6(3) a).",
            )
        # 34 A/8000 (H/t)² in N with A = 1000 t mm² for each metre of wall
        force = 34.0 * 1000.0 * thickness / 8000.0 * (1000.0 * height / thickness) ** 2 / 1000.0
        return {"vertical_tie_force": max(force, 100.0)}
    load = v["permanent_load"] + v["combination_factor"] * v["imposed_load"]
    if kind == "framed":
        reaction = load * v["tie_spacing"] * v["span"]
        return {
            "internal_tie_force": max(0.8 * reaction, 75.0),
            "perimeter_tie_force": max(0.4 * reaction, 75.0),
            "accidental_floor_load": load,
        }
    basic = min(60.0, 20.0 + 4.0 * v["storeys"])
    z = min(5.0 * v["storey_height"], v["span"])
    return {
        "internal_tie_per_metre": max(basic, basic * load / 7.5 * z / 5.0),
        "perimeter_tie_per_metre": basic,
        "accidental_floor_load": load,
        "tie_length": z,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tie forces against progressive collapse (EN 1991-1-7)",
        version="1.0.0",
        summary="Design tensile force of the horizontal ties of framed and load-bearing wall buildings and of the vertical ties of walls, for robustness against local failure, by EN 1991-1-7 Annex A.",
        keywords=(
            "EN 1991-1-7",
            "tie force",
            "horizontal ties",
            "vertical ties",
            "robustness",
            "progressive collapse",
            "disproportionate collapse",
            "consequence class 2b",
            "抗连续倒塌",
            "拉结力",
            "水平拉结",
            "竖向拉结",
            "欧标鲁棒性",
        ),
        inputs=(
            Param(
                "construction",
                "framed: beams or slabs of a frame; wall_floor: floor ties of a load-bearing wall building; wall_vertical: vertical ties of a wall.",
                kind="choice",
                choices=tuple(NEEDS),
            ),
            Param(
                "permanent_load",
                "Characteristic permanent floor load.",
                unit="kN/m^2",
                symbol="g_k",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "imposed_load",
                "Characteristic imposed floor load.",
                unit="kN/m^2",
                symbol="q_k",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "combination_factor",
                "ψ_1 or ψ_2 of the accidental combination.",
                symbol="ψ",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "tie_spacing",
                "Spacing of the ties of a frame.",
                unit="m",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "span",
                "Span of the tie; for wall_floor the largest distance between vertical supports in the direction of the tie.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("storeys", "Number of storeys.", symbol="n_s", required=False, whole=True, hard_min=1, hard_max=200),
            Param(
                "storey_height",
                "Clear height of the storey or wall.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness of the load-bearing wall, without a non-loadbearing leaf.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "masonry",
                "The wall is masonry, for the smallest thickness.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="Has the stricter limit.",
            ),
        ),
        outputs=(
            Output("internal_tie_force", "Design force of an internal tie of a frame.", "kN", "T_i"),
            Output("perimeter_tie_force", "Design force of a perimeter tie of a frame.", "kN", "T_p"),
            Output(
                "internal_tie_per_metre", "Design force of internal floor ties for each metre of width.", "kN/m", "t_i"
            ),
            Output("perimeter_tie_per_metre", "Design force of the peripheral tie of a wall building.", "kN/m", "t_p"),
            Output("vertical_tie_force", "Design force of the vertical ties for each metre of wall.", "kN/m", "t_v"),
            Output("accidental_floor_load", "Floor load of the accidental combination.", "kN/m^2", "g_k + ψ q_k"),
            Output("tie_length", "Length z of the wall-building rule.", "m", "z"),
        ),
        formulas=(
            "frame: T_i = 0.8 (g_k + ψ q_k) s L ≥ 75 kN, T_p = 0.4 (g_k + ψ q_k) s L ≥ 75 kN",
            "walls: F_t = min(60, 20 + 4 n_s) kN/m, t_p = F_t",
            "walls: t_i = max[F_t, F_t (g_k + ψ q_k)/7.5 · z/5], z = min(5 H, L)",
            "vertical: t_v = max[34 A/8000 (H/t)² N, 100 kN/m]",
        ),
        assumptions=(
            "The vertical tie formula is applied to one metre of wall, A = 1000 mm times t.",
            "The perimeter tie uses the same spacing and span inputs as the internal tie; enter the loaded width of the edge as printed in the code.",
        ),
        limitations=(
            "Vertical ties of frame columns resist the largest vertical reaction from any one storey (A.6(2)); that is a load take-down, not a formula.",
            "The rules belong to buildings of consequences class 2 (upper group for vertical ties). Notional removal of a member and key elements for 34 kN/m² are alternatives.",
        ),
        sources=(
            en1991_1_7(
                "Annex A, A.5.1, A.5.2 and A.6, expressions (A.1) to (A.5)",
                "Least tie forces 75 kN and 100 kN/m; F_t at most 60 kN/m; example of Figure A.2: 66 kN, less than 75 kN.",
            ),
        ),
        related=(
            "mechanical/L-9101",
            "mechanical/L-9103",
        ),
        formula=_formula,
    )
)
