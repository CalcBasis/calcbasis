"""mechanical/C-9510 — Excavation with slopes and benches: volume and size of the pit."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import geometry, not_negative, positive, zero

CALC_ID = "mechanical/C-9510"
SCOPE = "Geometry only. The slope itself needs a stability check or the values of the local code."


def _formula(v, ctx):
    a = v["length"] + 2.0 * v["working_space"]
    b = v["width"] + 2.0 * v["working_space"]
    result = {"bottom_length": a, "bottom_width": b, "bottom_area": a * b}
    volume = depth = 0.0
    for r in v["stages"]:
        a, b = a + 2.0 * r["bench"], b + 2.0 * r["bench"]
        z, k = r["depth"], r["slope"]
        volume += a * b * z + k * (a + b) * z**2 + 4.0 / 3.0 * k**2 * z**3
        a, b = a + 2.0 * k * z, b + 2.0 * k * z
        depth += z
    if v["stages"][0]["bench"] > 0.0:
        ctx.warn("bench_at_bottom", "The first stage has a bench. It counts as more working space at the bottom.")
    result |= {
        "volume": volume,
        "depth": depth,
        "top_length": a,
        "top_width": b,
        "top_area": a * b,
        "steepness": depth / ((b - result["bottom_width"]) / 2.0) if b > result["bottom_width"] else 0.0,
    }
    if b <= result["bottom_width"]:
        result.pop("steepness")
        ctx.warn("upright_sides", "The sides are upright. They need a support unless the soil and the depth allow it.")
    buried = v["buried_volume"]
    if buried > volume * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the buried part is larger than the pit.",
            hint="buried_volume counts only what stays below the ground.",
        )
    fill = volume - buried
    loose = v["loose_factor"]
    needed = fill / v["compaction_factor"]
    result |= {
        "backfill_volume": fill,
        "loose_volume": volume * loose,
        "soil_for_backfill": needed,
        "spoil_volume": (volume - needed) * loose,
    }
    if needed > volume * (1.0 + 1e-9):
        ctx.warn("soil_missing", "The pit does not give enough soil for the backfill.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Excavation with slopes and benches: volume and size of the pit",
        version="1.0.0",
        summary="Volume of a rectangular pit with sloped sides and benches, its size at the bottom and at the top, the backfill and the loose soil to carry away, from geometry.",
        keywords=(
            "soil from a pit with sloping sides",
            "pit with sloping sides",
            "sloping sides",
            "excavation",
            "earthwork",
            "pit",
            "slope",
            "bench",
            "cut volume",
            "backfill",
            "bulking",
            "spoil",
            "基坑",
            "土方量",
            "放坡",
            "开挖",
            "坑底尺寸",
            "马道",
            "台阶放坡",
            "回填",
            "松散系数",
        ),
        inputs=(
            positive(
                "length", "Length of the foundation or of its blinding, the outermost part at the bottom.", "m", "L"
            ),
            positive("width", "Width of it.", "m", "B"),
            not_negative("working_space", "Free space on each side at the bottom.", "m", "c"),
            Param(
                "stages",
                "Stages of the pit from the bottom up.",
                kind="table",
                min_rows=1,
                max_rows=10,
                fields=(
                    Param(
                        "depth", "Depth of the stage.", unit="m", symbol="z_i", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "slope",
                        "Slope of its sides: length for a height of 1. Zero for upright sides.",
                        unit="1",
                        symbol="k_i",
                        hard_min=0.0,
                    ),
                    Param(
                        "bench",
                        "Width of the bench below this stage. Zero for the first one.",
                        unit="m",
                        symbol="e_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            zero(
                "buried_volume",
                "Volume of the foundation and of all else that stays below the ground.",
                "m**3",
                "V_f",
                "no foundation: the whole pit is filled",
            ),
            Param(
                "loose_factor",
                "Volume of dug soil over its volume in the ground.",
                unit="1",
                symbol="k_s",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "compaction_factor",
                "Volume of compacted backfill over the volume of the same soil in the ground.",
                unit="1",
                symbol="k_c",
                hard_min=0.7,
                hard_max=1.3,
                default=1.0,
                default_reason="the backfill becomes as dense as the ground was",
            ),
        ),
        outputs=(
            Output("volume", "Volume of the pit, in the ground.", "m**3", "V"),
            Output("depth", "Depth of the pit.", "m", "H"),
            Output("bottom_length", "Length at the bottom.", "m", "a_0"),
            Output("bottom_width", "Width at the bottom.", "m", "b_0"),
            Output("bottom_area", "Area at the bottom.", "m**2", "A_0"),
            Output("top_length", "Length at the top.", "m", "a_t"),
            Output("top_width", "Width at the top.", "m", "b_t"),
            Output("top_area", "Area at the top.", "m**2", "A_t"),
            Output("steepness", "Depth over the horizontal length of the whole side, benches included.", "1", "i_s"),
            Output("backfill_volume", "Volume to fill.", "m**3", "V_b"),
            Output("loose_volume", "Loose volume of all dug soil.", "m**3", "V_s"),
            Output("soil_for_backfill", "Soil in the ground that the backfill needs.", "m**3", "V_n"),
            Output("spoil_volume", "Loose volume to carry away; negative when soil is missing.", "m**3", "V_w"),
        ),
        formulas=(
            "a_0 = L + 2·c, b_0 = B + 2·c",
            "a_i = a + 2·e_i, b_i = b + 2·e_i, start of stage i",
            "V = Σ (a_i·b_i·z_i + k_i·(a_i + b_i)·z_i² + 4/3·k_i²·z_i³)",
            "a = a_i + 2·k_i·z_i, b = b_i + 2·k_i·z_i, end of stage i",
            "V_b = V − V_f, V_n = V_b/k_c",
            "V_s = k_s·V, V_w = k_s·(V − V_n)",
        ),
        assumptions=(
            "The pit is a rectangle with the same slope on all four sides, and the ground is level.",
            "The corners are sharp, as with planes that meet. Rounded corners need a little less.",
        ),
        limitations=(
            SCOPE,
            "The calculation does not say if the slope is safe. Check it, above all below ground water.",
            "Ramps, trenches for drains and sumps come on top.",
            "For one stage and a foundation of boxes C-9509 also gives concrete and formwork.",
        ),
        sources=(geometry,),
        related=(
            "mechanical/C-9509",
            "mechanical/C-9508",
        ),
        formula=_formula,
    )
)
