"""mechanical/C-1413 — Minimum steel and bar spacing of footings by code."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import CODES, YIELD_STRENGTH, aci318, check_range, en1992, hk_concrete, is456, slab_minimum_steel
from ._codes import SCOPE_CODES as SCOPE
from ._gb import gb50007, positive

CALC_ID = "mechanical/C-1413"

_CODES = ("gb50007", *CODES)


def _formula(v, ctx):
    code, f, fy, h = v["code"], v["concrete_strength"], v["yield_strength"], v["height"]
    d = v["effective_depth"]
    if d >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be less than height.",
            hint="Take off the cover and half a bar.",
        )
    if code == "gb50007":
        least, main, second, size, share = 0.0015 * 1000.0 * h, 200.0, 300.0, 10.0, 15.0
    else:
        if f is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this code needs concrete_strength.",
                hint="Cube strength for IS 456 and Hong Kong, cylinder strength for EN 1992 and ACI 318.",
            )
        check_range(code, f, fy, CALC_ID)
        least = slab_minimum_steel(code, f, fy, 1000.0, d, h)
        if code == "aci318_95":
            main, second, size, share = min(3.0 * h, 457.2), min(5.0 * h, 457.2), None, None
        elif code == "is456":
            main, second, size, share = min(3.0 * d, 300.0), min(5.0 * d, 450.0), None, None
            if h > 1000.0:
                ctx.warn(
                    "thick_footing",
                    "Above a thickness of 1 m, 34.5.2 asks for 360 mm² per metre in each direction on each face.",
                )
        else:
            main, second, size, share = (
                min(3.0 * h, 400.0),
                min(3.5 * h, 450.0),
                8.0 if code == "en1992" else None,
                20.0,
            )
    result = {"minimum_steel": least, "steel_ratio": least / (10.0 * h), "main_spacing": main, "second_spacing": second}
    if size is not None:
        result["bar_size"] = size
    if share is not None:
        result["second_share"] = share
    bar = v["bar_diameter"]
    if bar is not None:
        one = math.pi * bar**2 / 4.0
        needed = max(least, v["needed_steel"])
        result["bar_spacing"] = spacing = min(1000.0 * one / needed, main)
        if size is not None and bar < size * (1.0 - 1e-9):
            ctx.warn("thin_bars", f"This code asks for bars of at least {size:g} mm.")
        if code == "gb50007" and spacing < 100.0 * (1.0 - 1e-9):
            ctx.warn("bars_too_close", "GB 50007 does not want footing bars closer than 100 mm. Use thicker bars.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Minimum steel and bar spacing of footings by code",
        version="1.0.0",
        summary="Smallest reinforcement, largest bar spacing and smallest bar size of a footing slab to GB 50007, EN 1992-1-1, ACI 318-95, IS 456 and the Hong Kong code.",
        keywords=(
            "minimum reinforcement",
            "maximum bar spacing",
            "footing slab",
            "temperature steel",
            "基础最小配筋率",
            "钢筋最大间距",
            "最小直径",
            "分布钢筋",
            "GB 50007",
        ),
        inputs=(
            Param(
                "code", "Code to follow.", kind="choice", choices=("gb50007", "en1992", "aci318_95", "is456", "hk2013")
            ),
            positive("height", "Thickness of the footing.", "mm", "h"),
            positive("effective_depth", "Effective depth of the bars.", "mm", "d"),
            YIELD_STRENGTH,
            positive(
                "concrete_strength",
                "Characteristic strength of the concrete, on cylinders for EN 1992 and ACI 318, on cubes for IS 456 and Hong Kong. GB 50007 does not need it.",
                "MPa",
                "f_ck",
                False,
            ),
            positive("bar_diameter", "Diameter of the bars, to get their spacing.", "mm", "φ", False),
            Param(
                "needed_steel",
                "Steel that the moment needs, per metre.",
                unit="mm**2",
                symbol="A_m",
                default=0.0,
                default_reason="only the smallest steel is asked for",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("minimum_steel", "Smallest steel per metre of width, one direction.", "mm**2", "A_min"),
            Output("steel_ratio", "The same over the whole section.", "percent", "ρ_min"),
            Output("main_spacing", "Largest spacing of the main bars.", "mm", "s_max"),
            Output("second_spacing", "Largest spacing of the bars across them.", "mm", "s_max2"),
            Output("bar_size", "Smallest diameter of the main bars, if the code gives one.", "mm", "φ_min"),
            Output("second_share", "Bars across a one-way slab, as a share of the main bars.", "percent", "r_2"),
            Output("bar_spacing", "Spacing of the given bars for A_m or A_min.", "mm", "s"),
        ),
        formulas=(
            "GB: A_min = 0.0015·b·h, s_max = 200, s_max2 = 300, φ_min = 10 mm, r_2 = 15 %",
            "EN: A_min = max(0.26·f_ctm/f_yk, 0.0013)·b·d, s_max = min(3·h, 400 mm)",
            "ACI: A_min = 0.0018·b·h (414 MPa), 0.0020·b·h (weaker), s_max = min(3·h, 18 in)",
            "IS: A_min = 0.0012·b·h, plain bars 0.0015·b·h, s_max = min(3·d, 300 mm)",
            "HK: A_min = 0.0013·b·h (500), 0.0024·b·h (250), times 40·f^(2/3)/f_yk ≥ 1",
            "s_max2 = 3.5·h, 450 mm (EN, HK), 5·h, 18 in (ACI), 5·d, 450 mm (IS)",
            "s = min(1000·π·φ²/4/max(A_m, A_min), s_max)",
        ),
        assumptions=(
            "The width b is 1000 mm.",
            "The footing is a slab of even thickness.",
            "The bars lie on one face.",
        ),
        limitations=(
            SCOPE,
            "Crack width control can ask for closer bars.",
            "Near large loads EN 1992 and the Hong Kong code want main bars at most 2·h or 250 mm apart.",
            "For a stepped or sloped footing GB 50007 uses an equal rectangle, see mechanical/C-4104.",
        ),
        sources=(
            gb50007("8.2.1", "Smallest steel, bar size and spacing."),
            en1992("9.2.1.1, 9.3.1.1 and 9.8.2.1", "Smallest steel and spacing in slabs."),
            aci318("7.6.5, 7.12 and 10.5.4", "Smallest steel of footings."),
            is456("26.3.3, 26.5.2.1 and 34.5", "Smallest steel and spacing."),
            hk_concrete("9.3.1.1", "Smallest steel and spacing in slabs."),
        ),
        related=(
            "mechanical/C-4104",
            "mechanical/C-1405",
            "mechanical/C-4203",
            "mechanical/C-4303",
        ),
        formula=_formula,
    )
)
