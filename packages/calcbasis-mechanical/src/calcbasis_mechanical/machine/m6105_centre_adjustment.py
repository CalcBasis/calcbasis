"""mechanical/M-6105 — adjustment of the centre distance to fit and to tension a belt (ISO 155)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-6105"
ISO_155 = Source(
    title="ISO 155:1998, Belt drives — Pulleys — Limiting values for adjustment of centres (as IS 15146:2002)",
    publisher="ISO, 1998; Bureau of Indian Standards, 2002",
    license_status="cite_only",
    section="4 and 5, tables 1, 6 and 7",
    url="https://law.resource.org/pub/in/bis/S01/is.15146.2002.pdf",
    note="Read in the identical Indian Standard. The tables 2 to 5 with pulley tolerances, groove widths and groove pitches are not "
    "reproduced; their values are inputs.",
)
BELTS = ("v_belt", "joined_v_belt", "v_ribbed", "synchronous", "flat")
FIBRE = {"low_modulus": 0.016, "middle_modulus": 0.011, "high_modulus": 0.005}
FLANGE = ("large_or_both", "small_only", "none")


def _formula(v, ctx):
    kind, length, centre = v["belt_type"], v["belt_length"], v["centre_distance"]
    slack1 = slack2 = take1 = take2 = take3 = 0.0
    if kind == "flat":
        need(CALC_ID, v, "a flat belt", "pulley_tolerances", "small_diameter", "large_diameter", "belt_fibre")
        slack1, slack2 = 2.0 * v["pulley_tolerances"], 0.01 * length
        take1, take2 = 1.5 * v["pulley_tolerances"], 0.01 * length
        take3 = 0.003 * (v["small_diameter"] + v["large_diameter"])
        take4 = FIBRE[v["belt_fibre"]] * length
    elif kind == "synchronous":
        need(CALC_ID, v, "a synchronous belt", "groove_size", "flanges")
        p = v["groove_size"]
        if v["flanges"] == "large_or_both":
            factor = 2.5 if p < 4.0 else 1.8 if p < 7.0 else 1.5 if p < 17.0 else 2.0
        else:
            factor = 1.3 if v["flanges"] == "small_only" else 0.9
        slack1, take4 = factor * p, 0.005 * length
    else:
        need(CALC_ID, v, "a belt with grooves", "groove_size")
        slack1 = (2.0 if kind == "v_belt" else 5.1) * v["groove_size"]
        slack2 = take2 = 0.009 * length
        if kind == "v_ribbed":
            need(CALC_ID, v, "a V-ribbed belt", "belt_fibre")
            take4 = FIBRE[v["belt_fibre"]] * length
        else:
            take4 = 0.011 * length
    slack, take = slack1 + slack2, take1 + take2 + take3 + take4
    if slack >= centre:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pulleys would have to move together by {slack:.4g} mm, more than the centre distance.",
            hint="Check the units of belt_length, groove_size and centre_distance.",
        )
    if length <= 2.0 * centre:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a belt of {length:g} mm cannot reach around two pulleys {centre:g} mm apart.",
            hint="The belt has to be longer than twice the centre distance.",
        )
    out = {
        "slack_off": slack,
        "take_up": take,
        "slack_off_rounded": math.floor(slack + 0.5),
        "take_up_rounded": math.floor(take + 0.5),
        "slack_fitting": slack1,
        "take_wear": take4,
    }
    out["smallest_centre"] = centre - out["slack_off_rounded"]
    out["largest_centre"] = centre + out["take_up_rounded"]
    out["slot_length"] = out["slack_off_rounded"] + out["take_up_rounded"]
    for name, needed, text in (
        ("actual_slack_off", slack, "Too little way inwards: the belt cannot be fitted without force."),
        ("actual_take_up", take, "Too little way outwards: the belt cannot be tightened when it has stretched."),
    ):
        if v[name] is not None and v[name] < needed - 0.5:
            ctx.warn(name.replace("actual_", "") + "_too_small", text)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Centre distance adjustment for fitting and tensioning a belt",
        version="1.0.0",
        summary="How far the pulleys of a V-belt, V-ribbed, synchronous or flat belt drive must move together to fit the belt and apart to "
        "tighten it, by ISO 155, with the limits of the centre distance.",
        keywords=(
            "belt take-up allowance",
            "centre distance adjustment belt",
            "belt installation allowance",
            "motor slide rail length",
            "ISO 155",
            "tensioning travel V-belt",
            "带传动中心距调整量",
            "V 带安装余量",
            "张紧行程",
            "电机滑轨 调整量",
            "中心距调整范围",
        ),
        inputs=(
            Param("belt_type", "Kind of belt.", kind="choice", choices=BELTS),
            positive("belt_length", "Length of the belt.", "mm", "L"),
            positive("centre_distance", "Nominal centre distance.", "mm", "E"),
            optional(
                "groove_size",
                "V-belt: datum width of the groove; joined: effective width; V-ribbed: groove pitch; synchronous: belt pitch.",
                "mm",
                "w",
            ),
            Param(
                "belt_fibre",
                "Tension member of a flat or V-ribbed belt: low such as polyamide, middle such as polyester, high such as aramid, glass or "
                "steel.",
                kind="choice",
                choices=tuple(FIBRE),
                required=False,
            ),
            Param(
                "flanges",
                "Flanges of a synchronous drive on the side where the belt is put on.",
                kind="choice",
                choices=FLANGE,
                required=False,
            ),
            optional("small_diameter", "Diameter of the small flat pulley.", "mm", "d"),
            optional("large_diameter", "Diameter of the large flat pulley.", "mm", "D"),
            optional(
                "pulley_tolerances", "Sum of the diameter tolerances (plus or minus) of both flat pulleys.", "mm", "δ"
            ),
            optional("actual_slack_off", "Way inwards that your slide has.", "mm", "i_a"),
            optional("actual_take_up", "Way outwards that your slide has.", "mm", "s_a"),
        ),
        outputs=(
            Output("slack_off_rounded", "Way to move together, rounded to whole mm.", "mm", "i_r"),
            Output("take_up_rounded", "Way to move apart, rounded to whole mm.", "mm", "s_r"),
            Output("smallest_centre", "Smallest centre distance that must be possible.", "mm", "E_min"),
            Output("largest_centre", "Largest centre distance that must be possible.", "mm", "E_max"),
            Output("slot_length", "Whole way of the slide.", "mm", "l"),
            Output("slack_off", "Way to move together.", "mm", "i"),
            Output("take_up", "Way to move apart.", "mm", "s"),
            Output(
                "slack_fitting", "Part of the way that lifts the belt over the rims.", "mm", "i_1", intermediate=True
            ),
            Output("take_wear", "Part of the way for stretch and wear.", "mm", "s_4", intermediate=True),
        ),
        formulas=(
            "V-belt: i = 2·w + 0.009·L, joined V-belts: i = 5.1·w + 0.009·L; s = 0.02·L",
            "V-ribbed: i = 5.1·w + 0.009·L, s = (0.009 + c)·L",
            "synchronous: i = f·w, s = 0.005·L",
            "flange large or both: f = 2.5, 1.8, 1.5, 2 for w < 4, 7, 17, ≥ 17 mm; small 1.3; none 0.9",
            "flat: i = 2·δ + 0.01·L, s = 1.5·δ + (0.01 + c)·L + 0.003·(d + D)",
            "c = 0.016 low, 0.011 middle, 0.005 high modulus of the tension member",
            "E_min = E − i_r, E_max = E + s_r, l = i_r + s_r",
        ),
        assumptions=(
            "Two pulleys, one of them on a slide. Flat pulleys are crowned.",
            "The table gives f for the pitches MXL to XXH. The limits between them are ours, half way between two pitches.",
        ),
        limitations=(
            "The standard calls these values least values for machine builders and largest values for belt makers.",
            "Agree the value with the belt maker for V-ribbed pulleys with flanges and for high flanges of synchronous pulleys.",
            "Drives with a tensioning pulley are not covered.",
        ),
        sources=(ISO_155,),
        related=("mechanical/M-6001", "mechanical/M-6005", "mechanical/M-6104", "mechanical/M-6202"),
        formula=_formula,
    )
)
