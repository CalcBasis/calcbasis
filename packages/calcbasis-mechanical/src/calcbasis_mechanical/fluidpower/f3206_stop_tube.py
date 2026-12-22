"""mechanical/F-3206 — stop tube of a long cylinder."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS
from ._oil import positive

CALC_ID = "mechanical/F-3206"

STOP_TUBE_RULE = Source(
    title="How do cylinder stop tubes work and when are they needed?",
    publisher="Mobile Hydraulic Tips (WTWH Media)",
    license_status="method_cited",
    url="https://www.mobilehydraulictips.com/cylinder-stop-tubes/",
    note="Read for the rule of thumb: from 40 in of stroke, 1 in of stop tube for every 10 in beyond it, with the examples "
    "of 60 in (2 in) and 100 in (6 in); some makers start at 36 in.",
)
FREE_STROKE = 1016.0  # 40 in


def _formula(v, ctx):
    rule = 0.1 * max(0.0, v["stroke"] - FREE_STROKE)
    chosen = rule if v["stop_tube"] is None else v["stop_tube"]
    base, arm, force = v["bearing_distance"], v["overhang"], v["side_load"]
    if arm is None:
        arm = v["stroke"]
    span = base + chosen
    out = {
        "rule_length": rule,
        "used_length": chosen,
        "bearing_force_without": force * (1.0 + arm / base),
        "bearing_force": force * (1.0 + arm / span),
        "piston_force": force * arm / span,
        "relief": 1.0 - (1.0 + arm / span) / (1.0 + arm / base),
        "retracted_growth": chosen,
    }
    limit = v["allowable_bearing_force"]
    if limit is not None:
        if limit <= force:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the bearing force can never fall below the side load itself. No result is returned.",
                hint="Reduce the side load or take a larger bearing.",
            )
        out["needed_length"] = max(0.0, arm * force / (limit - force) - base)
        if out["bearing_force"] > limit * (1.0 + 1e-9):
            ctx.warn("bearing_overloaded", "The rod bearing carries more than allowed; a longer stop tube is needed.")
    if v["stop_tube"] is not None and chosen < rule * (1.0 - 1e-9):
        ctx.warn("shorter_than_rule", "The stop tube is shorter than the rule of thumb asks for.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stop tube length for a long stroke cylinder",
        version="1.0.0",
        summary=(
            "Length of the stop tube that keeps the piston away from the head of a long cylinder, from the rule "
            "of thumb for the stroke and from the force the rod bearing may carry under a side load, with the "
            "bearing forces before and after."
        ),
        keywords=(
            "stop tube length",
            "cylinder stop tube",
            "long stroke cylinder bearing load",
            "spacer tube piston rod",
            "piston rod support distance",
            "限位套长度",
            "止动管",
            "隔套 长行程油缸",
            "导向长度 长行程",
            "活塞杆导向套载荷",
        ),
        inputs=(
            positive("stroke", "Stroke of the cylinder.", "mm", "s"),
            positive(
                "bearing_distance",
                "Distance from the middle of the piston to the middle of the rod bearing at full "
                "extension, without a stop tube.",
                "mm",
                "a",
            ),
            Param("side_load", "Side load at the end of the rod.", unit="kN", symbol="F_q", hard_min=0.0),
            positive(
                "overhang",
                "Distance from the rod bearing to the side load. Without it the stroke is taken.",
                "mm",
                "l",
                required=False,
            ),
            Param(
                "stop_tube",
                "Chosen length of the stop tube. Without it the rule is followed.",
                unit="mm",
                symbol="l_c",
                required=False,
                hard_min=0.0,
            ),
            positive("allowable_bearing_force", "Force the rod bearing may carry.", "kN", "F_all", required=False),
        ),
        outputs=(
            Output("rule_length", "Length after the rule of thumb.", "mm", "l_r"),
            Output("used_length", "Length the forces are worked out with.", "mm", "l_s"),
            Output("bearing_force_without", "Force on the rod bearing without a stop tube.", "kN", "F_B0"),
            Output("bearing_force", "Force on the rod bearing with it.", "kN", "F_B"),
            Output("piston_force", "Force on the piston with it.", "kN", "F_K"),
            Output("relief", "Share by which the bearing force falls.", "1", "x_B"),
            Output("retracted_growth", "Length by which the retracted cylinder grows.", "mm", "Δl"),
            Output("needed_length", "Shortest stop tube for the allowed bearing force.", "mm", "l_n"),
        ),
        formulas=(
            "l_r = max[0, 0.1·(s − 1016 mm)]",
            "l_s = l_c or l_r, b = a + l_s",
            "F_B0 = F_q·(1 + l/a)",
            "F_B = F_q·(1 + l/b), F_K = F_q·l/b",
            "x_B = 1 − F_B/F_B0, Δl = l_s",
            "l_n = max[0, l·F_q/(F_all − F_q) − a]",
        ),
        assumptions=(
            (
                "The rod is held at two points, the piston and the rod bearing; its weight is left out or part of "
                "the side load."
            ),
            ("The barrel is lengthened by the stop tube, so that the stroke stays the same."),
        ),
        limitations=(
            ("The rule comes from cylinder makers and differs between them; the catalogue of the maker comes first."),
            ("A stop tube does not replace the check against buckling."),
        ),
        sources=(
            STOP_TUBE_RULE,
            MECHANICS,
        ),
        related=(
            "mechanical/F-3118",
            "mechanical/F-3202",
            "mechanical/F-3204",
        ),
        formula=_formula,
    )
)
