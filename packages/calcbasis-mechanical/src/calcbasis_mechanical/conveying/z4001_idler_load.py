"""mechanical/Z-4001 — load on a troughing idler and its bearings."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import G, belt_code, scope_error

CALC_ID = "mechanical/Z-4001"


# upper limit of each range and its factor
HOURS = ((6.0, 0.7), (10.0, 1.0), (16.0, 1.3), (24.0, 1.7))
BELT_SPEEDS = ((1.0, 0.8), (2.0, 0.9), (3.0, 1.0), (4.0, 1.1), (5.0, 1.2))
LUMPS = {
    "unsized": (
        (100, 1.0),
        (150, 1.3),
        (200, 1.7),
        (250, 2.0),
        (300, 2.3),
        (350, 2.7),
        (400, 3.0),
        (450, 3.3),
        (500, 3.7),
        (550, 4.0),
        (600, 4.3),
    ),
    "sized": ((100, 1.3), (150, 1.6), (200, 2.0), (250, 2.3), (300, 2.7)),
}


def _step(table, value):
    return next(factor for limit, factor in table if value <= limit)


def _formula(v, ctx):
    lumps = LUMPS[v["grading"]]
    if v["lump_size"] > lumps[-1][0]:
        raise scope_error(
            CALC_ID,
            f"the table of the code ends at {lumps[-1][0]} mm for this grading.",
            "Ask the maker of the idlers.",
        )
    material, belt = (v[n] * G * v["spacing"] for n in ("line_load", "belt_mass"))
    extra = 1000.0 * v["extra_load"]
    centre = 2.0 * material / 3.0 + belt / 3.0 + extra / 3.0 + v["roller_mass"] * G
    service, speed, lump = _step(HOURS, v["daily_hours"]), _step(BELT_SPEEDS, v["speed"]), _step(lumps, v["lump_size"])
    factor = service * speed * lump
    out = {
        "bearing_load": centre * factor / 2.0,
        "centre_roller_load": centre,
        "set_load": material + belt + extra,
        "application_factor": factor,
        "service_factor": service,
        "speed_factor": speed,
        "lump_factor": lump,
    }
    if v["roller_diameter"] is not None:
        out["roller_speed"] = 60000.0 * v["speed"] / (math.pi * v["roller_diameter"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Load on a troughing idler and its bearings",
        version="1.0.0",
        summary="Static load of an idler set and its centre roller from belt and material, and the load of each bearing with the factors for running hours, belt speed and lump size.",
        keywords=(
            "idler load",
            "roller bearing load",
            "centre roll load",
            "idler selection",
            "application factor",
            "托辊载荷",
            "中间辊载荷",
            "托辊轴承载荷",
            "使用系数",
            "块度系数",
            "托辊选型",
        ),
        inputs=(
            Param("line_load", "Material per metre.", unit="kg/m", symbol="m_G", hard_min=0.0),
            Param(
                "belt_mass",
                "Mass of the belt per metre.",
                unit="kg/m",
                symbol="m_B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing",
                "Spacing of the carrying idlers.",
                unit="m",
                symbol="P_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Speed of the belt.",
                unit="m/s",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param("daily_hours", "Running hours per day.", unit="hour", symbol="h_d", hard_min=0.0, hard_max=24.0),
            Param("lump_size", "Longest side of the largest lump.", unit="mm", symbol="a", hard_min=0.0),
            Param(
                "grading",
                "Unsized: with fines. Sized: screened to about one size.",
                kind="choice",
                choices=("unsized", "sized"),
            ),
            Param(
                "extra_load",
                "Other load on the idler set, for example on a convex curve.",
                unit="kN",
                symbol="F_k",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "roller_mass",
                "Turning mass of the centre roller.",
                unit="kg",
                symbol="m_1",
                required=False,
                default=0.0,
                default_reason="not counted, as in the code",
                hard_min=0.0,
            ),
            Param(
                "roller_diameter",
                "Diameter of the roller, for its speed.",
                unit="mm",
                symbol="D_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("bearing_load", "Load of each bearing of the centre roller with the factors.", "N", "F_eq"),
            Output("centre_roller_load", "Static load on the centre roller.", "N", "F_1"),
            Output("set_load", "Static load on the whole set.", "N", "F_s"),
            Output("application_factor", "Product of the three factors.", "1", "K_1"),
            Output("service_factor", "Factor for the running hours.", "1", "K_s"),
            Output("speed_factor", "Factor for the belt speed.", "1", "K_v"),
            Output("lump_factor", "Factor for the lump size.", "1", "K_L"),
            Output("roller_speed", "Speed of the roller.", "rpm", "n_r"),
        ),
        formulas=(
            "F_1 = (2/3·m_G + 1/3·m_B)·g·P_c + F_k/3 + m_1·g",
            "K_1 = K_s·K_v·K_L, F_eq = F_1·K_1/2",
            "F_s = (m_G + m_B)·g·P_c + F_k, n_r = 60·V/(π·D_r)",
        ),
        assumptions=(
            "Three equal rollers; the centre roller takes two thirds of the material and one third of the belt.",
            "At the limit between two ranges the lower factor holds.",
            "An extra load is shared equally by the three rollers, which is a choice of this page.",
        ),
        limitations=(
            "Misaligned neighbours can load one set with much more than its share.",
            "Idlers under a loading point need a check for the impact of the lumps as well.",
        ),
        sources=(
            belt_code(
                "Annex E, equations 65 and 66, table 28", "Read for the share of the centre roller and the factors."
            ),
        ),
        related=(
            "mechanical/Z-2006",
            "mechanical/Z-3303",
            "mechanical/Z-2106",
            "mechanical/M-3101",
        ),
        formula=_formula,
    )
)
