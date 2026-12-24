"""mechanical/K-1303 — skewing forces of a crane as a stiff body turning about its slip centre."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import STATICS, positive

CALC_ID = "mechanical/K-1303"


def _formula(v, ctx):
    rows = [(r["distance"], r["load"], r["coupled"]) for r in v["pairs"]]
    if any(c not in (0.0, 1.0) for _, _, c in rows):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: coupled must be 0 or 1.",
            hint="Enter 1 for a wheel pair with a common shaft or synchronous drive, and 0 for free wheels.",
        )
    near = v["near_share"] / 100.0
    far = 1.0 - near
    side = 1.0 if v["far_wheels"] == "fixed" else near  # share of the load that can push sideways
    span, angle = v["span"], v["skew_angle"]
    grip = 0.3 * (1.0 - math.exp(-250.0 * angle))
    first = side * sum(w * d for d, w, _ in rows)
    if first <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: all wheel pairs are at the guide.",
            hint="Enter the distance of each wheel pair behind the front guide. At least one must be larger than 0.",
        )
    drive = sum(w * c for _, w, c in rows) * near * far * span**2
    centre = (drive + side * sum(w * d * d for d, w, _ in rows)) / first
    push = [(grip * w * (1.0 - d / centre)) for d, w, _ in rows]
    rail1 = near * sum(push)
    rail2 = far * sum(push) if v["far_wheels"] == "fixed" else 0.0
    out = {
        "guide_force": rail1 + rail2,
        "slip_centre": centre,
        "friction": grip,
        "first_wheel_near": near * push[0],
        "rail_force": rail2,
        "largest_wheel_force": max(near, far if v["far_wheels"] == "fixed" else 0.0) * max(abs(p) for p in push),
        "drive_force": grip * near * far * span * sum(w * c for _, w, c in rows) / centre,
        "force_ratio": 100.0 * (rail1 + rail2) / sum(w for _, w, _ in rows),
    }
    if v["far_wheels"] == "fixed":
        out["first_wheel_far"] = far * push[0]
    if angle > 0.015:
        ctx.warn("large_angle", "The angle is above 0.015 rad, the largest one of the standard. Reduce play or wear.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Skewing forces of a crane as a stiff body",
        version="1.0.0",
        summary="Side force on the front guide of a skew running crane, the slip centre, and the forces on each wheel and rail, for free or coupled wheel pairs with fixed or movable wheels, with the friction law of EN 1991-3.",
        keywords=(
            "crane skewing force slip centre",
            "side force on each wheel when a crane runs skew",
            "CFF IFF CFM IFM wheel pairs",
            "instantaneous centre of rotation crane skew",
            "起重机 偏斜侧向力 刚性法",
            "瞬时滑移中心 导向力",
            "车轮对 同步 独立 偏斜",
        ),
        inputs=(
            Param(
                "pairs",
                "Wheel pairs, one row for each, starting at the front guide.",
                kind="table",
                min_rows=2,
                max_rows=8,
                fields=(
                    Param(
                        "distance",
                        "Distance of the wheel pair behind the front guide. 0 if its flanges guide the crane.",
                        unit="m",
                        symbol="e_i",
                        hard_min=0.0,
                    ),
                    Param(
                        "load",
                        "Load of both wheels together.",
                        unit="kN",
                        symbol="W_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "coupled",
                        "1 if a shaft or a synchronous drive makes both wheels turn alike, 0 if not.",
                        unit="1",
                        symbol="c_i",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                ),
            ),
            positive("span", "Span of the crane.", "m", "l"),
            positive(
                "near_share",
                "Share of the load on the rail with the guide.",
                "percent",
                "ξ_1",
                default=50.0,
                default_reason="trolley at midspan",
                hard_max=100.0,
            ),
            Param(
                "far_wheels",
                "Wheels on the other rail: fixed sideways, or movable on their axle.",
                kind="choice",
                choices=("fixed", "movable"),
                default="fixed",
                default_reason="usual design",
            ),
            positive(
                "skew_angle",
                "Skew angle, in rad.",
                "1",
                "α",
                default=0.015,
                default_reason="largest angle of the standard",
                hard_max=0.1,
            ),
        ),
        outputs=(
            Output("guide_force", "Side force on the front guide.", "kN", "S"),
            Output("slip_centre", "Slip centre behind the front guide.", "m", "h"),
            Output("friction", "Friction at this angle.", "1", "f"),
            Output("first_wheel_near", "Side force of the front wheel on the rail with the guide.", "kN", "F_1"),
            Output("first_wheel_far", "Side force of the front wheel on the other rail.", "kN", "F_2"),
            Output("largest_wheel_force", "Largest side force of one wheel.", "kN", "F_max"),
            Output(
                "rail_force",
                "Side force on the other rail. The rail with the guide gets the same in return.",
                "kN",
                "H",
            ),
            Output(
                "drive_force",
                "Force along the rail from the coupled wheels, forward on one side and backward on the other.",
                "kN",
                "K",
            ),
            Output("force_ratio", "Guide force in percent of the weight.", "percent", "κ"),
        ),
        formulas=(
            "ξ_2 = 1 − ξ_1, f = 0.3·(1 − e^(−250·α)), α ≤ 0.015",
            "ζ = 1 (far wheels fixed), ζ = ξ_1 (far wheels movable)",
            "h = [ξ_1·ξ_2·l²·Σ c_i·W_i + ζ·Σ W_i·e_i²]/(ζ·Σ W_i·e_i)",
            "F_1i = f·ξ_1·W_i·(1 − e_i/h), F_2i = f·ξ_2·W_i·(1 − e_i/h) (0 if movable)",
            "S = Σ F_1i + Σ F_2i, H = Σ F_2i, κ = S/Σ W_i",
            "K = f·ξ_1·ξ_2·l·Σ c_i·W_i/h",
        ),
        assumptions=(
            "The crane is a stiff body and the rails are straight. A guide at the front pushes sideways, and all wheels slip.",
            "The friction force of a wheel grows with its distance from the slip centre.",
            "Every wheel pair shares its load between the rails in the same way.",
            "A crane with free wheels has no force along the rail.",
        ),
        limitations=(
            "Leave the forces of the drives out. They come on top.",
            "The elastic girder of a wide gantry crane lets the legs run apart. This page does not cover it.",
            "Only the front guide acts. If a rear guide also touches the rail, the forces differ.",
            "EN 1991-3 gives the angle as the sum of play, wear and a tolerance of 0.001. We read the formulas for the forces as derived here and not from the printed tables.",
        ),
        sources=(
            Source(
                title="EN 1991-3:2006, Eurocode 1, Actions on structures, Part 3: Actions induced by cranes and machinery",
                publisher="CEN",
                license_status="method_cited",
                year=2006,
                section="clause 2.7.4",
                url="https://www.phd.eng.br/wp-content/uploads/2015/12/en.1991.3.2006.pdf",
                note="Friction factor and largest skew angle.",
            ),
            STATICS,
        ),
        related=(
            "mechanical/K-1301",
            "mechanical/K-3006",
            "mechanical/K-3301",
            "mechanical/K-7108",
        ),
        formula=_formula,
    )
)
