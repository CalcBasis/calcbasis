"""mechanical/Y-5005 — punch and die size with clearance."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import LOCATING, SJTU, need, scope_error

CALC_ID = "mechanical/Y-5005"


def _formula(v, ctx):
    low, high = v["nominal"] + v["lower_deviation"], v["nominal"] + v["upper_deviation"]
    if high < low:
        raise scope_error(CALC_ID, "the upper deviation is below the lower one.", "Swap the deviations.")
    reserve = v["wear_share"] * (high - low)
    side = v["least_clearance"] * v["thickness"]
    if v["operation"] == "blank":
        die = high - reserve
        punch = die - 2.0 * side
    else:
        punch = low + reserve
        die = punch + 2.0 * side
    if punch <= 0.0 or low <= 0.0:
        raise scope_error(CALC_ID, "the punch has no size left.", "Check the size of the part and the clearance.")
    out = {
        "punch_size": punch,
        "die_size": die,
        "clearance_side": side,
        "clearance_total": 2.0 * side,
        "wear_reserve": reserve,
    }
    if v["greatest_clearance"] is not None:
        room = 2.0 * (v["greatest_clearance"] - v["least_clearance"]) * v["thickness"]
        if room <= 0.0:
            raise scope_error(CALC_ID, "the largest clearance is not above the smallest one.", "Swap the clearances.")
        out["tolerance_room"] = room
        used = (v["punch_tolerance"] or 0.0) + (v["die_tolerance"] or 0.0)
        out["tolerance_use"] = used / room
        if used > room:
            ctx.warn(
                "tools_too_coarse", "The tool tolerances may exceed the largest clearance: fit one tool to the other."
            )
    elif v["punch_tolerance"] is not None or v["die_tolerance"] is not None:
        need(CALC_ID, v, ("greatest_clearance",), "the check of the tool tolerances")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Punch and die size with clearance",
        version="1.0.0",
        summary="Size of punch and die for a blank or a hole from the tolerance of the part, the clearance as a share of the thickness and the allowance for wear, with a check of the tool tolerances.",
        keywords=(
            "punch size",
            "die size",
            "blanking clearance",
            "piercing",
            "凸模尺寸",
            "凹模尺寸",
            "冲裁间隙",
            "刃口尺寸",
        ),
        inputs=(
            Param(
                "operation",
                "Blank: the piece punched out is the part. Hole: the sheet is the part.",
                kind="choice",
                choices=("blank", "hole"),
            ),
            Param("nominal", "Nominal size of the part.", unit="mm", symbol="A", hard_min=0.0, hard_min_exclusive=True),
            Param("upper_deviation", "Upper deviation of the part.", unit="mm", symbol="ES"),
            Param("lower_deviation", "Lower deviation of the part.", unit="mm", symbol="EI"),
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "least_clearance",
                "Smallest clearance on each side over the thickness.",
                symbol="c_1",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "greatest_clearance",
                "Largest clearance on each side over the thickness, for a new tool.",
                symbol="c_2",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "wear_share",
                "Share of the tolerance of the part that is kept for wear.",
                symbol="x",
                required=False,
                default=1.0,
                default_reason="the new tool makes the part that wear leads away from",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "punch_tolerance",
                "Tolerance of the punch, towards less metal.",
                unit="mm",
                symbol="T_p",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "die_tolerance",
                "Tolerance of the die, towards less metal.",
                unit="mm",
                symbol="T_d",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("punch_size", "Size of the punch.", "mm", "d_p"),
            Output("die_size", "Size of the die.", "mm", "d_d"),
            Output("clearance_side", "Smallest clearance on each side.", "mm", "c"),
            Output("clearance_total", "Smallest difference of die and punch.", "mm", "Z"),
            Output("wear_reserve", "Growth or shrinkage of the part that wear may cause.", "mm", "w"),
            Output("tolerance_room", "Room for the tolerances of both tools.", "mm", "T_r"),
            Output("tolerance_use", "Tolerances of the tools over that room.", "1", "u_T"),
        ),
        formulas=(
            "c = c_1·t, Z = 2·c",
            "d_d = A + ES − x·(ES − EI), d_p = d_d − Z (blank)",
            "d_p = A + EI + x·(ES − EI), d_d = d_p + Z (hole)",
            "T_p + T_d ≤ 2·(c_2 − c_1)·t",
        ),
        assumptions=(
            "The blank takes the size of the die, the hole the size of the punch.",
            "A die wears larger and a punch smaller, so a die starts small and a punch large within the tolerance.",
        ),
        limitations=(
            "Sizes that shrink with wear of the die, as inner corners of a blank, follow the rule for holes.",
            "The sheet springs back by some hundredths of a millimetre after the cut.",
        ),
        sources=(
            SJTU,
            LOCATING,
        ),
        related=(
            "mechanical/Y-5001",
            "mechanical/Y-5012",
            "mechanical/M-1010",
        ),
        formula=_formula,
    )
)
