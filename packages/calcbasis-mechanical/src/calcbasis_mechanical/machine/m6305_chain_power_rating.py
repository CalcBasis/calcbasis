"""mechanical/M-6305 — power rating of a roller chain from the equations of the American Chain Association."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._chain_drive import AUTODESK, RATING_TABLES, teeth
from ._drive import positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-6305"
HORSEPOWER = 0.74569987158227022  # kW
STRANDS = {"1": 1.0, "2": 1.7, "3": 2.5, "4": 3.3}
SERVICE = {
    "smooth": {"hydraulic_engine": 1.0, "electric_motor": 1.0, "mechanical_engine": 1.2},
    "moderate": {"hydraulic_engine": 1.2, "electric_motor": 1.3, "mechanical_engine": 1.4},
    "heavy": {"hydraulic_engine": 1.4, "electric_motor": 1.5, "mechanical_engine": 1.7},
}


def _formula(v, ctx):
    number = whole(CALC_ID, v["small_teeth"], "small_teeth", 9)
    inch, speed = v["pitch"] / 25.4, v["small_speed"]
    if 0.38 < inch < 0.49:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the impact constant is known for pitches up to 9.525 mm and from 12.7 mm.",
            hint="Give the pitch of a chain of the series 25, 35, 40, 50, ... in millimetres.",
        )
    constant = 29000.0 if inch < 0.4 else 17000.0
    plate = 0.0044 * number * speed**0.96 * inch ** (3.0 - 0.07 * inch)
    impact = constant * number**1.5 * inch**0.8 / speed**1.5
    rating = min(plate, impact) * HORSEPOWER
    strands = STRANDS[v["strands"]]
    service = v["service_factor"]
    if service is None:
        service = SERVICE[v["driven_machine"]][v["driver_machine"]]
    peak = (constant * number**0.5 / (0.0044 * inch ** (2.2 - 0.07 * inch))) ** (1.0 / 2.46)
    out = {
        "rating": rating,
        "plate_rating": plate * HORSEPOWER,
        "impact_rating": impact * HORSEPOWER,
        "allowable_power": rating * strands / service,
        "best_speed": peak,
        "chain_speed": speed * number * v["pitch"] / 6e4,
        "service_factor_used": service,
    }
    if v["power"] is not None:
        out["utilization"] = v["power"] / out["allowable_power"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("overloaded", "The power is above the rating. Take more teeth, more strands or another pitch.")
    if impact < plate:
        ctx.warn(
            "past_the_peak",
            "The impact of the rollers limits the drive: a higher speed lowers the rating. A smaller pitch with more strands is better.",
        )
    if number < 17:
        ctx.warn("few_teeth", "Fewer than 17 teeth make the chain run unevenly; use them for slow drives only.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roller chain power rating (ANSI chain, ACA equations)",
        version="1.0.0",
        summary="Rated power of a roller chain of the ANSI standard series from pitch, speed and teeth of the small wheel: fatigue of "
        "the link plates at low speed and impact of rollers and bushings at high speed, with strands and service factor.",
        keywords=(
            "roller chain power rating",
            "chain horsepower rating",
            "link plate fatigue",
            "roller bushing impact",
            "ANSI B29.1",
            "American Chain Association",
            "No. 40 chain horsepower",
            "滚子链额定功率",
            "链板疲劳",
            "滚子套筒冲击疲劳",
            "链条功率曲线",
            "多排链系数",
        ),
        inputs=(
            Param("pitch", "Pitch of the chain.", unit="mm", symbol="p", hard_min=6.3, hard_max=77.0),
            teeth("small_teeth", "Teeth of the small wheel.", "z_s"),
            Param("small_speed", "Speed of the small wheel.", unit="rpm", symbol="n_s", hard_min=1.0, hard_max=12000.0),
            Param(
                "strands",
                "Number of strands.",
                kind="choice",
                choices=tuple(STRANDS),
                default="1",
                default_reason="single strand",
            ),
            Param(
                "driver_machine",
                "Machine that drives: an engine with hydraulic coupling, an electric motor, or an engine with mechanical coupling.",
                kind="choice",
                choices=("electric_motor", "hydraulic_engine", "mechanical_engine"),
                default="electric_motor",
                default_reason="most common driver",
            ),
            Param(
                "driven_machine",
                "How evenly the driven machine runs.",
                kind="choice",
                choices=("smooth", "moderate", "heavy"),
                default="smooth",
                default_reason="even load",
            ),
            positive(
                "service_factor",
                "Service factor in place of the one from the two machines.",
                None,
                "K_S",
                required=False,
            ),
            optional("power", "Power to be transmitted.", "kW", "P"),
        ),
        outputs=(
            Output("rating", "Rated power of one strand.", "kW", "P_R"),
            Output("allowable_power", "Power the drive may transmit, with strands and service factor.", "kW", "P_all"),
            Output("utilization", "Power over allowable power.", "1", "u"),
            Output("plate_rating", "Limit by fatigue of the link plates.", "kW", "P_R1"),
            Output("impact_rating", "Limit by impact of rollers and bushings.", "kW", "P_R2"),
            Output("best_speed", "Speed at which the rating is largest.", "rpm", "n_opt"),
            Output("chain_speed", "Speed of the chain.", "m/s", "v"),
            Output("service_factor_used", "Service factor.", "1", "K_1"),
        ),
        formulas=(
            "p' = p/25.4 (inch), 1 hp = 0.7457 kW",
            "P_R1 = 0.0044·z_s·n_s^0.96·p'^(3 − 0.07·p') hp",
            "P_R2 = K_r·z_s^1.5·p'^0.8/n_s^1.5 hp, K_r = 29 000 (p ≤ 9.525 mm), 17 000 (p ≥ 12.7 mm)",
            "P_R = min(P_R1, P_R2), P_all = m·P_R/K_1, m = 1, 1.7, 2.5, 3.3",
            "u = P/P_all",
            "n_opt: P_R1 = P_R2",
            "v = n_s·z_s·p/60000",
        ),
        assumptions=(
            "Standard series of ANSI B29.1 (type A of ISO 606), about 100 links and 15 000 hours of full load.",
            "The chain gets the oil supply that mechanical/M-6309 names for its speed.",
        ),
        limitations=(
            "Not for the light chain No. 41, for the heavy series and for type B chains; use the tables of the maker.",
            "Galling between pin and bushing limits the drive at very high speed and is not calculated. Where the table of the maker "
            "is empty, the drive is not allowed.",
            "The equations come from a program manual and were checked against published tables, not against ANSI B29.1 itself.",
        ),
        sources=(AUTODESK, RATING_TABLES),
        related=("mechanical/M-6304", "mechanical/M-6309", "mechanical/M-6302", "mechanical/M-6310"),
        formula=_formula,
    )
)
