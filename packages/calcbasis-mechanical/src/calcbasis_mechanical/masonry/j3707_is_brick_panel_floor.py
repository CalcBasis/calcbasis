"""mechanical/J-3707 — floor of prefabricated brick panels on joists (IS 14142)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import is14142

CALC_ID = "mechanical/J-3707"


_FINISH = {"floor": 100.0 * 9.80665e-3, "roof": 200.0 * 9.80665e-3}  # kPa, clause 4.1.2.1


def _formula(v, ctx):
    finish = _FINISH[v["level"]] if v["finish"] is None else v["finish"]
    accident = v["imposed"] / 2.0 if v["accident_load"] is None else v["accident_load"]
    dead = v["panel_weight"] + v["concrete_weight"]
    casting, use = dead + accident, dead + finish + v["imposed"]
    panel, joist = v["panel_span"] ** 2 / 8.0, v["joist_span"] ** 2 / 8.0
    total = v["joist_weight"] + v["joist_spacing"] * use
    if v["panel_span"] > v["joist_spacing"] * (1.0 + 1e-9):
        ctx.warn("span", "The panel spans farther than the distance of the joists. Check the two lengths.")
    return {
        "panel_moment_1": 1.5 * v["panel_weight"] * panel,
        "panel_moment_2": casting * panel,
        "panel_moment_3": use * panel,
        "joist_moment_1": 1.5 * v["joist_weight"] * joist,
        "joist_moment_2": (v["joist_weight"] + v["joist_spacing"] * casting) * joist / 9.0,
        "joist_moment_3": total * joist,
        "joist_reaction": total * v["joist_span"] / 2.0,
        "finish_load": finish,
        "total_load": total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Floor of prefabricated brick panels on joists (IS 14142)",
        version="1.0.0",
        summary="Bending moments of prefabricated brick panels and partly precast joists in the three stages of building: handling, casting and use.",
        keywords=(
            "prefabricated brick panel",
            "brick floor",
            "partially precast joist",
            "construction stages",
            "low cost floor",
            "预制砖板",
            "砖楼板",
            "砖板楼盖",
            "三个阶段",
            "半预制梁",
            "施工阶段",
            "低造价楼面",
            "IS 14142",
            "Indian Standard",
            "印度标准砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "panel_weight",
                "Weight of the precast panel without the concrete on top.",
                unit="kPa",
                symbol="g_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "concrete_weight",
                "Weight of the concrete that is cast on site over the panels.",
                unit="kPa",
                symbol="g_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "imposed",
                "Imposed load to IS 875 (Part 2).",
                unit="kPa",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "level",
                "floor: finish of 100 kg/m². roof: waterproofing and insulation of 200 kg/m².",
                kind="choice",
                choices=("floor", "roof"),
                required=False,
                default="floor",
                default_reason="floor between storeys",
            ),
            Param(
                "finish",
                "Weight of the finish, instead of the value for the level.",
                unit="kPa",
                symbol="g_f",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "accident_load",
                "Accidental load during casting.",
                unit="kPa",
                symbol="q_a",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "panel_span",
                "Span of the panel between two joists.",
                unit="m",
                symbol="l_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joist_spacing",
                "Distance of the joists, centre to centre.",
                unit="m",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("joist_span", "Span of the joist.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "joist_weight",
                "Weight of the precast joist.",
                unit="kN/m",
                symbol="g_j",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("panel_moment_1", "Panel, stage I: handling.", "kN*m/m", "m_1"),
            Output("panel_moment_2", "Panel, stage II: casting.", "kN*m/m", "m_2"),
            Output("panel_moment_3", "Panel, stage III: use.", "kN*m/m", "m_3"),
            Output("joist_moment_1", "Joist, stage I: handling.", "kN*m", "M_1"),
            Output("joist_moment_2", "Joist, stage II: casting, with two props.", "kN*m", "M_2"),
            Output("joist_moment_3", "Joist, stage III: use.", "kN*m", "M_3"),
            Output("joist_reaction", "Reaction of the joist in use.", "kN", "R"),
            Output("finish_load", "Weight of the finish that is used.", "kPa", "g_fd"),
            Output("total_load", "Load on the joist in use.", "kN/m", "w_3"),
        ),
        formulas=(
            "m_1 = 1.5·g_p·l_p²/8",
            "m_2 = (g_p + g_c + q_a)·l_p²/8, q_a = q/2",
            "m_3 = (g_p + g_c + g_f + q)·l_p²/8",
            "M_1 = 1.5·g_j·L²/8",
            "M_2 = (g_j + s·(g_p + g_c + q_a))·(L/3)²/8",
            "M_3 = (g_j + s·(g_p + g_c + g_f + q))·L²/8",
        ),
        assumptions=(
            "Panels and joists rest freely on their supports.",
            "Two props under the joist stay until the concrete is hard, and each third of the span counts as a beam of its own.",
            "The loads have no load factor; IS 456 adds it.",
        ),
        limitations=(
            "Follows IS 14142:1994. The code was read in a machine-read public copy; compare with the print before you build.",
            "In stages I and II only the precast section carries. In stage III 35 mm of the site concrete acts with it; the machine-read text says 35 cm, which cannot be right for this floor.",
            "The bars come from IS 456 for these moments, for the panel per metre and for the joist as a T-beam in stage III.",
            "Joists need a bearing of at least 75 mm on the wall.",
        ),
        sources=(is14142("4.1.2, 4.2.1.1", "Loads and spans of the three stages for panels and joists."),),
        related=(
            "mechanical/J-3103",
            "mechanical/J-2501",
        ),
        formula=_formula,
    )
)
