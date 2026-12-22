"""mechanical/F-1302 — NAS 1638 contamination class from particle counts."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

PARKER_CONTAMINATION = Source(
    title="Guide to contamination standards",
    publisher="Parker Hannifin",
    license_status="method_cited",
    url="https://res.cloudinary.com/iwh/image/upload/q_auto,g_center/assets/1/26/Parker_Guide_to_Contamination.pdf",
    note="Read for the limits of the classes 00, 0, 1, 6 and 12 of NAS 1638 and for the ISO 4406 codes that go with the "
    "classes 2 to 12, for example class 6 with 17/15/12. NAS 1638 itself was not read.",
)

BASES = {"5_15": 250.0, "15_25": 182400.0 / 4096.0, "25_50": 32400.0 / 4096.0, "50_100": 5760.0 / 4096.0, "100": 0.25}
"""Limits of class 0 per 100 mL before rounding: those of class 12 halved twelve times."""
RANGES = {
    "5_15": "5 to 15 µm",
    "15_25": "15 to 25 µm",
    "25_50": "25 to 50 µm",
    "50_100": "50 to 100 µm",
    "100": "above 100 µm",
}

CALC_ID = "mechanical/F-1302"


def class_limit(size: str, step: int) -> float:
    """Most particles in 100 mL that class ``step`` allows; -1 stands for class 00."""
    return float(math.floor(BASES[size] * 2.0**step + 0.6))


def _formula(v, ctx):
    classes = {}
    for size in BASES:
        count = v[f"count_{size}"]
        if count is None:
            continue
        classes[size] = next((k for k in range(-1, 13) if count <= class_limit(size, k)), 13)
    worst = max(classes.values())
    out = {f"class_{size}": float(k) for size, k in classes.items()}
    out["nas_class"] = float(worst)
    deciding = max(classes, key=lambda size: classes[size])
    if worst > 12:
        ctx.warn("above_class_12", "At least one count lies above class 12, the dirtiest class of NAS 1638.")
    elif worst < 0:
        ctx.warn("class_00", "The oil is in class 00, the cleanest one; it is given here as -1.")
    if 2 <= worst <= 12:
        out.update(iso_code_4=float(worst + 11), iso_code_6=float(worst + 9), iso_code_14=float(worst + 6))
    if worst <= 12:
        out["limit_5_15"] = class_limit("5_15", worst)
    if len(classes) > 1 and max(classes.values()) - min(classes.values()) >= 3:
        ctx.warn(
            "uneven_sizes",
            f"The range {RANGES[deciding]} is much dirtier than the others; look at that range by itself.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="NAS 1638 contamination class of an oil from particle counts",
        version="1.0.0",
        summary=(
            "Class 00 to 12 of the old aerospace standard NAS 1638 from the particles in 100 mL of oil in five "
            "size ranges, with the class of each range and the ISO 4406 code that goes with it."
        ),
        keywords=(
            "NAS 1638 class",
            "NAS class from particle count",
            "NAS 1638 to ISO 4406",
            "NAS 7 oil cleanliness",
            "aerospace contamination class",
            "NAS 1638 等级",
            "NAS 等级 颗粒数",
            "NAS 6级",
            "NAS 与 ISO 4406 对照",
            "油液污染度 NAS",
        ),
        inputs=(
            Param(
                "count_5_15", "Particles from 5 to 15 µm in 100 mL of oil.", symbol="N_1", required=True, hard_min=0.0
            ),
            Param(
                "count_15_25",
                "Particles from 15 to 25 µm in 100 mL of oil.",
                symbol="N_2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "count_25_50",
                "Particles from 25 to 50 µm in 100 mL of oil.",
                symbol="N_3",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "count_50_100",
                "Particles from 50 to 100 µm in 100 mL of oil.",
                symbol="N_4",
                required=False,
                hard_min=0.0,
            ),
            Param("count_100", "Particles above 100 µm in 100 mL of oil.", symbol="N_5", required=False, hard_min=0.0),
        ),
        outputs=(
            Output(
                "nas_class",
                "Class of the oil, the worst of all ranges; class 00 is given as -1, 13 stands for above 12.",
                "1",
                "K",
            ),
            Output("class_5_15", "Class of the range 5 to 15 µm.", "1", "K_1"),
            Output("class_15_25", "Class of the range 15 to 25 µm.", "1", "K_2"),
            Output("class_25_50", "Class of the range 25 to 50 µm.", "1", "K_3"),
            Output("class_50_100", "Class of the range 50 to 100 µm.", "1", "K_4"),
            Output("class_100", "Class of the range above 100 µm.", "1", "K_5"),
            Output("iso_code_4", "ISO 4406 code at 4 µm that goes with the class.", "1", "R_4"),
            Output("iso_code_6", "ISO 4406 code at 6 µm that goes with the class.", "1", "R_6"),
            Output("iso_code_14", "ISO 4406 code at 14 µm that goes with the class.", "1", "R_14"),
            Output("limit_5_15", "Most particles of 5 to 15 µm in 100 mL in this class.", "1", "N_max"),
        ),
        formulas=(
            "N_max,i(K) = B_i·2^K, rounded; B_i = 250, 44.5, 7.91, 1.41, 0.25",
            "K_i: N_max,i(K_i − 1) < N_i ≤ N_max,i(K_i)",
            "K = max(K_i)",
            "R_4 = K + 11, R_6 = K + 9, R_14 = K + 6 for K = 2 … 12",
        ),
        assumptions=(
            ("The counts are those of each range, not of all larger particles, in 100 mL."),
            ("The rounded limits differ from the printed table by one particle at most."),
        ),
        limitations=(
            (
                "The ISO code is only a pairing used in practice. The two standards count different sizes, so "
                "take the real counts to mechanical/F-1301 where you have them."
            ),
            (
                "NAS 1638 is no longer used for new designs; its successor SAE AS4059 counts cumulatively and is "
                "not covered."
            ),
        ),
        sources=(PARKER_CONTAMINATION,),
        related=(
            "mechanical/F-1301",
            "mechanical/F-1304",
            "mechanical/F-1310",
        ),
        formula=_formula,
    )
)
