"""mechanical/M-3208 — life of the grease in a rolling bearing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-3208"
KHONSARI = Source(
    title="Khonsari, M.; Booser, E. R.: Predicting Oil and Grease Life",
    publisher="Machinery Lubrication, Noria Corporation",
    license_status="method_cited",
    section="Grease Life",
    url="https://www.machinerylubrication.com/Articles/Print/537",
    note="Fresh NLGI 2 industrial greases with lithium, complex soap or polyurea thickener, above 70 °C, moderate load, clean. The time "
    "is that after which 10 % of the bearings have failed. The equation takes log to the base 10.",
)
DN_LIMIT = 300000.0


def _formula(v, ctx):
    bore, outer = v["bore"], v["outer_diameter"]
    if outer <= bore:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outside diameter of the bearing is not larger than its bore.",
            hint="Give bore d and outside diameter D of the bearing.",
        )
    warm = v["temperature"]
    if warm > 150.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {warm:g} °C is above 150 °C.",
            hint="There the life falls faster than the equation says. Use a high temperature grease and the data of its maker.",
        )
    dn = v["speed"] * (bore + outer) / 2.0
    fast = v["speed_factor"] * dn
    counted = max(warm, 70.0)
    level = -2.60 + 2450.0 / (counted + 273.0) - 1e-6 * fast
    life = 10.0**level
    out = {
        "grease_life": life,
        "speed_value": dn,
        "speed_use": 100.0 * fast / DN_LIMIT,
        "speed_loss": 10.0 ** (-1e-6 * fast),
    }
    if warm < 70.0:
        ctx.warn("cool_bearing", "Below 70 °C the equation is not used; the life at 70 °C is given, on the safe side.")
    if fast > DN_LIMIT * (1.0 + 1e-9):
        ctx.warn(
            "speed_limit",
            f"k_f·DN is {fast:.4g}, above the limit of about 300 000 for greases with mineral oil. Use oil or a fast grease.",
        )
    if v["interval_share"] is not None:
        out["relubrication_interval"] = v["interval_share"] * life
    wanted = v["wanted_life"]
    if wanted is not None:
        room = math.log10(wanted) + 2.60 + 1e-6 * fast
        highest = 2450.0 / room - 273.0 if room > 0.0 else 150.0
        if highest >= 70.0:
            out["highest_temperature"] = min(highest, 150.0)
        if life < wanted * (1.0 - 1e-9):
            ctx.warn(
                "grease_too_old", f"The grease lasts {life:.4g} h, less than the {wanted:g} h wanted. Renew it before."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Grease life of a rolling bearing",
        version="1.0.0",
        summary="Life of the grease in a rolling bearing from temperature, size and speed, the relubrication interval as a part of it and the "
        "highest temperature for a wanted life.",
        keywords=(
            "grease life",
            "relubrication interval",
            "bearing grease",
            "greased for life",
            "DN value",
            "regreasing",
            "润滑脂寿命",
            "补脂间隔",
            "加脂周期",
            "轴承润滑脂",
            "换脂周期",
        ),
        inputs=(
            positive("bore", "Bore of the bearing.", "mm", "d"),
            positive("outer_diameter", "Outside diameter of the bearing.", "mm", "D"),
            positive("speed", "Speed of the bearing.", "rpm", "N"),
            Param("temperature", "Temperature of the bearing in service.", unit="degC", symbol="t", hard_min=-40.0),
            Param(
                "speed_factor",
                "Speed factor of the bearing type: 1 for single row deep groove ball bearings, larger for types that work the grease harder.",
                symbol="k_f",
                default=1.0,
                default_reason="single row deep groove ball bearing",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "interval_share",
                "Part of the grease life after which new grease is added.",
                symbol="c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                range_reason="new grease has to come before the old one fails",
            ),
            optional("wanted_life", "Wanted life without new grease.", "h", "L_w"),
        ),
        outputs=(
            Output("grease_life", "Time after which 10 % of the bearings have failed for lack of grease.", "h", "L_G"),
            Output("relubrication_interval", "Time between two greasings.", "h", "t_f"),
            Output("highest_temperature", "Highest temperature for the wanted life, at most 150 °C.", "degC", "t_max"),
            Output("speed_value", "Speed times mean diameter, mm/min.", "1", "DN"),
            Output("speed_use", "Speed value over the limit of 300 000.", "percent", "u"),
            Output("speed_loss", "Part of the life that is left by the speed.", "1", "f_N"),
        ),
        formulas=(
            "DN = N·(d + D)/2, u = k_f·DN/300000, f_N = 10^(−10⁻⁶·k_f·DN)",
            "log L_G = −2.60 + 2450/(t + 273) − 10⁻⁶·k_f·DN, t ≥ 70 °C",
            "t_f = c·L_G",
            "t_max = 2450/(log L_w + 2.60 + 10⁻⁶·k_f·DN) − 273",
        ),
        assumptions=(
            "Fresh NLGI 2 grease with lithium, complex soap or polyurea thickener, moderate load, no dirt or water.",
            "Below 70 °C the life at 70 °C is used.",
        ),
        limitations=(
            "Heavy load, vibration, water, dirt and a vertical shaft shorten the life; the source lowers the speed limit by 25 to 50 % for "
            "vertical shafts and by 35 % for silicone greases.",
            "The life of the steel, mechanical/M-3101, is a separate limit.",
            "Bearing makers give charts for their own greases; use them where you have them.",
        ),
        sources=(KHONSARI,),
        related=("mechanical/M-3101", "mechanical/M-3201", "mechanical/M-3103"),
        formula=_formula,
    )
)
