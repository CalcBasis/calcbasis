"""mechanical/T-7010 — shape tolerances of a rebuilt tank shell (API 653)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import DIAMETER, positive
from ._inservice import FOOT, INCH, INSPECTOR, OTHER_EDITIONS, api653

CALC_ID = "mechanical/T-7010"


def _measured(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=False, hard_min=0.0, hard_max=2000.0)


def _formula(v, ctx):
    d = v["diameter"] / FOOT
    radius = (0.5 if d < 40.0 else 0.75 if d < 150.0 else 1.0 if d < 250.0 else 1.25) * INCH
    if v["radius_height"] > FOOT * (1.0 + 1e-6):
        radius *= 3.0
    limits = {
        "plumbness": min(v["shell_height"] * 1000.0 / 100.0, 5.0 * INCH),
        "radius": radius,
        "peaking": 0.5 * INCH,
        "banding": 1.0 * INCH,
    }
    names = ("plumbness", "radius", "peaking", "banding")
    out = {f"{name}_limit": limits[name] for name in names}
    found = {name: v[f"{name}_error"] / limits[name] for name in names if v[f"{name}_error"] is not None}
    texts = {
        "plumbness": "The shell leans too much.",
        "radius": "The shell is too far out of round.",
        "peaking": "The peaking at a vertical weld is too large.",
        "banding": "The banding at a horizontal weld is too large.",
    }
    for name, ratio in found.items():
        if ratio > 1.0 + 1e-9:
            ctx.warn(f"{name}_exceeded", texts[name])
    if found:
        worst = max(found, key=lambda name: found[name])
        out["utilization"] = 100.0 * found[worst]
        out["governing"] = float(names.index(worst) + 1)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="API 653 tank shell plumbness, roundness, peaking and banding",
        version="1.0.0",
        summary=(
            "Largest lean, radius error, peaking and banding of the shell of a rebuilt storage tank, and the comparison with "
            "the measured values."
        ),
        keywords=(
            "tank shell out of plumb tolerance",
            "tank roundness tolerance",
            "peaking and banding tank",
            "API 653 dimensional tolerances",
            "罐壁垂直度",
            "罐壁圆度",
            "罐壁棱角度",
        ),
        inputs=(
            DIAMETER,
            positive("shell_height", "Height of the shell.", "m", "H_s"),
            Param(
                "radius_height",
                "Height of the radius measurement above the weld of shell and bottom.",
                unit="m",
                symbol="h_r",
                default=0.3048,
                default_reason="1 ft, where the basic tolerance counts",
                hard_min=0.0,
                hard_max=100.0,
            ),
            _measured("plumbness_error", "Measured lean of the top against the bottom.", "e_p"),
            _measured("radius_error", "Measured deviation of the radius, without sign.", "e_r"),
            _measured("peaking_error", "Peaking at a vertical weld with a horizontal board of 914 mm.", "e_v"),
            _measured("banding_error", "Banding at a horizontal weld with a vertical board of 914 mm.", "e_h"),
        ),
        outputs=(
            Output("plumbness_limit", "Largest lean of the shell.", "mm", "e_p,max"),
            Output("radius_limit", "Largest deviation of the radius at this height.", "mm", "e_r,max"),
            Output("peaking_limit", "Largest peaking.", "mm", "e_v,max"),
            Output("banding_limit", "Largest banding.", "mm", "e_h,max"),
            Output("utilization", "Largest ratio of a measured value to its limit.", "percent", "η"),
            Output("governing", "Value with this ratio: 1 = lean, 2 = radius, 3 = peaking, 4 = banding.", "1", "k"),
        ),
        formulas=(
            "e_p,max = min(H_s/100, 127 mm)",
            "e_r,max = 12.7 mm for D < 12.2 m, 19.05 mm for D < 45.7 m, 25.4 mm for D < 76.2 m, 31.75 mm above; three times as "
            "much higher than 0.305 m",
            "e_v,max = 12.7 mm, e_h,max = 25.4 mm",
            "η = max(e/e_max)",
        ),
        assumptions=("The boards are 914 mm (36 in) long; the horizontal one has the outer radius of the tank.",),
        limitations=(
            OTHER_EDITIONS,
            INSPECTOR,
            "Written for rebuilt tanks before the water test. For a tank in service they are a guide, not a limit.",
            "Tanks with an internal floating roof can need closer limits.",
        ),
        sources=(api653("10.5.2 to 10.5.5 and Table 10-2", "Plumbness, radius tolerances, peaking, banding."),),
        related=("mechanical/T-7001", "mechanical/T-7008"),
        formula=_formula,
    )
)
