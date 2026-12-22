"""mechanical/F-4502 — switching time of a two-way cartridge valve from its orifice."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS
from ._oil import SHARP_EDGE_CD, UFL_ORIFICE, positive

CALC_ID = "mechanical/F-4502"


def _formula(v, ctx):
    tank, cover, pilot = v["tank_pressure"], v["cover_pressure"], v["pilot_pressure"]
    if not tank < cover < pilot:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressure under the cover must lie between that of the tank and that of the pilot line. "
            "No result is returned.",
            hint="mechanical/F-4501 gives the pressure under the cover at which the poppet floats.",
        )
    volume = v["pilot_area"] * v["stroke"] / 10.0
    bore = v["orifice_diameter"]
    area = math.pi * bore**2 / 4.0

    def flow(drop: float) -> float:
        return 0.06 * v["discharge_coefficient"] * area * math.sqrt(2.0e5 * drop / v["density"])

    delay, out = v["pilot_valve_time"], {"pilot_volume": volume}
    wanted = v["wanted_time"]
    if wanted is not None and wanted <= delay:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pilot valve alone needs {delay:g} ms. No result is returned.",
            hint="Ask for a longer time or take a faster pilot valve.",
        )
    for name, drop in (("closing", pilot - cover), ("opening", cover - tank)):
        rate = flow(drop)
        run = 60.0 * volume / rate
        out[f"{name}_flow"] = rate
        out[f"{name}_time"] = run + delay
        out[f"{name}_speed"] = v["stroke"] / run
        if wanted is not None:
            out[f"{name}_orifice"] = bore * math.sqrt(run / (wanted - delay))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two-way cartridge valve: switching time and orifice in the cover",
        version="1.0.0",
        summary=(
            "Time a two-way cartridge valve needs to open and to close from the volume its poppet moves under the "
            "cover and the flow through the orifice in the pilot line, and the orifice size for a wanted time."
        ),
        keywords=(
            "cartridge valve switching time",
            "logic valve orifice size",
            "pilot orifice cover plate",
            "slip-in cartridge closing time",
            "poppet opening time orifice",
            "插装阀 开关时间",
            "控制盖板 阻尼孔",
            "插装阀 关闭时间",
            "阻尼塞 选择",
            "先导油 阻尼孔 直径",
        ),
        inputs=(
            positive("pilot_area", "Area of the poppet under the cover.", "cm**2", "A_X"),
            positive("stroke", "Stroke of the poppet.", "mm", "s"),
            positive(
                "orifice_diameter",
                "Diameter of the orifice in the pilot line.",
                "mm",
                "d",
                soft_min=0.4,
                soft_max=5.0,
                range_reason="smaller orifices clog; larger ones hardly slow the poppet",
            ),
            positive(
                "pilot_pressure",
                "Gauge pressure of the pilot supply that closes the valve.",
                "bar",
                "p_p",
                soft_max=700.0,
                range_reason="common hydraulic systems work below about 700 bar",
            ),
            positive(
                "cover_pressure",
                "Gauge pressure under the cover while the poppet moves, see mechanical/F-4501.",
                "bar",
                "p_c",
            ),
            Param(
                "tank_pressure",
                "Gauge pressure in the line the pilot oil drains to.",
                unit="bar",
                symbol="p_T",
                required=False,
                default=0.0,
                default_reason="free drain to the tank",
                hard_min=0.0,
            ),
            Param(
                "pilot_valve_time",
                "Switching time of the pilot valve itself.",
                unit="ms",
                symbol="t_p",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            positive("wanted_time", "Time wanted, to size an orifice for each direction.", "ms", "t_s", required=False),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the orifice.",
                symbol="C_d",
                required=False,
                default=SHARP_EDGE_CD,
                default_reason="sharp edge in turbulent flow",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("closing_time", "Time to close.", "ms", "t_c"),
            Output("opening_time", "Time to open.", "ms", "t_o"),
            Output("pilot_volume", "Oil moved under the cover in one stroke.", "cm**3", "V_x"),
            Output("closing_flow", "Pilot flow while the valve closes.", "L/min", "Q_c"),
            Output("opening_flow", "Pilot flow while the valve opens.", "L/min", "Q_o"),
            Output("closing_speed", "Speed of the poppet while it closes.", "m/s", "v_c"),
            Output("opening_speed", "Speed of the poppet while it opens.", "m/s", "v_o"),
            Output("closing_orifice", "Orifice that closes the valve in the wanted time.", "mm", "d_c"),
            Output("opening_orifice", "Orifice that opens the valve in the wanted time.", "mm", "d_o"),
        ),
        formulas=(
            "V_x = A_X·s",
            "Q_c = C_d·(π·d²/4)·√(2·(p_p − p_c)/ρ)",
            "Q_o = C_d·(π·d²/4)·√(2·(p_c − p_T)/ρ)",
            "t_c = V_x/Q_c + t_p, t_o = V_x/Q_o + t_p",
            "v_c = s/(t_c − t_p), v_o = s/(t_o − t_p)",
            "d_c = d·√[(t_c − t_p)/(t_s − t_p)], d_o = d·√[(t_o − t_p)/(t_s − t_p)]",
        ),
        assumptions=(
            ("The pressure under the cover stays the same during the stroke."),
            (
                "One orifice carries the whole pilot flow, and the pilot valve and its lines lose no pressure of "
                "their own."
            ),
        ),
        limitations=(
            (
                "The pressure around the poppet changes while it moves, so the time is an estimate. Set the "
                "orifice on the machine."
            ),
            ("A short time makes a pressure peak in the main line, see mechanical/F-8201."),
        ),
        sources=(
            MECHANICS,
            UFL_ORIFICE,
        ),
        related=(
            "mechanical/F-4501",
            "mechanical/F-1401",
            "mechanical/F-8201",
        ),
        formula=_formula,
    )
)
