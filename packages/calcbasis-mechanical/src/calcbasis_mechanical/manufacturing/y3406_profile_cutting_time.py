"""mechanical/Y-3406 — profile cutting time: contours, pierces and rapid moves."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MOTION, SHAPE, need

CALC_ID = "mechanical/Y-3406"


def _formula(v, ctx):
    rows, heads = v["contours"], v["torches"]
    length = sum(row["count"] * row["contour_length"] for row in rows) / 1000.0
    pierces = sum(row["count"] for row in rows)
    cutting = length / (heads * v["cutting_speed"])
    one = cutting + pierces * v["pierce_time"] / 60.0 / heads
    if v["rapid_travel"] > 0.0:
        need(CALC_ID, v, ("rapid_speed",), "the moves between the contours")
        one += v["rapid_travel"] / (1000.0 * v["rapid_speed"])
    total = v["plates"] * (one + v["plate_change"])
    out = {
        "cut_length": length,
        "pierces": pierces,
        "cutting_time": cutting,
        "plate_time": one,
        "total_time": total,
        "cutting_share": cutting / one,
    }
    if v["hourly_rate"] is not None:
        out["cost"] = v["hourly_rate"] * total / 60.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Profile cutting time: contours, pierces and rapid moves",
        version="1.0.0",
        summary="Time to cut the contours of plate parts by laser, plasma, flame or water jet, from the length of the contours, the number of pierces, the rapid moves and the plates.",
        keywords=(
            "cutting time",
            "pierce time",
            "profile cutting",
            "nesting",
            "下料工时",
            "切割长度",
            "穿孔时间",
            "数控切割",
        ),
        inputs=(
            Param(
                "contours",
                "Contours to cut on one plate; each needs one pierce.",
                kind="table",
                fields=(
                    Param(
                        "contour_length",
                        "Length of the contour with its lead-in.",
                        unit="mm",
                        symbol="L_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("count", "How often it occurs.", symbol="n_i", hard_min=1.0, whole=True, hard_max=1000000.0),
                ),
                min_rows=1,
                max_rows=50,
            ),
            Param("cutting_speed", "Cutting speed.", unit="m/min", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param("pierce_time", "Time for one pierce.", unit="s", symbol="t_p", hard_min=0.0),
            Param(
                "rapid_travel",
                "Length of the moves between the contours on one plate.",
                unit="mm",
                symbol="L_r",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "rapid_speed",
                "Speed of these moves.",
                unit="m/min",
                symbol="v_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "torches",
                "Torches or heads that work side by side on equal parts.",
                symbol="k",
                required=False,
                default=1.0,
                default_reason="one head",
                hard_min=1.0,
                whole=True,
                hard_max=100.0,
            ),
            Param(
                "plates",
                "Number of plates.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="one plate",
                hard_min=1.0,
                whole=True,
                hard_max=1000000.0,
            ),
            Param(
                "plate_change",
                "Time to change a plate.",
                unit="min",
                symbol="t_w",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "hourly_rate",
                "Cost of the machine per hour in any currency.",
                symbol="K_h",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("cut_length", "Length of cut on one plate.", "m", "L"),
            Output("pierces", "Pierces on one plate.", "1", "n"),
            Output("cutting_time", "Time with the beam or flame on, without pierces, for one plate.", "min", "t_c"),
            Output("plate_time", "Time for one plate.", "min", "t_1"),
            Output("total_time", "Time for all plates.", "min", "t"),
            Output("cutting_share", "Cutting time over the time for a plate.", "1", "η_t"),
            Output("cost", "Machine cost for all plates.", "1", "K"),
        ),
        formulas=(
            "L = Σ n_i·L_i, n = Σ n_i",
            "t_c = L/(k·v)",
            "t_1 = t_c + n·t_p/k + L_r/v_r",
            "t = N·(t_1 + t_w), K = K_h·t/60",
        ),
        assumptions=("With several heads all contours are cut in equal shares at the same time.",),
        limitations=(
            "Slowing down in corners and small holes is not included; for fine contours the time can double.",
            "Common cuts between neighbouring parts count once; enter their length only once.",
        ),
        sources=(
            MOTION,
            SHAPE,
        ),
        related=(
            "mechanical/Y-3401",
            "mechanical/Y-3306",
            "mechanical/Y-2405",
        ),
        formula=_formula,
    )
)
