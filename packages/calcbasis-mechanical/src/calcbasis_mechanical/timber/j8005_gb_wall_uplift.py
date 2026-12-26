"""mechanical/J-8005 — end member forces and uplift of a timber shear wall (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005

CALC_ID = "mechanical/J-8005"


def _formula(v, ctx):
    arm = v["end_distance"]
    moment = v["force"] * v["height"] + v["upper_moment"]
    end = moment / arm
    uplift = max(end - v["weight"] / 2.0, 0.0)
    use = 0.0 if v["anchor_capacity"] is None else uplift / v["anchor_capacity"]
    if uplift > 0.0 and v["anchor_capacity"] is None:
        ctx.warn("hold_down", "The pier lifts at one end and needs a hold-down.")
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The hold-down is not strong enough.")
    return {
        "end_force": end,
        "uplift": uplift,
        "compression": end + v["vertical_load"] / 2.0,
        "moment": moment,
        "overturning_ratio": 2.0 * moment / (v["weight"] * arm) if v["weight"] > 0.0 else 0.0,
        "anchor_utilization": use,
    }


register(
    Calculation(
        id=CALC_ID,
        name="End member forces and uplift of a timber shear wall (GB 50005)",
        version="1.0.0",
        summary="Tension and compression in the end studs of a shear wall pier, the pull on its hold-down and the check against overturning.",
        keywords=(
            "shear wall",
            "hold-down",
            "uplift",
            "overturning",
            "end stud",
            "边界杆件",
            "抗拔",
            "抗倾覆",
            "抗拔连接件",
            "剪力墙",
            "GB 50005",
            "timber",
            "light timber frame",
            "木结构",
            "轻型木结构",
        ),
        inputs=(
            Param(
                "force",
                "Design horizontal force at the top of the pier.",
                unit="kN",
                symbol="V_E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("height", "Height of the wall.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "end_distance",
                "Distance between the axes of the end members of the pier.",
                unit="m",
                symbol="B_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upper_moment",
                "Overturning moment that comes from the storeys above.",
                unit="kN*m",
                symbol="M_v",
                required=False,
                default=0.0,
                default_reason="top storey",
                hard_min=0.0,
            ),
            Param(
                "weight",
                "Permanent load that rests on the pier, with the factor for a load that helps.",
                unit="kN",
                symbol="G",
                required=False,
                default=0.0,
                default_reason="no load that helps",
                hard_min=0.0,
            ),
            Param(
                "vertical_load",
                "Largest design vertical load on the pier, for the compressed end.",
                unit="kN",
                symbol="N_v",
                required=False,
                default=0.0,
                default_reason="only the horizontal force",
                hard_min=0.0,
            ),
            Param(
                "anchor_capacity",
                "Design capacity of the hold-down.",
                unit="kN",
                symbol="R_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("end_force", "Tension and compression in the end members from the horizontal force.", "kN", "N"),
            Output("uplift", "Pull on the hold-down, with the load that helps.", "kN", "N_t"),
            Output("compression", "Compression in the end member with the vertical load.", "kN", "N_c"),
            Output("moment", "Overturning moment at the foot.", "kN*m", "M"),
            Output(
                "overturning_ratio",
                "Overturning moment over that of the load that holds the wall. Above 1 it needs a hold-down. 0 without a load.",
                "1",
                "η",
            ),
            Output("anchor_utilization", "Utilization of the hold-down, 0 without its capacity.", "1", "U"),
        ),
        formulas=(
            "N = M/B_0, M = V_E·h + M_v",
            "N_t = max(N - G/2, 0)",
            "N_c = N + N_v/2",
            "η = 2·M/(G·B_0)",
        ),
        assumptions=(
            "The vertical load is spread evenly over the pier, so half of it reaches each end.",
            "The end members carry the whole moment.",
        ),
        limitations=(
            GB_SCOPE,
            "Check the compressed end member with mechanical/J-8008 or J-6202 and the bearing on the sill plate.",
        ),
        sources=(gb50005("9.3.5, 9.3.7", "Equation 9.3.5; overturning by statics."),),
        related=(
            "mechanical/J-8004",
            "mechanical/J-8006",
            "mechanical/J-8008",
        ),
        formula=_formula,
    )
)
