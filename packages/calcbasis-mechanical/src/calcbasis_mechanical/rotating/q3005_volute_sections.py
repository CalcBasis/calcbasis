"""mechanical/Q-3005 — sections of a volute casing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, VORTEX, scope_error

CALC_ID = "mechanical/Q-3005"


def _formula(v, ctx):
    vortex, round_one = v["method"] == "constant_swirl_moment", v["section"] == "circle"
    wanted, other = ("swirl_moment", "throat_velocity") if vortex else ("throat_velocity", "swirl_moment")
    if v[wanted] is None or v[other] is not None:
        raise CalcError(
            "missing_input" if v[wanted] is None else "invalid_value",
            f"{CALC_ID}: this method needs {wanted} and no {other}.",
            hint="Choose the method that fits your data.",
        )
    if round_one != (v["width"] is None):
        raise CalcError(
            "invalid_value" if round_one else "missing_input",
            f"{CALC_ID}: the width belongs to sections of constant width.",
            hint="Give it with section = constant_width only.",
        )
    base = v["base_radius"] / 1000.0
    width = None if round_one else v["width"] / 1000.0

    def section(share):
        flow = v["flow"] / 3600.0 * share
        if vortex and round_one:
            x = flow / (2.0 * math.pi * v["swirl_moment"])
            area = math.pi * (x + math.sqrt(2.0 * base * x)) ** 2
        elif vortex:
            power = flow / (v["swirl_moment"] * width)
            if power > 3.0:
                raise scope_error(
                    CALC_ID, "the volute grows beyond twenty times the base circle.", "Take a wider section."
                )
            area = width * base * math.expm1(power)
        else:
            area = flow / v["throat_velocity"]
        return area, 2.0 * math.sqrt(area / math.pi) if round_one else area / width, flow / area

    throat, part = section(1.0), section(v["angle"] / 360.0)
    if throat[1] > 2.0 * base:
        ctx.warn("large_throat", "The throat is larger than the base circle is wide; check flow and swirl.")
    return {
        "throat_area": 1e4 * throat[0],
        "throat_size": 1000.0 * throat[1],
        "throat_velocity_mean": throat[2],
        "section_area": 1e4 * part[0],
        "section_size": 1000.0 * part[1],
        "section_velocity": part[2],
        "largest_radius": 1000.0 * (base + throat[1]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sections of a volute casing",
        version="1.0.0",
        summary="Size of the volute of a pump or fan at any angle from the tongue and at the throat, for round sections or sections of constant width, with constant moment of the swirl or with constant velocity.",
        keywords=(
            "volute design",
            "volute throat area",
            "free vortex volute",
            "constant velocity volute",
            "spiral casing",
            "蜗壳设计",
            "蜗壳截面积",
            "等环量",
            "喉部面积",
            "螺旋形蜗壳",
        ),
        inputs=(
            Param(
                "flow",
                "Design flow, with the leakage that passes the volute.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "method",
                "Rule for the sections: constant moment of the swirl, or constant velocity.",
                kind="choice",
                choices=("constant_swirl_moment", "constant_velocity"),
            ),
            Param(
                "section",
                "Shape of the section: a circle on the base circle, or a constant width.",
                kind="choice",
                choices=("circle", "constant_width"),
                required=False,
                default="circle",
                default_reason="usual for pumps",
            ),
            Param(
                "base_radius",
                "Radius of the base circle on which the sections stand.",
                unit="mm",
                symbol="r_3",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "swirl_moment",
                "Swirl velocity times radius behind the impeller, for the constant moment.",
                unit="m**2/s",
                symbol="K",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "throat_velocity",
                "Mean velocity in all sections, for the constant velocity.",
                unit="m/s",
                symbol="c_3",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the section, for the constant width.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "angle",
                "Angle from the tongue for one section.",
                unit="deg",
                symbol="φ",
                required=False,
                default=180.0,
                default_reason="half of the way round",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=360.0,
            ),
        ),
        outputs=(
            Output("throat_area", "Area of the last section.", "cm**2", "A_th"),
            Output(
                "throat_size",
                "Diameter of the last circle, or its height above the base circle with constant width.",
                "mm",
                "d_th",
            ),
            Output("throat_velocity_mean", "Mean velocity in the throat.", "m/s", "v_th"),
            Output("section_area", "Area at the angle given.", "cm**2", "A_φ"),
            Output("section_size", "Diameter or height at the angle given.", "mm", "d_φ"),
            Output("section_velocity", "Mean velocity at the angle given.", "m/s", "v_φ"),
            Output("largest_radius", "Radius of the outer wall at the throat.", "mm", "R_max"),
        ),
        formulas=(
            "Q_φ = Q·φ/360°",
            "circle, constant K: X = Q_φ/(2·π·K), ρ = X + √(2·r_3·X), A = π·ρ²",
            "width b, constant K: R = r_3·exp[Q_φ/(K·b)], A = b·(R − r_3)",
            "constant velocity: A = Q_φ/c_3",
        ),
        assumptions=(
            "The impeller feeds the volute evenly around its edge.",
            "The tongue has no thickness and the volute starts there from nothing.",
            "Friction in the volute is not counted.",
        ),
        limitations=(
            "The base circle must leave a gap to the impeller; its size comes from experience.",
            "Makers widen the first sections and round the corners; those changes are not covered.",
        ),
        sources=(
            VORTEX,
            BALANCE,
        ),
        related=(
            "mechanical/Q-3002",
            "mechanical/Q-1101",
        ),
        formula=_formula,
    )
)
