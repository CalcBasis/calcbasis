"""mechanical/N-2101 — cooling load of walls, roofs and windows."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_LOADS, missing

CALC_ID = "mechanical/N-2101"


def _formula(v, ctx):
    parts, windows, room = v["parts"] or (), v["windows"] or (), v["room_temperature"]
    if not parts and not windows:
        raise missing(CALC_ID, "neither parts nor windows are given.", "Give at least one of the tables.")
    through = sum(p["transmittance"] * p["area"] * (p["load_temperature"] - room) for p in parts)
    possible = shaded = solar = 0.0
    for w in windows:
        gain = w["peak_gain"] * w["glass_area"]
        shade = w["outer_shade"] * w["inner_shade"] * w["glass_factor"]
        possible += gain
        shaded += shade * gain
        solar += w["load_factor"] * shade * gain
    load = through + solar
    if load < 0.0:
        ctx.warn("heat_leaves", "At this hour the envelope cools the room.")
    out = {"load": load, "transmission": through, "solar": solar}
    if load > 0.0 and through >= 0.0:
        out["solar_share"] = solar / load
    if possible > 0.0:
        out["mean_shading"] = shaded / possible
    if v["floor_area"] is not None:
        out["load_per_area"] = load / v["floor_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling load of walls, roofs, windows and sun at one hour (GB 50736)",
        version="1.0.0",
        summary=(
            "Cooling load at one hour of the day through walls, roofs and windows from the cooling load "
            "temperature, and by the sun through windows from the cooling load factor and the shading, after "
            "clause 7.2.7 of GB 50736."
        ),
        keywords=(
            "cooling load calculation",
            "cooling load temperature wall roof",
            "solar cooling load window",
            "cooling load factor",
            "shading of windows cooling load",
            "空调冷负荷",
            "逐时冷负荷",
            "外墙冷负荷",
            "太阳辐射冷负荷",
            "冷负荷系数法",
            "外窗冷负荷",
        ),
        inputs=(
            Param(
                "parts",
                "Walls, roofs and window panes, for the heat that passes by temperature.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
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
                        "load_temperature",
                        "Cooling load temperature of the part at this hour, from annex H of the code or a program.",
                        unit="degC",
                        symbol="t_wl",
                        hard_min=-20.0,
                        hard_max=100.0,
                    ),
                ),
            ),
            Param(
                "windows",
                "Windows, for the sun.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
                fields=(
                    Param(
                        "glass_area",
                        "Net area of the glass.",
                        unit="m**2",
                        symbol="F_c",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "peak_gain",
                        "Largest solar gain through standard glass for direction and place (D_J,max).",
                        unit="W/m**2",
                        symbol="D_j",
                        hard_min=0.0,
                    ),
                    Param(
                        "load_factor",
                        "Cooling load factor of the sun at this hour.",
                        symbol="C_cl",
                        hard_min=0.0,
                        hard_max=1.5,
                    ),
                    Param(
                        "outer_shade",
                        "Factor for shades outdoors, 1 without.",
                        symbol="C_w",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                    Param(
                        "inner_shade",
                        "Factor for blinds and curtains, 1 without.",
                        symbol="C_n",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                    Param(
                        "glass_factor",
                        "Factor of the glass against 3 mm clear glass.",
                        symbol="C_s",
                        hard_min=0.0,
                        hard_max=1.5,
                    ),
                ),
            ),
            Param(
                "room_temperature",
                "Design temperature of the room in summer.",
                unit="degC",
                symbol="t_n",
                hard_min=0.0,
                hard_max=45.0,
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
            Output("load", "Cooling load of the envelope at this hour.", "W", "Q_c"),
            Output("transmission", "Part by the difference of temperature.", "W", "Q_t"),
            Output("solar", "Part by the sun through windows.", "W", "Q_s"),
            Output("solar_share", "Share of the sun.", "1", "x_s"),
            Output("mean_shading", "Mean shading of the windows, weighted with their gain.", "1", "C_z"),
            Output("load_per_area", "Load per floor area.", "W/m**2", "q_f"),
        ),
        formulas=(
            "Q_t = Σ K·F·(t_wl − t_n)",
            "Q_s = Σ C_cl·C_w·C_n·C_s·D_j·F_c",
            "Q_c = Q_t + Q_s, x_s = Q_s/Q_c",
            "C_z = Σ C_w·C_n·C_s·D_j·F_c/Σ D_j·F_c",
            "q_f = Q_c/A_f",
        ),
        assumptions=(
            (
                "The cooling load temperatures and factors belong to the hour, the direction, the place and the mass "
                "of the building."
            ),
        ),
        limitations=(
            "The tables of annex H are not included.",
            (
                "The peak comes at another hour for each direction: repeat the hours and add them with "
                "mechanical/N-2109."
            ),
            "Persons, light and machines come on top: mechanical/N-2104.",
        ),
        sources=(GB_50736_LOADS,),
        related=(
            "mechanical/N-2104",
            "mechanical/N-2106",
            "mechanical/N-2109",
            "mechanical/H-7204",
        ),
        formula=_formula,
    )
)
