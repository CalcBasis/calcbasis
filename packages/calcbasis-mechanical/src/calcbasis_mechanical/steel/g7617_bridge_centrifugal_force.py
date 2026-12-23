"""mechanical/G-7617 — centrifugal force of vehicles on curved bridges, AASHTO LRFD 3.6.3 after design example 5 of the FHWA handbook."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7617"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    speed = v["design_speed"] / 3.6
    ratio = v["force_height"] / v["wheel_spacing"]
    slope = v["superelevation"]
    base = speed**2 / (v["gravity"] * v["radius"])
    wheels = {}
    for name, factor in (("strength", v["speed_factor"]), ("fatigue", 1.0)):
        c = factor * base
        # wheel reactions over the axle weight, from moments about the other wheel
        outer = 0.5 - ratio * slope + c * ratio
        wheels[name] = (c, 2.0 * outer, 2.0 * (1.0 - outer))
    c, outer, inner = wheels["strength"]
    if inner < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the inner wheels lift off, so the vehicle would overturn. No result is returned.",
            hint="Check the design speed and the radius.",
        )
    out = {
        "centrifugal_factor": c,
        "outer_wheel_factor": outer,
        "inner_wheel_factor": inner,
        "fatigue_factor": wheels["fatigue"][0],
        "fatigue_outer_factor": wheels["fatigue"][1],
        "fatigue_inner_factor": wheels["fatigue"][2],
    }
    if v["axle_load"] is not None:
        out["radial_force"] = c * v["axle_load"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Centrifugal force and wheel load factors on a curved bridge (AASHTO LRFD)",
        version="1.0.0",
        summary="Share of the truck weight that acts as radial force on a curved bridge, and the factors that raise the outer and lower the inner wheel loads, with superelevation, for strength and fatigue.",
        keywords=(
            "centrifugal force curved bridge AASHTO 3.6.3",
            "unit wheel load factors superelevation",
            "truck radial force design speed radius",
            "curved girder bridge wheel load overturning",
            "弯桥 车辆 离心力 AASHTO",
            "曲线桥 离心力系数 设计车速",
            "超高 轮重系数 曲线梁桥",
        ),
        inputs=(
            Param("design_speed", "Design speed of the road.", unit="km/h", symbol="v", **_POS),
            Param("radius", "Radius of the bridge centreline or of the traffic lane.", unit="m", symbol="R", **_POS),
            Param(
                "superelevation",
                "Cross slope of the deck, up towards the outer side.",
                unit="1",
                symbol="e",
                default=0.0,
                default_reason="Level deck, the safe side for the outer wheels.",
                hard_min=0.0,
                hard_max=0.15,
            ),
            Param(
                "axle_load",
                "Weight whose radial force is wanted: an axle or the whole truck, without dynamic allowance.",
                unit="kN",
                symbol="W",
                required=False,
                **_POS,
            ),
            Param(
                "speed_factor",
                "Factor f for load combinations other than fatigue.",
                unit="1",
                symbol="f",
                default=1.3333333333333333,
                default_reason="AASHTO value of 4/3.",
                **_POS,
            ),
            Param(
                "force_height",
                "Height of the centre of gravity above the deck.",
                unit="m",
                symbol="h",
                default=1.8288,
                default_reason="6 ft.",
                **_POS,
            ),
            Param(
                "wheel_spacing",
                "Distance between the wheel lines.",
                unit="m",
                symbol="s",
                default=1.8288,
                default_reason="6 ft.",
                **_POS,
            ),
            Param(
                "gravity",
                "Acceleration due to gravity.",
                unit="m/s^2",
                symbol="g",
                default=9.81,
                default_reason="Standard value.",
                **_POS,
            ),
        ),
        outputs=(
            Output("centrifugal_factor", "Centrifugal factor for strength and service.", "1", "C"),
            Output("outer_wheel_factor", "Factor on the outer wheel loads.", "1", "F_o"),
            Output("inner_wheel_factor", "Factor on the inner wheel loads.", "1", "F_i"),
            Output("radial_force", "Radial force of the given weight.", "kN", "CF"),
            Output("fatigue_factor", "Centrifugal factor for fatigue.", "1", "C_f"),
            Output("fatigue_outer_factor", "Fatigue factor on the outer wheel loads.", "1", "F_of"),
            Output("fatigue_inner_factor", "Fatigue factor on the inner wheel loads.", "1", "F_if"),
        ),
        formulas=(
            "C = f·v²/(g·R), f = 4/3, for fatigue f = 1",
            "F_o = 2·[0.5 − (h/s)·e + C·h/s]",
            "F_i = 2 − F_o",
            "CF = C·W",
        ),
        assumptions=(
            "The radial force acts at the centre of gravity of the truck, 1.83 m above the deck.",
            "Superelevation acts on the weight only, as in the example.",
            "The lane load takes no centrifugal force, because fast vehicles keep a distance.",
        ),
        limitations=(
            "Check the case without centrifugal force too (factors of 1.0): a vehicle at rest loads the inner girder more.",
            "The bearings and the substructure must take the radial force.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "curved_tub",
                "5.3 (pages 19 to 22)",
                "The example gives C = 0.156, F = 1.212 and 0.788. For fatigue it gives 0.117, 1.134 and 0.866.",
            ),
        ),
        related=(
            "mechanical/G-7615",
            "mechanical/G-7613",
            "mechanical/G-7611",
        ),
        formula=_formula,
    )
)
