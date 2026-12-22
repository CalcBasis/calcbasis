"""mechanical/F-4207 — synchronising error of cylinders behind a flow divider."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import MECHANICS
from ._oil import positive

HANSA_DIVIDER = Source(
    title="Technical information: gear flow dividers",
    publisher="HANSA-FLEX",
    license_status="method_cited",
    url="https://www.hansa-flex.de/fileadmin/hansaflex/Technical_Information/English/TI-HKO-Gear_Flow_Dividers_EN_web.pdf",
    note="Read for the dividing error of about 3 % of gear flow dividers and the limit of 30 bar between the sections.",
)
PM_DIVIDER = Source(
    title="Fluid power ebook, book 2, chapter 11: flow divider circuits",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://www.powermotiontech.com/technologies/other-technologies/article/21883443/book-2-chapter-11-flow-divider-circuits",
    note="Read for the accuracy of spool type dividers, at best about ± 5 %, depending on the pressures at the outlets.",
)
ERRORS = {"gear": 0.03, "spool": 0.05}

CALC_ID = "mechanical/F-4207"


def _formula(v, ctx):
    error = v["dividing_error"] if v["dividing_error"] is not None else ERRORS[v["divider"]]
    stroke = v["stroke"]
    lag = stroke * 2.0 * error / (1.0 + error)
    out = {"error_used": error, "lag_at_end": lag, "lag_share": lag / stroke}
    allowed = v["allowed_lag"]
    if allowed is not None:
        out["allowed_stroke"] = allowed * (1.0 + error) / (2.0 * error)
        out["allowed_error"] = allowed / (2.0 * stroke - allowed) if allowed < stroke else 1.0
        if lag > allowed * (1.0 + 1e-9):
            ctx.warn(
                "lag_too_large",
                "The cylinders run further apart than allowed: correct them at each end of the stroke, "
                "take cylinders in series, or control the position.",
            )
    if v["cylinder_distance"] is not None:
        out["tilt"] = math.degrees(math.atan(lag / v["cylinder_distance"]))
    if v["bore_diameter"] is not None:
        area = math.pi * v["bore_diameter"] ** 2 / 400.0
        out["missing_volume"] = area * lag / 1e4
        if v["outlet_flow"] is not None:
            slow = v["outlet_flow"] * (1.0 - error)
            out["catch_up_time"] = 60.0 * out["missing_volume"] / slow
            out["stroke_time"] = 60.0 * area * stroke / 1e4 / (v["outlet_flow"] * (1.0 + error))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flow divider: how far two cylinders run apart",
        version="1.0.0",
        summary=(
            "Largest distance between two equal cylinders behind a gear or spool type flow divider when the first "
            "one reaches the end of its stroke, the tilt of the platform, the oil and time the slower one needs "
            "to catch up, and the dividing error a wanted accuracy allows."
        ),
        keywords=(
            "flow divider accuracy",
            "synchronising error cylinders",
            "gear flow divider error",
            "two cylinders out of step",
            "spool flow divider",
            "分流马达 同步误差",
            "分流集流阀 精度",
            "双缸同步 误差",
            "同步缸 不同步",
            "平台 倾斜 同步",
        ),
        inputs=(
            positive("stroke", "Stroke of the cylinders without correction in between.", "mm", "s"),
            Param(
                "divider",
                "Kind of flow divider, for the usual error.",
                kind="choice",
                choices=("gear", "spool"),
                required=False,
                default="gear",
                default_reason="gear flow divider",
            ),
            Param(
                "dividing_error",
                "Dividing error of the maker: deviation of an outlet from its even share. As a number or "
                "in percent with the unit %. Without it 3 % for gear and 5 % for spool dividers.",
                symbol="ε_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.5,
            ),
            positive("allowed_lag", "Largest difference in position you allow.", "mm", "δ_a", required=False),
            positive("cylinder_distance", "Distance between the two cylinders.", "mm", "b", required=False),
            positive("bore_diameter", "Bore of the cylinders (piston side driven).", "mm", "D", required=False),
            positive("outlet_flow", "Even share of the flow for one cylinder.", "L/min", "Q", required=False),
        ),
        outputs=(
            Output("error_used", "Dividing error used here.", "1", "ε"),
            Output(
                "lag_at_end", "Way the slower cylinder still has to go when the first one is at its end.", "mm", "δ"
            ),
            Output("lag_share", "The same as a share of the stroke.", "1", "δ_r"),
            Output("allowed_stroke", "Longest stroke that keeps the allowed difference.", "mm", "s_max"),
            Output("allowed_error", "Largest dividing error that keeps the allowed difference.", "1", "ε_a"),
            Output("tilt", "Tilt of a platform on the two cylinders.", "deg", "θ"),
            Output("missing_volume", "Oil the slower cylinder is missing.", "L", "V"),
            Output(
                "catch_up_time",
                "Time the slower cylinder needs to its end when only its own share flows on.",
                "s",
                "t_c",
            ),
            Output("stroke_time", "Time until the first cylinder is at its end.", "s", "t_1"),
        ),
        formulas=(
            "δ = s·2·ε/(1 + ε), δ_r = δ/s",
            "s_max = δ_a·(1 + ε)/(2·ε)",
            "ε_a = δ_a/(2·s − δ_a)",
            "tan θ = δ/b",
            "V = π·D²/4·δ",
            "t_c = V/[Q·(1 − ε)], t_1 = π·D²/4·s/[Q·(1 + ε)]",
        ),
        assumptions=(
            (
                "One outlet gives (1 + ε) and the other (1 − ε) of the even share all along the stroke: the most "
                "unfavourable case."
            ),
            ("The cylinders are equal and leak nothing."),
        ),
        limitations=(
            (
                "The error grows with the difference of the pressures at the outlets, thin oil and wear; gear "
                "dividers of one maker allow at most 30 bar between the sections."
            ),
            ("Without correction at an end stop the errors of many strokes add up."),
            (
                "When one outlet is at its end the divider can raise the pressure at the other one: protect it "
                "with relief valves."
            ),
        ),
        sources=(
            MECHANICS,
            HANSA_DIVIDER,
            PM_DIVIDER,
        ),
        related=(
            "mechanical/F-8106",
            "mechanical/F-3003",
            "mechanical/F-4005",
        ),
        formula=_formula,
    )
)
