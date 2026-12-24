"""mechanical/M-4410 — viscosity grade of the oil for an enclosed gear drive."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil_grade import GRADES, ISO_VG, nearest
from ._strength import need, optional

CALC_ID = "mechanical/M-4410"
ERRICHELLO = Source(
    title="R. Errichello, The Lubrication of Gears, Part III, Gear Technology, July/August 1991",
    publisher="Randall Publishing",
    license_status="method_cited",
    section="Selecting gear lubricant viscosity, equations 1 to 3, pages 15 to 19",
    url="https://ik.imagekit.io/agmamedia/gt/issues/0791x/errichello.pdf",
    note="Read on 2026-12-23: the empirical viscosity equation, the pour point rule and the two case histories.",
)
NORIA = Source(
    title="Lubrication Selection for Enclosed Gear Drives",
    publisher="Machinery Lubrication (Noria)",
    license_status="method_cited",
    url="https://machinerylubrication.com/Articles/Print/707?id=707",
    note="Read on 2026-12-23: one or two grades more for a hot place or hot oil, and the limit of 90 °C.",
)
FOOT_PER_MINUTE = 0.3048 / 60.0  # m/s


def _formula(v, ctx):
    line = v["pitch_line_speed"]
    if line is None:
        need(CALC_ID, v, "the pitch line speed", "pitch_diameter", "pinion_speed")
        line = math.pi * v["pitch_diameter"] * v["pinion_speed"] / 60000.0
    elif v["pitch_diameter"] is not None or v["pinion_speed"] is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: pitch_line_speed is given together with pitch_diameter or pinion_speed.",
            hint="Give pitch_line_speed, or pitch_diameter and pinion_speed.",
        )
    needed = 7000.0 / math.sqrt(line / FOOT_PER_MINUTE)
    if not GRADES[0] <= needed <= 1.2 * GRADES[-1]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {needed:.4g} mm²/s at 40 °C lies outside the oil grades VG 2 to VG 3200.",
            hint="Very slow gears run with an adhesive lubricant or grease. Check the pitch line speed.",
        )
    place = nearest(needed)
    oil, ambient = v["cooled_oil_temperature"], v["ambient_temperature"]
    if oil is not None:
        steps = (oil > 65.0) + (oil > 85.0)
        if oil > 90.0:
            ctx.warn("hot_oil", "The oil is above 90 °C. Use a larger cooler.")
    else:
        steps = (ambient > 35.0) + (ambient > 50.0)
    out = {
        "viscosity_40": needed,
        "base_grade": float(GRADES[place]),
        "viscosity_grade": float(GRADES[min(place + steps, len(GRADES) - 1)]),
        "grade_steps": float(steps),
        "pitch_line_speed_result": line,
    }
    if v["start_temperature"] is not None:
        out["pour_point"] = v["start_temperature"] - 5.0
    if line > 5000.0 * FOOT_PER_MINUTE * (1.0 + 1e-9):
        ctx.warn(
            "high_speed",
            "Above 25.4 m/s the drive is a high-speed drive. The oil often also serves the bearings; follow the gear maker.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Oil viscosity for a gear drive",
        version="1.0.0",
        summary="Viscosity at 40 °C and ISO VG grade that the oil of an enclosed gear drive needs, from the pitch line speed, with "
        "a thicker grade for a hot place and the pour point for a cold start.",
        keywords=(
            "gear oil viscosity",
            "gear lubricant selection",
            "ISO VG gearbox",
            "gear oil grade",
            "pitch line velocity viscosity",
            "gearbox oil pour point",
            "DIN 51509",
            "AGMA 9005",
            "齿轮油粘度",
            "齿轮油牌号选择",
            "齿轮箱润滑油",
            "节圆线速度 粘度",
            "倾点",
        ),
        inputs=(
            optional("pitch_diameter", "Operating pitch diameter of the pinion.", "mm", "d"),
            optional("pinion_speed", "Speed of the pinion.", "rpm", "n"),
            optional("pitch_line_speed", "Pitch line speed, if you have it already.", "m/s", "v"),
            Param(
                "ambient_temperature",
                "Highest temperature around the drive.",
                unit="degC",
                symbol="T_a",
                default=25.0,
                default_reason="normal room",
                hard_min=-60.0,
                hard_max=80.0,
            ),
            Param(
                "cooled_oil_temperature",
                "Oil temperature, only for a drive with an oil cooler. It then replaces the ambient temperature.",
                unit="degC",
                symbol="T_o",
                required=False,
                hard_min=-60.0,
                hard_max=150.0,
            ),
            Param(
                "start_temperature",
                "Lowest temperature at a start, for the pour point.",
                unit="degC",
                symbol="T_s",
                required=False,
                hard_min=-60.0,
                hard_max=80.0,
            ),
        ),
        outputs=(
            Output("viscosity_grade", "Viscosity grade of the oil (ISO VG).", "1", "VG"),
            Output("viscosity_40", "Viscosity at 40 °C from the pitch line speed.", "mm**2/s", "ν_40"),
            Output("base_grade", "Grade nearest to this viscosity, before the steps for heat.", "1", "VG_0"),
            Output("pour_point", "Highest pour point that the oil may have.", "degC", "T_p"),
            Output("grade_steps", "Number of grades added for heat.", "1", "z", True),
            Output("pitch_line_speed_result", "Pitch line speed.", "m/s", "v_t", True),
        ),
        formulas=(
            "v = π·d·n/60000",
            "ν_40 = 7000/√V, V in ft/min, 1 ft/min = 0.00508 m/s; VG_0 is the ISO VG nearest in ratio",
            "without cooler: one grade more above 35 °C around the drive, two above 50 °C",
            "with cooler: one grade more above 65 °C oil temperature, two above 85 °C",
            "T_p = T_s − 5 K",
        ),
        assumptions=(
            "Enclosed spur, helical or bevel gears with a mineral oil in a bath or a spray.",
            "In a drive with more stages, run it for each stage. The slowest one asks for the thickest oil.",
        ),
        limitations=(
            "The equation is empirical and knows only the speed. For heavy loads or a critical drive check the oil film with "
            "M-4404.",
            "Worm gears have much more sliding. They usually need VG 460 or 680 with fatty additives.",
            "Hypoid gears and slow, heavily loaded gears need anti-scuff (EP) additives as well.",
            "The oil on the name plate of the drive always goes first.",
        ),
        sources=(ERRICHELLO, NORIA, ISO_VG),
        related=("mechanical/M-4404", "mechanical/M-4411", "mechanical/F-1103"),
        formula=_formula,
    )
)
