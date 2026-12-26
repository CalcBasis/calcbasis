"""mechanical/N-2001 — heating load of a room."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_LOADS, scope_error

CALC_ID = "mechanical/N-2001"


BREAKS = {"continuous": 0.0, "daytime": 0.2, "occasional": 0.3}


def _formula(v, ctx):
    gap = v["room_temperature"] - v["outdoor_temperature"]
    if gap <= 0.0:
        raise scope_error(CALC_ID, "the room is not warmer than outdoors.", "No heat is lost.")
    basic = corrected = 0.0
    for part in v["parts"]:
        loss = part["temperature_factor"] * part["transmittance"] * part["area"] * gap
        basic += loss
        corrected += loss * (1.0 + part["addition"])
    extra = max((v["height"] or 0.0) - 4.0, 0.0)
    high = min(0.02 * extra, 0.15) if v["emitter"] == "radiators" else min(0.01 * extra, 0.08)
    breaks = BREAKS[v["use"]]
    envelope = corrected * (1.0 + high) * (1.0 + breaks)
    load = envelope + v["air_heat"] - v["steady_gains"]
    if load < 0.0:
        ctx.warn("no_heating", "The steady gains are larger than the losses: the room needs no heating.")
    out = {
        "load": load,
        "basic_loss": basic,
        "corrected_loss": corrected,
        "height_share": high,
        "break_share": breaks,
        "envelope_loss": envelope,
    }
    if v["floor_area"] is not None:
        out["load_per_area"] = load / v["floor_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heating load of a room: walls, windows and additions (GB 50736)",
        version="1.0.0",
        summary=(
            "Heat that a room loses through walls, windows, doors, roof and floor in the design winter, with the "
            "additions of GB 50736 for direction, wind, outer doors, high rooms and heating that is switched off "
            "at night."
        ),
        keywords=(
            "heating load calculation",
            "heat loss of a room",
            "building heat loss",
            "radiator sizing load",
            "orientation correction heating",
            "供暖热负荷",
            "围护结构耗热量",
            "附加耗热量",
            "朝向修正率",
            "高度附加率",
            "间歇附加率",
            "外门附加率",
        ),
        inputs=(
            Param(
                "parts",
                "Walls, windows, doors, roof and floor of the room.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param(
                        "transmittance",
                        "Heat transfer coefficient (U value).",
                        unit="W/(m**2*K)",
                        symbol="K",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("area", "Area.", unit="m**2", symbol="F", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "temperature_factor",
                        "Factor for the temperature behind the part, table 5.2.4: 1.0 outdoors and ground, 0.9 attic or floor above an open basement, 0.75 above a basement with windows, 0.7 to 0.4 to an unheated staircase, 0.3 at a movement joint.",
                        symbol="α",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                    Param(
                        "addition",
                        "Sum of the additions for this part: north 0 to 0.10, east and west −0.05, south-east and south-west −0.10 to −0.15, south −0.15 to −0.30; exposed site 0.05 to 0.10; outer door 0.65 times the storeys, 5 for a main entrance.",
                        symbol="x_a",
                        hard_min=-0.3,
                        hard_max=30.0,
                    ),
                ),
            ),
            Param(
                "room_temperature",
                "Design temperature of the room.",
                unit="degC",
                symbol="t_n",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "outdoor_temperature",
                "Design temperature outdoors for heating.",
                unit="degC",
                symbol="t_wn",
                hard_min=-60.0,
                hard_max=30.0,
            ),
            Param(
                "height",
                "Height of the room.",
                unit="m",
                symbol="H_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "emitter",
                "radiators: 2 % per metre above 4 m, at most 15 %. floor: floor heating, 1 % per metre, at most 8 %.",
                kind="choice",
                choices=("radiators", "floor"),
                default="radiators",
                default_reason="the usual case",
            ),
            Param(
                "use",
                "continuous: heated day and night. daytime: used by day only, 20 % more. occasional: seldom used, 30 % more.",
                kind="choice",
                choices=("continuous", "daytime", "occasional"),
                default="continuous",
                default_reason="no addition",
            ),
            Param(
                "air_heat",
                "Heat for cold air through gaps and doors, see mechanical/N-2003.",
                unit="W",
                symbol="Q_a",
                hard_min=0.0,
                default=0.0,
                default_reason="entered apart",
            ),
            Param(
                "steady_gains",
                "Steady heat from machines that may be deducted.",
                unit="W",
                symbol="Q_g",
                hard_min=0.0,
                default=0.0,
                default_reason="no steady gains",
            ),
            Param(
                "floor_area",
                "Floor area, for the load per area.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("load", "Heating load of the room.", "W", "Q_r"),
            Output("basic_loss", "Loss without additions.", "W", "Q_b"),
            Output("corrected_loss", "Loss with the additions of the parts.", "W", "Q_x"),
            Output("height_share", "Addition for the height.", "1", "x_h"),
            Output("break_share", "Addition for heating with breaks.", "1", "x_j"),
            Output("envelope_loss", "Loss of the envelope with all additions.", "W", "Q_e"),
            Output("load_per_area", "Load per floor area.", "W/m**2", "q_f"),
        ),
        formulas=(
            "Q_b = Σ α·K·F·(t_n − t_wn)",
            "Q_x = Σ α·K·F·(t_n − t_wn)·(1 + x_a)",
            "x_h = min(0.02·(H_r − 4 m), 0.15), floor heating min(0.01·(H_r − 4 m), 0.08)",
            "Q_e = Q_x·(1 + x_h)·(1 + x_j)",
            "x_j = 0, 0.2 or 0.3",
            "Q_r = Q_e + Q_a − Q_g, q_f = Q_r/A_f",
        ),
        assumptions=(
            "Steady state at the design temperature outdoors.",
            (
                "The addition for the height is counted on the loss with all other additions, as clause 5.2.7 "
                "explains. It does not apply to staircases."
            ),
        ),
        limitations=(
            "If the temperature behind a part is known, enter α as (t_n − that temperature)/(t_n − t_wn).",
            "Parts to rooms at least 5 K cooler have to be counted.",
            "Do not enter gains that come and go.",
            "The heat that flows between flats with own meters is not included.",
        ),
        sources=(GB_50736_LOADS,),
        related=(
            "mechanical/N-2003",
            "mechanical/N-7001",
            "mechanical/H-7201",
        ),
        formula=_formula,
    )
)
