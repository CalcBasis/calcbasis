"""mechanical/A-6205 — screwed connections (Aluminum Design Manual 2020)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._adm2020 import ADM_NOTE, METHOD, available, errata_may, optional_load
from ._en1999 import EPS, bad, choice, need, outside, passes, positive

CALC_ID = "mechanical/A-6205"
SCREWS = {"7075-T73": (470.0, 285.0), "2024-T4": (430.0, 255.0)}
STATES = ("bearing_head", "bearing_base", "tilting", "screw")


def _formula(v, ctx):
    size, first, second = v["diameter"], v["thickness_head"], v["thickness_base"]
    sunk = v["head"] == "countersunk"
    bearing_part = first
    if sunk:
        depth = need(v, "countersink_depth", "A countersunk screw")
        if depth > first * (1.0 + EPS):
            raise bad("The countersink is deeper than the part.", "Check the depth and the thickness.")
        bearing_part = first - depth / 2.0
    nominal = {
        "bearing_head": min(v["edge_head"], 2.0 * size) * bearing_part * v["ultimate_head"],
        "bearing_base": min(v["edge_base"], 2.0 * size) * second * v["ultimate_base"],
    }
    if second <= first * (1.0 + EPS):
        nominal["tilting"] = 4.2 * sqrt(second**3 * size) * v["ultimate_base"]
    out = {
        "bearing_strength": min(nominal.values() if "tilting" not in nominal else list(nominal.values())[:2]) / 1.0e3
    }
    if "tilting" in nominal:
        out["tilting_strength"] = nominal["tilting"] / 1.0e3
    if v["screw"] != "other":
        root = need(v, "root_area", "An aluminium screw")
        tensile, shear = SCREWS[v["screw"]]
        nominal["screw"] = root * shear / 1.25
        out["screw_shear_strength"] = nominal["screw"] / 1.0e3
        out["screw_tension"] = available(root * tensile / 1.25, "screw", v["method"]) / 1.0e3
    else:
        ctx.warn("screw_strength_open", "The strength of the screw itself is not checked. Take it from its maker.")
    if sunk:
        yield_head = need(v, "yield_head", "A countersunk screw")
        if not 1.5 < first < 5.0:
            raise outside(
                CALC_ID,
                "the rule for pull-over of countersunk heads holds for parts of more than 1.5 mm and less than 5 mm.",
                "Test the connection, or use another head.",
            )
        ratio = min(1.1, first / size)
        over = (0.27 + 1.45 * ratio) * size * (ratio * size) * yield_head
        out["pull_over"] = available(over, "screw", v["method"]) / 1.0e3
    governing = min(nominal, key=nominal.get)
    out["nominal_strength"] = nominal[governing] / 1.0e3
    out["available_shear"] = available(nominal[governing], "screw", v["method"]) / 1.0e3
    out["governing"] = 1 + STATES.index(governing)
    if v["shear"] is not None:
        out["utilization"] = v["shear"] / out["available_shear"]
        passes(ctx, out["utilization"], "The screw")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Screwed aluminium connections in shear (US manual 2020)",
        version="1.0.0",
        summary=(
            "Shear strength of one screw between two aluminium parts: bearing, tilting and shear of the screw, with tension of "
            "aluminium screws and pull-over of countersunk heads, by the Aluminum Design Manual 2020."
        ),
        keywords=(
            "aluminum screw shear strength ADM J.5.5",
            "screw tilting 4.2 (t2^3 D)^0.5 Ftu2 aluminum",
            "self-tapping screw aluminum bearing edge distance",
            "countersunk screw pull-over aluminum",
            "铝合金 自攻螺钉 受剪承载力 美标",
            "铝板 螺钉 倾斜 承压 沉头 拉脱",
        ),
        inputs=(
            positive("diameter", "Nominal diameter of the screw.", "mm", "D"),
            positive("thickness_head", "Thickness of the part under the screw head.", "mm", "t_1"),
            positive("thickness_base", "Thickness of the other part.", "mm", "t_2"),
            positive("ultimate_head", "Tensile strength of the part under the head.", "MPa", "F_tu1"),
            positive("ultimate_base", "Tensile strength of the other part.", "MPa", "F_tu2"),
            positive(
                "edge_head",
                "Part under the head: distance from the screw to the edge toward which the screw pushes.",
                "mm",
                "d_e1",
            ),
            positive("edge_base", "The same distance in the other part.", "mm", "d_e2"),
            choice(
                "head",
                "Head: plain, or countersunk with an angle of 82°.",
                "plain",
                "countersunk",
                default="plain",
                default_reason="Pan head or hexagon head.",
            ),
            positive("countersink_depth", "Depth of the countersink.", "mm", "h_c", required=False),
            positive(
                "yield_head",
                "For a countersunk head: tensile yield strength of the part under it.",
                "MPa",
                "F_ty1",
                required=False,
            ),
            choice(
                "screw",
                "Screw: aluminium 7075-T73 or 2024-T4, or other (steel), whose own strength is checked elsewhere.",
                "other",
                "7075-T73",
                "2024-T4",
                default="other",
                default_reason="Stainless steel screws are the usual choice.",
            ),
            positive("root_area", "Root area of an aluminium screw.", "mm**2", "A_r", required=False),
            METHOD,
            optional_load("shear", "Shear force per screw.", "kN", "V_r"),
        ),
        outputs=(
            Output("available_shear", "Shear force that one screw may carry.", "kN", "V_a"),
            Output("nominal_strength", "Nominal shear strength.", "kN", "R_n"),
            Output("bearing_strength", "Nominal strength for bearing, the weaker part.", "kN", "R_b"),
            Output("tilting_strength", "Nominal strength for tilting.", "kN", "R_t"),
            Output("screw_shear_strength", "Nominal shear strength of the aluminium screw.", "kN", "R_s"),
            Output("screw_tension", "Tension that the aluminium screw may carry.", "kN", "T_s"),
            Output("pull_over", "Tension at which the countersunk head may still be used.", "kN", "T_o"),
            Output(
                "governing",
                "What governs: 1 bearing under the head, 2 bearing in the other part, 3 tilting, 4 the screw.",
                "1",
                "n",
                intermediate=True,
            ),
            Output("utilization", "Shear force over strength.", "1", "U"),
        ),
        formulas=(
            "R_b = min(min(d_e1, 2·D)·t·F_tu1, min(d_e2, 2·D)·t_2·F_tu2), t = t_1 − h_c/2 (countersunk)",
            "R_t = 4.2·sqrt(t_2³·D)·F_tu2 for t_2 ≤ t_1",
            "R_s = A_r·F_su/1.25, F_su = 285 (7075-T73), 255 (2024-T4)",
            "R_n = min(R_b, R_t, R_s)",
            "V_a = R_n/3.0 (asd), 0.50·R_n (lrfd)",
            "T_s = A_r·F_tu/1.25/3.0, F_tu = 470 (7075-T73), 430 (2024-T4)",
            "T_o = (0.27 + 1.45·r)·D·(r·D)·F_ty1/3.0, r = min(t_1/D, 1.1), 1.5 < t_1 < 5 mm",
            "U = V_r/V_a",
        ),
        assumptions=(
            ADM_NOTE,
            "For lrfd the two tension values use 0.50 as well.",
            "Above t_1/D = 1.1 the thickness counts as 1.1·D in the pull-over rule.",
        ),
        limitations=(
            "Pull-out of the thread and pull-over of plain heads are not covered. The published pages do not show them. For "
            "screws in a slot see A-6206.",
            "Least spacing and edge distance are not checked.",
            "One screw. Shear and tension at the same time need another check.",
        ),
        sources=(
            errata_may("J.5.4.2 (part), J.5.4.3, J.5.5", "Screws in shear, aluminium screws, countersunk heads."),
        ),
        related=("mechanical/A-6206", "mechanical/A-6203", "mechanical/A-1005"),
        formula=_formula,
    )
)
