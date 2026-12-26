"""mechanical/N-4210 — vent or exhaust of a smoke zone."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NBS_141, missing
from ._smoke import AIR, COEFFICIENT, gap_flow

CALC_ID = "mechanical/N-4210"


def _formula(v, ctx):
    building, gaps, vent, wanted = v["building_pressure"], v["enclosure_area"], v["vent_area"], v["wanted_pressure"]
    if vent is None and wanted is None:
        raise missing(CALC_ID, "neither a vent area nor a wanted pressure is given.", "Give one of them or both.")
    out = {}
    if vent is not None:
        share = 1.0 / (1.0 + (gaps / vent) ** 2)
        reached = share * building
        out["pressure_share"], out["zone_pressure"] = share, reached
        out["air_flow"] = 3600.0 * gap_flow(v["flow_coefficient"], gaps, reached, v["air_density"])
        if wanted is not None and reached < wanted * (1.0 - 1e-9):
            ctx.warn("vent_too_small", "The vents do not reach the wanted pressure.")
    if wanted is not None:
        out["exhaust_flow"] = 3600.0 * gap_flow(v["flow_coefficient"], gaps, wanted, v["air_density"])
        if wanted < building:
            out["needed_vent_area"] = gaps * math.sqrt(wanted / (building - wanted))
        elif vent is None:
            ctx.warn("fan_needed", "A vent cannot give more than the building pressure. This takes an exhaust fan.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Smoke zone with a wall vent or exhaust: pressures and flows (NBS Handbook 141)",
        version="1.0.0",
        summary=(
            "Pressure between the storey on fire and the pressurised storeys around it when the fire storey is "
            "vented through its outer wall, the vent area that a wanted pressure needs, and the exhaust that "
            "gives the same pressure by a fan."
        ),
        keywords=(
            "zoned smoke control",
            "smoke zone venting",
            "exterior wall vent",
            "pressure sandwich",
            "smoke zone exhaust",
            "分区烟气控制",
            "着火层排烟",
            "外墙排烟口",
            "三明治加压",
            "相邻层加压",
        ),
        inputs=(
            Param(
                "building_pressure",
                "Pressure of the storeys around the fire above that outdoors.",
                unit="Pa",
                symbol="Δp_bo",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "enclosure_area",
                "Effective area of the gaps around the smoke zone: floors, shafts and ducts.",
                unit="m**2",
                symbol="A_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vent_area",
                "Area of the vents in the outer wall.",
                unit="m**2",
                symbol="A_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "wanted_pressure",
                "Wanted pressure of the storeys around the fire above that of the fire storey.",
                unit="Pa",
                symbol="Δp_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            COEFFICIENT,
            AIR,
        ),
        outputs=(
            Output(
                "zone_pressure",
                "Pressure of the storeys around above that of the fire storey, with the vent.",
                "Pa",
                "Δp_bf",
            ),
            Output("pressure_share", "Share of the building pressure across the edge of the zone.", "1", "x_p"),
            Output("air_flow", "Air that flows into the smoke zone and out of the vent.", "m**3/h", "L_v"),
            Output("needed_vent_area", "Vent area for the wanted pressure.", "m**2", "A_n"),
            Output(
                "exhaust_flow",
                "Exhaust fan for the wanted pressure without a vent, in a tight outer wall.",
                "m**3/h",
                "L_x",
            ),
        ),
        formulas=(
            "x_p = (A_v/A_e)²/[1 + (A_v/A_e)²]",
            "Δp_bf = x_p·Δp_bo",
            "L_v = 3600·C·A_e·√(2·Δp_bf/ρ)",
            "A_n = A_e·[Δp_w/(Δp_bo − Δp_w)]^(1/2)",
            "L_x = 3600·C·A_e·√(2·Δp_w/ρ)",
        ),
        assumptions=(
            (
                "Supply and exhaust of the fire storey are off when it is vented. All other storeys have the same "
                "pressure."
            ),
            "The air has one temperature. Hot gases need larger vents.",
        ),
        limitations=(
            (
                "A vent three times as large as the gaps already gives 90 % of the building pressure. More area "
                "brings little."
            ),
            "Spread the vents over all outer walls because of the wind.",
            (
                "An exhaust fan alone fails when a window breaks. It must stand the temperature of the smoke, and the "
                "expansion of the gases adds to its flow: see mechanical/N-4208."
            ),
            "The handbook is from 1983. The current NFPA 92 has to be bought and was not compared.",
        ),
        sources=(NBS_141,),
        related=(
            "mechanical/N-4205",
            "mechanical/N-4206",
            "mechanical/N-4208",
        ),
        formula=_formula,
    )
)
