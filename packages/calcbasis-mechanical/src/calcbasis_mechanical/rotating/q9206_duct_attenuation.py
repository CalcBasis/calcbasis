"""mechanical/Q-9206 — sound attenuation of a duct run with a silencer."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DUCT_SOUND, OCTAVES
from .q9202_fan_sound_power import weighting

CALC_ID = "mechanical/Q-9206"


BANDS = OCTAVES[1:]
INCH, FOOT = 25.4, 0.3048  # mm, m
SILENCERS = {
    "low_3ft": (2, 4, 8, 14, 21, 22, 14, 11),
    "low_5ft": (3, 5, 11, 23, 31, 34, 19, 13),
    "low_7ft": (5, 9, 16, 32, 41, 43, 24, 16),
    "low_10ft": (6, 15, 22, 37, 52, 53, 35, 23),
    "standard_3ft": (3, 6, 13, 23, 33, 33, 23, 14),
    "standard_5ft": (4, 11, 20, 37, 44, 44, 36, 22),
    "standard_7ft": (6, 13, 28, 42, 47, 47, 45, 30),
    "standard_10ft": (8, 15, 35, 50, 56, 57, 57, 40),
}
UNLINED_ELBOW = (1, 2, 3, 3, 3, 3, 3, 3)
LINED_ELBOW = (  # least diameter in inches, losses
    (41, (2, 3, 4, 5, 6, 8, 10, 12)),
    (21, (1, 2, 3, 4, 5, 6, 8, 10)),
    (11, (0, 1, 2, 3, 4, 6, 8, 10)),
    (0, (0, 0, 1, 2, 3, 4, 6, 8)),
)
END_WIDTH = (6, 8, 10, 12, 16, 20, 24, 28, 32, 36, 48, 72)  # inches
END_LOSS = {  # 63 to 1000 Hz; none above
    "free": (
        (20, 18, 16, 14, 12, 10, 9, 8, 7, 6, 5, 3),
        (14, 12, 10, 9, 7, 6, 5, 4, 3, 3, 2, 1),
        (9, 7, 6, 5, 3, 2, 2, 1, 1, 1, 1, 0),
        (5, 3, 2, 2, 1, 1, 1, 0, 0, 0, 0, 0),
        (2, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0),
    ),
    "hard": (
        (18, 16, 14, 13, 10, 9, 8, 7, 6, 5, 4, 2),
        (13, 10, 9, 8, 6, 5, 4, 3, 2, 2, 1, 1),
        (8, 6, 3, 4, 2, 2, 1, 1, 1, 1, 0, 0),
        (4, 2, 2, 1, 1, 1, 0, 0, 0, 0, 0, 0),
        (1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0),
    ),
}


def _end_loss(width: float, column) -> float:
    """Loss at the open end, linear between the widths of the table."""
    i = next(i for i in range(1, len(END_WIDTH)) if width <= END_WIDTH[i] * (1.0 + 1e-9))
    a, b = END_WIDTH[i - 1], END_WIDTH[i]
    return column[i - 1] + (width - a) / (b - a) * (column[i] - column[i - 1])


def _formula(v, ctx):
    loss = [0.0] * len(BANDS)

    def lose(values, times: float = 1.0) -> None:
        for i, x in enumerate(values):
            loss[i] += times * x

    for duct in v["ducts"] or ():
        ratio = 2.0 * (duct["width"] + duct["height"]) / (duct["width"] * duct["height"]) * INCH
        low = (0.0, 0.3) if ratio > 0.31 else (0.3, 0.1) if ratio >= 0.13 else (0.1, 0.1)
        lose((*low, *(0.1,) * 6), duct["length"] / FOOT * (2.0 if v["insulation"] == "yes" else 1.0))
    lose(UNLINED_ELBOW, v["unlined_elbows"])
    for elbow in v["lined_elbows"] or ():
        lose(next(row for least, row in LINED_ELBOW if elbow["diameter"] / INCH >= least))
    split = -10.0 * sum(
        math.log10(b["branch_area"] / (b["branch_area"] + b["other_area"])) for b in v["branches"] or ()
    )
    lose((split,) * len(BANDS))
    if v["end_diameter"] is not None:
        lose([_end_loss(v["end_diameter"] / INCH, column) for column in END_LOSS[v["end_mounting"]]])
    if v["silencer"] != "none":
        lose(SILENCERS[v["silencer"]])
    for part in v["other_losses"] or ():
        lose([part[f"loss_{b}"] for b in BANDS])
    if max(loss) > 50.0:
        ctx.warn(
            "flanking", "More than about 50 dB is seldom reached: sound travels along the duct walls past the parts."
        )
    start = [v[f"fan_{b}"] for b in BANDS]
    left = [a - b for a, b in zip(start, loss, strict=True)]
    out = {f"loss_{b}": x for b, x in zip(BANDS, loss, strict=True)}
    out |= {f"level_{b}": x for b, x in zip(BANDS, left, strict=True)}
    return out | {"branch_loss": split, "fan_weighted": _weighted(start), "weighted_level": _weighted(left)}


def _weighted(levels) -> float:
    return 10.0 * math.log10(sum(10.0 ** ((x + weighting(b)) / 10.0) for x, b in zip(levels, BANDS, strict=True)))


register(
    Calculation(
        id=CALC_ID,
        name="Sound attenuation of a duct run with a silencer",
        version="1.0.0",
        summary="Sound power that leaves the end of a duct in octave bands, from the sound power of the fan less the losses in unlined ducts, at branches, elbows and the open end, and in a silencer, by the tables of the American noise manual UFC 3-450-01.",
        keywords=(
            "duct attenuation",
            "duct silencer",
            "sound attenuator",
            "insertion loss",
            "end reflection",
            "elbow loss",
            "风管消声",
            "消声器",
            "插入损失",
            "末端反射",
            "弯头衰减",
            "风机噪声",
        ),
        inputs=(
            Param(
                "fan_63",
                "Sound power level that enters the duct in the octave band of 63 Hz.",
                unit="dB",
                symbol="L_63",
                hard_min=-20.0,
                hard_max=200.0,
            ),
            Param(
                "fan_125",
                "Sound power level that enters the duct in the octave band of 125 Hz.",
                unit="dB",
                symbol="L_125",
                hard_min=-20.0,
                hard_max=200.0,
            ),
            Param(
                "fan_250",
                "Sound power level that enters the duct in the octave band of 250 Hz.",
                unit="dB",
                symbol="L_250",
                hard_min=-20.0,
                hard_max=200.0,
            ),
            Param(
                "fan_500",
                "Sound power level that enters the duct in the octave band of 500 Hz.",
                unit="dB",
                symbol="L_500",
                hard_min=-20.0,
                hard_max=200.0,
            ),
            Param(
                "fan_1000",
                "Sound power level that enters the duct in the octave band of 1000 Hz.",
                unit="dB",
                symbol="L_1000",
                hard_min=-20.0,
                hard_max=200.0,
            ),
            Param(
                "fan_2000",
                "Sound power level that enters the duct in the octave band of 2000 Hz.",
                unit="dB",
                symbol="L_2000",
                hard_min=-20.0,
                hard_max=200.0,
            ),
            Param(
                "fan_4000",
                "Sound power level that enters the duct in the octave band of 4000 Hz.",
                unit="dB",
                symbol="L_4000",
                hard_min=-20.0,
                hard_max=200.0,
            ),
            Param(
                "fan_8000",
                "Sound power level that enters the duct in the octave band of 8000 Hz.",
                unit="dB",
                symbol="L_8000",
                hard_min=-20.0,
                hard_max=200.0,
            ),
            Param(
                "ducts",
                "Straight rectangular ducts of thin sheet metal without lining.",
                kind="table",
                fields=(
                    Param("width", "Inner width.", unit="mm", hard_min=0.0, hard_min_exclusive=True),
                    Param("height", "Inner height.", unit="mm", hard_min=0.0, hard_min_exclusive=True),
                    Param("length", "Length.", unit="m", hard_min=0.0, hard_min_exclusive=True),
                ),
                min_rows=1,
                max_rows=30,
                required=False,
            ),
            Param(
                "insulation",
                "Glass fibre insulation on the outside of these ducts.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="bare ducts",
            ),
            Param(
                "unlined_elbows",
                "Number of 90° elbows without lining: round, or rectangular with turning vanes.",
                symbol="N_e",
                required=False,
                default=0,
                default_reason="none",
                hard_min=0.0,
                hard_max=30.0,
                whole=True,
            ),
            Param(
                "lined_elbows",
                "90° elbows with 25 mm lining, also in the ducts next to them.",
                kind="table",
                fields=(
                    Param(
                        "diameter",
                        "Diameter, or side of the duct in the plane of the turn.",
                        unit="mm",
                        hard_min=127.0,
                        hard_max=2032.0,
                    ),
                ),
                min_rows=1,
                max_rows=30,
                required=False,
            ),
            Param(
                "branches",
                "Branches that the sound follows.",
                kind="table",
                fields=(
                    Param(
                        "branch_area",
                        "Area of the branch that is followed.",
                        unit="m**2",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("other_area", "Area of all other ducts behind the branch.", unit="m**2", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=30,
                required=False,
            ),
            Param(
                "end_diameter",
                "Diameter of the open end, or its mean width.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=152.4,
                hard_max=1828.8,
            ),
            Param(
                "end_mounting",
                "Open end in an acoustic ceiling or free, or flush in a hard surface.",
                kind="choice",
                choices=("free", "hard"),
                required=False,
                default="free",
                default_reason="acoustic ceiling",
            ),
            Param(
                "silencer",
                "Silencer: low or standard pressure drop and its length in feet.",
                kind="choice",
                choices=(
                    "none",
                    "low_3ft",
                    "low_5ft",
                    "low_7ft",
                    "low_10ft",
                    "standard_3ft",
                    "standard_5ft",
                    "standard_7ft",
                    "standard_10ft",
                ),
                required=False,
                default="none",
                default_reason="no silencer",
            ),
            Param(
                "other_losses",
                "Losses of other parts from their makers, such as lined ducts, one row for each part.",
                kind="table",
                fields=(
                    Param("loss_63", "Loss at 63 Hz.", unit="dB", hard_min=0.0),
                    Param("loss_125", "Loss at 125 Hz.", unit="dB", hard_min=0.0),
                    Param("loss_250", "Loss at 250 Hz.", unit="dB", hard_min=0.0),
                    Param("loss_500", "Loss at 500 Hz.", unit="dB", hard_min=0.0),
                    Param("loss_1000", "Loss at 1000 Hz.", unit="dB", hard_min=0.0),
                    Param("loss_2000", "Loss at 2000 Hz.", unit="dB", hard_min=0.0),
                    Param("loss_4000", "Loss at 4000 Hz.", unit="dB", hard_min=0.0),
                    Param("loss_8000", "Loss at 8000 Hz.", unit="dB", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=20,
                required=False,
            ),
        ),
        outputs=(
            Output("loss_63", "Loss of the whole run at 63 Hz.", "dB", "ΔL_63"),
            Output("loss_125", "Loss of the whole run at 125 Hz.", "dB", "ΔL_125"),
            Output("loss_250", "Loss of the whole run at 250 Hz.", "dB", "ΔL_250"),
            Output("loss_500", "Loss of the whole run at 500 Hz.", "dB", "ΔL_500"),
            Output("loss_1000", "Loss of the whole run at 1000 Hz.", "dB", "ΔL_1000"),
            Output("loss_2000", "Loss of the whole run at 2000 Hz.", "dB", "ΔL_2000"),
            Output("loss_4000", "Loss of the whole run at 4000 Hz.", "dB", "ΔL_4000"),
            Output("loss_8000", "Loss of the whole run at 8000 Hz.", "dB", "ΔL_8000"),
            Output("level_63", "Sound power level that leaves the end at 63 Hz.", "dB", "L_o63"),
            Output("level_125", "Sound power level that leaves the end at 125 Hz.", "dB", "L_o125"),
            Output("level_250", "Sound power level that leaves the end at 250 Hz.", "dB", "L_o250"),
            Output("level_500", "Sound power level that leaves the end at 500 Hz.", "dB", "L_o500"),
            Output("level_1000", "Sound power level that leaves the end at 1000 Hz.", "dB", "L_o1000"),
            Output("level_2000", "Sound power level that leaves the end at 2000 Hz.", "dB", "L_o2000"),
            Output("level_4000", "Sound power level that leaves the end at 4000 Hz.", "dB", "L_o4000"),
            Output("level_8000", "Sound power level that leaves the end at 8000 Hz.", "dB", "L_o8000"),
            Output("branch_loss", "Loss of all branches, the same in every band.", "dB", "ΔL_B"),
            Output("fan_weighted", "Sound power level at the fan, A-weighted.", "dB", "L_WA"),
            Output("weighted_level", "Sound power level at the end, A-weighted.", "dB", "L_oA"),
        ),
        formulas=(
            "L_o = L − Σ ΔL in each octave band",
            "ΔL_B = −10·lg[B/(B + O)] for each branch",
            "ΔL_duct = a·l, a from the table for 2·(w + h)/(w·h)",
            "L_oA = 10·lg Σ 10^((L_o + A)/10)",
        ),
        assumptions=(
            "The losses of the parts add up in each octave band.",
            "At a branch the sound splits by the areas.",
            "Between the widths of the table the loss at the open end changes evenly.",
        ),
        limitations=(
            "Sound that the air makes in elbows, dampers, silencers and grilles is not included and often governs at high velocity.",
            "The duct table holds for rectangular ducts of usual thin sheet metal, not for round or thick ones; the end loss does not hold when the last duct is shorter than 3 to 5 diameters or flexible.",
            "Values of silencers are typical ones for about 5 m/s: use the figures of the maker for a purchase.",
        ),
        sources=(DUCT_SOUND,),
        related=(
            "mechanical/Q-9202",
            "mechanical/Q-9205",
            "mechanical/Q-9204",
        ),
        formula=_formula,
    )
)
