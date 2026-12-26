"""mechanical/Y-3407 — kerf offset and common-cut nesting."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CUT_LINES, scope_error

CALC_ID = "mechanical/Y-3407"


def _formula(v, ctx):
    a, b, m, n, kerf = v["part_length"], v["part_width"], v["columns"], v["rows"], v["kerf"]
    if v["spacing"] < kerf:
        raise scope_error(
            CALC_ID, "the kerfs of parts cut apart would overlap.", "Give at least the width of the kerf."
        )

    def sheet(gap):
        return (m * a + (m - 1.0) * gap) * (n * b + (n - 1.0) * gap)

    def time(length, starts):
        return length / v["cutting_speed"] + starts * v["pierce_time"] / 60.0

    apart = m * n * 2.0 * (a + b + 2.0 * kerf) / 1000.0
    common = ((n + 1.0) * m * (a + kerf) + (m + 1.0) * n * (b + kerf)) / 1000.0
    starts = max(1.0, m + n - 2.0)
    return {
        "offset": kerf / 2.0,
        "separate_length": apart,
        "common_length": common,
        "length_saving": 100.0 * (1.0 - common / apart),
        "separate_time": time(apart, m * n),
        "common_time": time(common, starts),
        "common_starts": starts,
        "sheet_saving": 100.0 * (1.0 - sheet(kerf) / sheet(v["spacing"])),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Kerf offset and common-cut nesting",
        version="1.0.0",
        summary="Cut length, starts, time and sheet used for a grid of rectangular parts cut apart or with common cuts, with the kerf offset of the program and the savings.",
        keywords=(
            "common cut",
            "common line cutting",
            "kerf compensation",
            "nesting",
            "laser cutting time",
            "共边切割",
            "割缝补偿",
            "排样",
            "切割时间",
        ),
        inputs=(
            Param("part_length", "Length of a part.", unit="mm", symbol="a", hard_min=0.0, hard_min_exclusive=True),
            Param("part_width", "Width of a part.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("columns", "Parts in a row.", symbol="m", hard_min=1.0, whole=True, hard_max=1000.0),
            Param("rows", "Rows.", symbol="n", hard_min=1.0, whole=True, hard_max=1000.0),
            Param("kerf", "Width of the kerf.", unit="mm", symbol="k", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "spacing",
                "Distance between parts that are cut apart.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("cutting_speed", "Cutting speed.", unit="m/min", symbol="v_c", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "pierce_time",
                "Time to start one cut.",
                unit="s",
                symbol="t_p",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("offset", "Offset of the beam from the edge of the part.", "mm", "l_o"),
            Output("separate_length", "Cut length, parts cut apart.", "m", "L_s"),
            Output("common_length", "Cut length with common cuts.", "m", "L_c"),
            Output("length_saving", "Cut length saved.", "percent", "q_L"),
            Output("separate_time", "Time, parts cut apart.", "min", "t_s"),
            Output("common_time", "Time with common cuts.", "min", "t_c"),
            Output("common_starts", "Least number of starts with common cuts.", "1", "i_c"),
            Output("sheet_saving", "Sheet area saved.", "percent", "q_A"),
        ),
        formulas=(
            "l_o = k/2",
            "L_s = m·n·2·(a + b + 2·k)",
            "L_c = (n + 1)·m·(a + k) + (m + 1)·n·(b + k)",
            "i_c = max(1, m + n − 2), i_s = m·n",
            "q_A = 1 − A_c/A_s, A = (m·a + (m − 1)·e)·(n·b + (n − 1)·e), e = k or s",
        ),
        assumptions=(
            "All lengths are those of the middle of the kerf.",
            "The common cuts are traced with as few starts as the grid allows, each line once.",
        ),
        limitations=(
            "Lead-ins, corner loops and rapid moves are not included.",
            "Parts cut with common cuts may tilt or move; small tabs cost extra time.",
        ),
        sources=(CUT_LINES,),
        related=(
            "mechanical/Y-3401",
            "mechanical/Y-3203",
            "mechanical/Y-5012",
        ),
        formula=_formula,
    )
)
