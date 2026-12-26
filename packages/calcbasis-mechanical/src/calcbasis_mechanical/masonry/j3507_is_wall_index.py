"""mechanical/J-3507 — wall index of confined masonry buildings (IS 17848)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import is17848, scope_error

CALC_ID = "mechanical/J-3507"


_ZONES = {"III": (0.16, 0.011), "IV": (0.24, 0.016), "V": (0.36, 0.024)}  # Z and Table 3


def _formula(v, ctx):
    zone, printed = _ZONES[v["zone"]]
    coefficient = zone * v["importance"] * v["spectral_ratio"] / (2.0 * v["response_reduction"])
    if v["shear_strength"] is None:
        if v["floor_weight"] > 12.0 * (1.0 + 1e-9) or v["importance"] > 1.0:
            raise scope_error(
                CALC_ID, "Table 3 holds for floors of 12 kPa and ordinary buildings.", "Give the shear_strength."
            )
        per_floor = printed
    else:
        per_floor = 1.5 * coefficient * v["floor_weight"] * 2.0 / (1000.0 * v["shear_strength"])
    needed = v["floors"] * per_floor
    x, y = v["walls_x"] / v["plan_area"], v["walls_y"] / v["plan_area"]
    if v["plan_area"] > 200.0 or v["floors"] > 2 or v["height"] > 7.0:
        ctx.warn(
            "too_large_for_index",
            "Annex C may replace the design only up to a plan of 200 m², two storeys and 7 m. Use it as a first check.",
        )
    if min(x, y) < needed * (1.0 - 1e-9):
        ctx.warn("too_few_walls", "The walls in at least one direction are too few.")
    return {
        "utilization": needed / min(x, y),
        "index_x": x,
        "index_y": y,
        "required_index": needed,
        "floor_index": per_floor,
        "seismic_coefficient": coefficient,
        "missing_area": max(needed - min(x, y), 0.0) * v["plan_area"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wall index of confined masonry buildings (IS 17848)",
        version="1.0.0",
        summary="Area of confined walls in each direction over the plan area against the index that the seismic zone and the number of floors require.",
        keywords=(
            "confined masonry",
            "wall index",
            "wall density",
            "simplified method",
            "约束砌体",
            "墙率",
            "墙体面积率",
            "简化方法",
            "IS 17848",
            "Indian Standard",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "walls_x",
                "Area of the confined walls along x on the ground floor.",
                unit="m**2",
                symbol="A_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "walls_y",
                "Area of the confined walls along y on the ground floor.",
                unit="m**2",
                symbol="A_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plan_area",
                "Plan area of the ground floor slab, without cut-outs.",
                unit="m**2",
                symbol="A_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("floors", "Number of floor levels, up to 2.", symbol="n", hard_min=1.0, whole=True, hard_max=3.0),
            Param(
                "height",
                "Height of the building.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
            ),
            Param("zone", "Seismic zone.", kind="choice", choices=("III", "IV", "V")),
            Param(
                "floor_weight",
                "Average weight per floor with walls and a quarter of the imposed load.",
                unit="kPa",
                symbol="w",
                required=False,
                default=12.0,
                default_reason="value behind Table 3",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Shear strength v_m of the masonry, 7.3.10.2. Leave it out to use Table 3.",
                unit="MPa",
                symbol="v_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "importance",
                "Importance factor of IS 1893-1.",
                symbol="I",
                required=False,
                default=1.0,
                default_reason="ordinary buildings",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spectral_ratio",
                "Average response acceleration S_a/g.",
                symbol="S_g",
                required=False,
                default=2.5,
                default_reason="periods below 0.4 s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "response_reduction",
                "Response reduction factor.",
                symbol="R",
                required=False,
                default=3.0,
                default_reason="confined masonry",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("index_x", "Wall index along x.", "1", "W_x"),
            Output("index_y", "Wall index along y.", "1", "W_y"),
            Output("required_index", "Required wall index.", "1", "W_req"),
            Output("floor_index", "Required index per floor.", "1", "W_f"),
            Output("seismic_coefficient", "Horizontal seismic coefficient.", "1", "A_h"),
            Output("missing_area", "Wall area that is missing in the weaker direction.", "m**2", "A_0"),
        ),
        formulas=(
            "W_x = A_x/A_p, W_y = A_y/A_p",
            "W_req = n·W_f",
            "W_f = 1.1 % in zone III, 1.6 % in IV, 2.4 % in V",
            "W_f = 1.5·A_h·w·γ_m/v_m, A_h = Z·I·S_g/(2·R), γ_m = 2",
        ),
        assumptions=(
            "Regular building with rigid floors and the same walls in every storey.",
            "Table 3 holds for units of at least 5 MPa in mortar M1.",
            "The area of a wall counts its tie-columns.",
        ),
        limitations=(
            "Follows IS 17848:2022. The code was read in a scanned public copy with machine-read text; compare with the print before you build.",
            "Torsion is not included.",
            "Walls with an opening on their diagonal do not count as confined walls.",
        ),
        sources=(is17848("7.3.2, 8.2.2, Annex C", "Wall index, Table 3 and the equation behind it."),),
        related=(
            "mechanical/J-3506",
            "mechanical/J-1110",
            "mechanical/J-4202",
        ),
        formula=_formula,
    )
)
