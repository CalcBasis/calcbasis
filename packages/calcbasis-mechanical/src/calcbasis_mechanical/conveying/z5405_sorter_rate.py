"""mechanical/Z-5405 — throughput of a sorter."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SPACING, one_of

CALC_ID = "mechanical/Z-5405"


def _formula(v, ctx):
    useful = v["fill"] / (1.0 + v["double_share"])
    net = useful * (1.0 - v["recirculation"])
    if one_of(CALC_ID, v, ("speed", "flow")) == "speed":
        speed = v["speed"]
    else:
        speed = v["flow"] * v["pitch"] / (3.6e6 * net)
    places = 3.6e6 * speed / v["pitch"]
    out = {
        "sorter_speed": speed,
        "places": places,
        "sorted_flow": places * net,
        "carried_flow": places * useful,
        "place_time": v["pitch"] / 1000.0 / speed,
    }
    if v["outlets"] is not None:
        out["outlet_flow"] = places * net / v["outlets"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Throughput of a sorter",
        version="1.0.0",
        summary="Loads per hour of a cross belt, tilt tray, shoe or wheel sorter from speed and pitch, less empty places and loads that go round again, or the speed for a wanted flow.",
        keywords=(
            "sorter capacity",
            "cross belt sorter",
            "tilt tray",
            "shoe sorter",
            "recirculation",
            "分拣机能力",
            "交叉带分拣机",
            "滑块分拣机",
            "摆轮分拣",
            "分拣效率",
        ),
        inputs=(
            Param(
                "pitch",
                "Length that one place takes: pitch of the carriers, or load plus gap on a shoe or wheel sorter.",
                unit="mm",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Speed of the sorter. Give the speed or the flow.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow",
                "Loads per hour wanted at the outlets.",
                unit="1/hour",
                symbol="q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fill",
                "Share of the places that get a load.",
                symbol="φ",
                required=False,
                default=1.0,
                default_reason="every place filled",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "double_share",
                "Share of the loads that take two places.",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="one place per load",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "recirculation",
                "Share of the loads on the sorter that miss their outlet and go round again.",
                symbol="r",
                required=False,
                default=0.0,
                default_reason="no load goes round again",
                hard_min=0.0,
                hard_max=0.99,
            ),
            Param(
                "outlets",
                "Number of outlets, for the mean flow of each.",
                symbol="z",
                required=False,
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("sorter_speed", "Speed of the sorter.", "m/s", "v_s"),
            Output("places", "Places per hour.", "1/hour", "q_p"),
            Output("sorted_flow", "Loads per hour that leave at the outlets.", "1/hour", "q_s"),
            Output("carried_flow", "Loads per hour that pass, with those that go round again.", "1/hour", "q_c"),
            Output("place_time", "Time from place to place, in which the outlet must act.", "s", "T"),
            Output("outlet_flow", "Mean loads per hour of one outlet.", "1/hour", "q_1"),
        ),
        formulas=(
            "q_p = 3600·v_s/p, T = p/v_s",
            "q_c = q_p·φ/(1 + d), q_s = q_c·(1 − r), q_1 = q_s/z",
        ),
        assumptions=(
            "Losses are spread evenly over time.",
            "Loads that go round again take a place that no new load can use.",
        ),
        limitations=(
            "The infeed must be able to fill the places: check its own rate.",
            "What fill and recirculation can be reached depends on the plant and is an input.",
        ),
        sources=(SPACING,),
        related=(
            "mechanical/Z-5401",
            "mechanical/Z-5402",
            "mechanical/Z-5404",
        ),
        formula=_formula,
    )
)
