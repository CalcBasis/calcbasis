"""mechanical/Y-3012 — centreless grinding: work height and rounding."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CENTRELESS, ROUNDING, scope_error

CALC_ID = "mechanical/Y-3012"


def _formula(v, ctx):
    height, work = 2.0 * v["work_height"], v["work_diameter"]
    if height >= min(v["wheel_diameter"], v["regulating_diameter"]) + work:
        raise scope_error(CALC_ID, "the work lies above both wheels.", "Check work_height.")
    front = math.asin(height / (v["wheel_diameter"] + work))
    beta = front + math.asin(height / (v["regulating_diameter"] + work))
    alpha = math.radians(90.0 - v["blade_angle"]) - front
    if alpha <= 0.0:
        raise scope_error(CALC_ID, "the blade does not carry the work.", "Lower the work or take a flatter blade.")
    first, second = math.sin(beta) / math.sin(alpha + beta), math.sin(alpha) / math.sin(alpha + beta)

    def margin(n):
        return 1.0 - first * math.cos(n * alpha) + second * math.cos(n * (math.pi - beta))

    found = {n: margin(n) for n in range(2, int(v["most_lobes"]) + 1)}
    worst = min(found, key=lambda n: (round(found[n], 12), n))
    out = {
        "tangent_angle": math.degrees(beta),
        "blade_contact_angle": math.degrees(alpha),
        "blade_feedback": first,
        "wheel_feedback": second,
        "worst_lobes": worst,
        "worst_margin": found[worst],
        "growing_count": sum(a < -1e-9 for a in found.values()),
    }
    if v["lobes"] is not None:
        out["margin"] = margin(int(v["lobes"]))
    if height == 0.0:
        ctx.warn("no_rounding", "With the work on the centre line every odd number of lobes stays: raise the work.")
    elif out["growing_count"]:
        ctx.warn("lobes_grow", "The geometry lets some lobes grow: change the height of the work or the blade angle.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Centreless grinding: work height and rounding",
        version="1.0.0",
        summary="Angles of the contacts of a centreless grinder from the height of the work, the share of an old roundness error that comes back, and the numbers of lobes that the geometry rounds worst or lets grow.",
        keywords=(
            "centreless grinding",
            "lobing",
            "roundness",
            "work height",
            "blade angle",
            "regulating wheel",
            "无心磨",
            "成圆",
            "棱圆度",
            "中心高",
            "托板角",
        ),
        inputs=(
            Param(
                "work_diameter", "Diameter of the work.", unit="mm", symbol="d_w", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "wheel_diameter",
                "Diameter of the grinding wheel.",
                unit="mm",
                symbol="d_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "regulating_diameter",
                "Diameter of the regulating wheel.",
                unit="mm",
                symbol="d_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work_height",
                "Height of the centre of the work above the line between the wheel centres.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
            ),
            Param(
                "blade_angle",
                "Slope of the work rest blade.",
                unit="deg",
                symbol="γ",
                required=False,
                default=30.0,
                default_reason="common blade",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "lobes",
                "Number of lobes to look at.",
                symbol="n",
                required=False,
                hard_max=200,
                hard_min=2.0,
                whole=True,
            ),
            Param(
                "most_lobes",
                "Largest number of lobes in the search.",
                symbol="n_x",
                required=False,
                default=30,
                default_reason="more lobes are flattened by the contact length",
                hard_max=200,
                hard_min=2.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("tangent_angle", "Angle between the tangents at both wheels.", "deg", "β"),
            Output("blade_contact_angle", "Angle from the grinding contact to the blade contact.", "deg", "α"),
            Output("blade_feedback", "Share of an error at the blade that comes back.", "1", "K_1"),
            Output("wheel_feedback", "Share of an error at the regulating wheel that comes back.", "1", "K_2"),
            Output("worst_lobes", "Number of lobes with the smallest margin.", "1", "n_1"),
            Output("worst_margin", "Margin of this number; below zero it grows.", "1", "A_1"),
            Output("growing_count", "How many numbers of lobes in the search can grow.", "1", "N_g"),
            Output("margin", "Margin of the number of lobes asked for.", "1", "A"),
        ),
        formulas=(
            "β_s = asin(2·h/(d_s + d_w)), β_r = asin(2·h/(d_r + d_w))",
            "β = β_s + β_r, α = 90° − γ − β_s",
            "K_1 = sin β/sin(α + β), K_2 = sin α/sin(α + β)",
            "A(n) = 1 − K_1·cos(n·α) + K_2·cos(n·(180° − β))",
        ),
        assumptions=(
            "The work touches the wheel, the blade and the regulating wheel all the time.",
            "The contacts are points, and machine and wheels give way evenly, so that a small margin sets how fast an error grows or fades.",
        ),
        limitations=(
            "Vibration of the machine is left out: chatter can grow where the geometry is safe.",
            "Many lobes are flattened by the length of the contact, so the largest numbers matter less than shown.",
        ),
        sources=(
            ROUNDING,
            CENTRELESS,
        ),
        related=(
            "mechanical/Y-3010",
            "mechanical/Y-3001",
            "mechanical/Y-3005",
        ),
        formula=_formula,
    )
)
