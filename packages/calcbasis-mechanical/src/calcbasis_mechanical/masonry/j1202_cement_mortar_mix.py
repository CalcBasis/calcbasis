"""mechanical/J-1202 — trial mix of cement mortar, with or without fly ash (JGJ/T 98)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MORTAR_CLASS, MORTAR_MARGIN, MORTAR_VOLUME, SAND_DENSITY, jgj98, scope_error

CALC_ID = "mechanical/J-1202"


_TABLES = {  # kg/m³, Tables 5.1.2-1 and 5.1.2-2
    "cement": {
        "M5": (200.0, 230.0),
        "M7.5": (230.0, 260.0),
        "M10": (260.0, 290.0),
        "M15": (290.0, 330.0),
        "M20": (340.0, 400.0),
        "M25": (360.0, 410.0),
        "M30": (430.0, 480.0),
    },
    "fly_ash": {"M5": (210.0, 240.0), "M7.5": (240.0, 270.0), "M10": (270.0, 300.0), "M15": (300.0, 330.0)},
}


def _formula(v, ctx):
    table = _TABLES[v["binder"]]
    if v["grade"] not in table:
        raise scope_error(CALC_ID, "the table for fly ash ends at M15.", "Use cement only, or a lower grade.")
    low, high = table[v["grade"]]
    ash = v["ash_share"] if v["binder"] == "fly_ash" else 0.0
    if v["binder"] == "fly_ash" and ash < 0.15:
        ctx.warn("little_ash", "The code expects 15 to 25 percent of fly ash.")
    if not 270.0 <= v["water"] <= 330.0:
        ctx.warn("water_range", "The code gives 270 to 330 kg/m³ of water for cement mortar.")
    binder = (low + v["place"] * (high - low)) * v["volume"]
    strength = float(v["grade"][1:])
    return {
        "cement": (1.0 - ash) * binder,
        "fly_ash": ash * binder,
        "sand": v["sand_density"] * v["volume"],
        "water_mass": v["water"] * v["volume"],
        "trial_strength": MORTAR_MARGIN[v["control"]] * strength,
        "binder_low": low,
        "binder_high": high,
        "cement_grade": 32.5 if strength <= 15.0 else 42.5,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Trial mix of cement mortar, with or without fly ash (JGJ/T 98)",
        version="1.0.0",
        summary="Cement, fly ash, sand and water for masonry mortar of grade M5 to M30 from the tables of the code, and the strength to aim at in the trial.",
        keywords=(
            "cement mortar mix",
            "mortar mix proportion",
            "fly ash mortar",
            "ready-mixed mortar",
            "trial strength",
            "水泥砂浆",
            "砂浆配合比",
            "粉煤灰砂浆",
            "预拌砂浆",
            "试配强度",
            "masonry",
            "砌体结构",
            "JGJ/T 98",
        ),
        inputs=(
            Param(
                "grade",
                "Strength grade of the mortar.",
                kind="choice",
                choices=("M5", "M7.5", "M10", "M15", "M20", "M25", "M30"),
            ),
            Param(
                "binder",
                "cement: cement only. fly_ash: cement with fly ash.",
                kind="choice",
                choices=("cement", "fly_ash"),
                required=False,
                default="cement",
                default_reason="the plain mortar",
            ),
            MORTAR_CLASS,
            SAND_DENSITY,
            Param(
                "place",
                "Place in the range of the table, 0 at its lower and 1 at its upper end.",
                symbol="p",
                required=False,
                default=0.5,
                default_reason="middle of the range",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "ash_share",
                "Fly ash as a share of the binder.",
                symbol="r_f",
                required=False,
                default=0.2,
                default_reason="middle of 15 to 25 percent",
                hard_max=0.25,
                hard_min=0.0,
            ),
            Param(
                "water",
                "Water per cubic metre. The code gives 270 to 330.",
                unit="kg/m**3",
                symbol="Q_w",
                required=False,
                default=300.0,
                default_reason="middle of 270 to 330 kg",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            MORTAR_VOLUME,
        ),
        outputs=(
            Output("cement", "Mass of cement for the volume.", "kg", "m_c"),
            Output("fly_ash", "Mass of fly ash for the volume.", "kg", "m_f"),
            Output("sand", "Mass of dry sand for the volume.", "kg", "m_s"),
            Output("water_mass", "Mass of water for the volume.", "kg", "m_w"),
            Output("trial_strength", "Strength to aim at in the trial.", "MPa", "f_m0"),
            Output("binder_low", "Least binder of the table per cubic metre.", "kg/m**3", "Q_1"),
            Output("binder_high", "Most binder of the table per cubic metre.", "kg/m**3", "Q_2"),
            Output("cement_grade", "Strength grade of the cement for which the table is made.", "MPa", "f_cek"),
        ),
        formulas=(
            "f_m0 = k·f_2, k = 1.15 good, 1.20 ordinary, 1.25 poor",
            "Q_b = Q_1 + p·(Q_2 − Q_1)",
            "m_f = r_f·Q_b·V_m, m_c = (1 − r_f)·Q_b·V_m",
        ),
        assumptions=(
            "Medium sand, dry, with less than 0.5 percent of water.",
            "Take more water with fine sand and less with coarse sand.",
        ),
        limitations=(
            "JGJ/T 98-2010 is in force. A mix must be tried and corrected before use (5.3).",
            "For ready-mixed mortar only the trial strength holds; its maker sets the mix.",
            "Test two more mixes with 10 percent more and less cement (5.3.3).",
        ),
        sources=(jgj98("5.1.1, 5.1.2, 5.2.2", "Equation 5.1.1-1 and Tables 5.1.1, 5.1.2-1 and 5.1.2-2."),),
        related=(
            "mechanical/J-1201",
            "mechanical/J-1205",
            "mechanical/J-1006",
        ),
        formula=_formula,
    )
)
