"""mechanical/G-6506 — beam-line method with a non-linear (three-parameter) connection curve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6506"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

MECHANICS = Source(
    title="Beam-line method for semi-rigid connections (Batho & Rowan; structural analysis texts) with the "
    "three-parameter power model of the connection moment-rotation curve (Kishi & Chen, 1990; Chen & Lui, "
    "Stability Design of Steel Frames)",
    license_status="cited_only",
    note="The beam line is exact beam theory for a symmetrically loaded prismatic beam: "
    "M = M_F − (2·E·I/L)·θ. The connection curve M = S_i·θ/[1 + (θ/θ_0)^n]^(1/n) with θ_0 = M_u/S_i is "
    "written from memory of the published model and was not re-read against the paper; the three "
    "parameters themselves are inputs.",
)


def connection_moment(theta: float, stiffness: float, ultimate: float, shape: float) -> float:
    """Three-parameter power model; theta in radians, result in the units of ultimate."""
    if theta <= 0.0:
        return 0.0
    x = theta * stiffness / ultimate
    # written to stay finite for large shape parameters
    if x <= 1.0:
        return stiffness * theta / (1.0 + x**shape) ** (1.0 / shape)
    return ultimate / (1.0 + x ** (-shape)) ** (1.0 / shape)


def intersect(fixed_end: float, beam_stiffness: float, stiffness: float, ultimate: float, shape: float) -> float:
    """Rotation (rad) at which the connection curve meets the beam line M = fixed_end − beam_stiffness·θ."""
    low, high = 0.0, fixed_end / beam_stiffness
    for _ in range(200):
        mid = 0.5 * (low + high)
        if connection_moment(mid, stiffness, ultimate, shape) > fixed_end - beam_stiffness * mid:
            high = mid
        else:
            low = mid
    return 0.5 * (low + high)


def _formula(v, ctx):
    span = v["span"] * 1.0e3
    ei = v["elastic_modulus"] * v["moment_of_inertia"]
    w = v["uniform_load"]  # kN/m = N/mm
    p = v["point_load"] * 1.0e3
    if w == 0.0 and p == 0.0:
        raise CalcError(
            "invalid_value",
            "Both loads are zero.",
            hint="Give a uniform load, a point load at midspan, or both.",
        )
    stiffness = v["initial_stiffness"] * 1.0e6  # N*mm per radian
    ultimate = v["ultimate_moment"] * 1.0e6
    shape = v["shape_parameter"]
    fixed_end = w * span**2 / 12.0 + p * span / 8.0
    simple = w * span**2 / 8.0 + p * span / 4.0
    beam_stiffness = 2.0 * ei / span
    theta = intersect(fixed_end, beam_stiffness, stiffness, ultimate, shape)
    end = fixed_end - beam_stiffness * theta
    linear = fixed_end * stiffness / (stiffness + beam_stiffness)
    if end > 0.9 * ultimate:
        ctx.warn(
            "near_ultimate_moment",
            f"The connection moment is {end / ultimate:.2f} of its ultimate moment. The connection is close "
            "to its capacity and its rotation is large; check the rotation capacity and the design resistance.",
        )
    return {
        "end_moment": end / 1.0e6,
        "end_rotation": math.degrees(theta),
        "midspan_moment": (simple - end) / 1.0e6,
        "secant_stiffness": end / theta / 1.0e6,
        "fixity_factor": end / fixed_end,
        "moment_ratio": end / ultimate,
        "linear_end_moment": linear / 1.0e6,
        "fixed_end_moment": fixed_end / 1.0e6,
        "simple_rotation": math.degrees(fixed_end / beam_stiffness),
        "simple_moment": simple / 1.0e6,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam-line method with a non-linear connection curve",
        version="1.0.0",
        summary=(
            "End moment and rotation of a beam with identical semi-rigid connections at both ends, found "
            "where the beam line meets a non-linear connection moment-rotation curve described by its "
            "initial stiffness, ultimate moment and shape parameter. Returns the midspan moment, the secant "
            "stiffness at the working point and the end moment that a linear spring of the initial "
            "stiffness would give."
        ),
        keywords=(
            "beam line method",
            "semi-rigid connection",
            "moment rotation curve",
            "three-parameter power model",
            "Kishi Chen",
            "secant stiffness",
            "partially restrained connection",
            "梁线法",
            "半刚性节点",
            "弯矩转角曲线",
            "三参数幂函数模型",
            "割线刚度",
        ),
        inputs=(
            Param("span", "Span between the connections.", unit="m", symbol="L", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
            Param("moment_of_inertia", "Second moment of area of the beam.", unit="mm**4", symbol="I", **_POS),
            Param(
                "initial_stiffness",
                "Initial rotational stiffness of each connection, moment per radian.",
                unit="kN*m",
                symbol="S_i",
                **_POS,
            ),
            Param(
                "ultimate_moment",
                "Ultimate moment of the connection, the plateau of its moment-rotation curve.",
                unit="kN*m",
                symbol="M_u",
                **_POS,
            ),
            Param(
                "shape_parameter",
                "Shape parameter of the power model. Larger values give a sharper knee; from tests or "
                "published fits for the connection type.",
                unit="1",
                symbol="n",
                hard_min=0.1,
                hard_max=50.0,
            ),
            Param(
                "uniform_load",
                "Uniform load over the whole span.",
                unit="kN/m",
                symbol="w",
                hard_min=0.0,
                default=0.0,
                default_reason="No uniform load.",
            ),
            Param(
                "point_load",
                "Point load at midspan.",
                unit="kN",
                symbol="P",
                hard_min=0.0,
                default=0.0,
                default_reason="No point load.",
            ),
        ),
        outputs=(
            Output("end_moment", "Hogging moment at each connection.", "kN*m", "M_e"),
            Output("end_rotation", "Rotation of the connection.", "deg", "θ"),
            Output("midspan_moment", "Sagging moment at midspan.", "kN*m", "M_m"),
            Output("secant_stiffness", "Connection moment over rotation at the working point.", "kN*m", "S_s"),
            Output("fixity_factor", "End moment over the fixed-end moment.", "1", "r"),
            Output("moment_ratio", "End moment over the ultimate moment of the connection.", "1", "M_e/M_u"),
            Output(
                "linear_end_moment",
                "End moment if the connection kept its initial stiffness.",
                "kN*m",
                "M_lin",
                intermediate=True,
            ),
            Output("fixed_end_moment", "End moment with fully fixed ends.", "kN*m", "M_F", intermediate=True),
            Output("simple_rotation", "End rotation of the simply supported beam.", "deg", "θ_s", intermediate=True),
            Output("simple_moment", "Midspan moment of the simply supported beam.", "kN*m", "M_0", intermediate=True),
        ),
        formulas=(
            "beam line: M = M_F − (2·E·I/L)·θ",
            "M_F = w·L²/12 + P·L/8",
            "connection: M = S_i·θ/[1 + (θ/θ_0)ⁿ]^(1/n)",
            "θ_0 = M_u/S_i",
            "M_m = w·L²/8 + P·L/4 − M_e",
            "S_s = M_e/θ",
        ),
        assumptions=(
            "Both connections follow the same curve and are loaded monotonically; the supports themselves "
            "do not rotate.",
            "The beam is prismatic and elastic, and the loading is symmetric.",
            "Stiffnesses are entered in kN·m and mean kN·m per radian.",
        ),
        limitations=(
            "The three curve parameters must come from tests or a published fit for the connection; none are built in.",
            "Unloading, cyclic behaviour, unsymmetric loading and flexible columns are not covered.",
            "The ultimate moment here is a curve parameter, not a design resistance.",
            "The form of the power model is written from memory of the published literature.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-3609", "mechanical/G-3601"),
        formula=_formula,
    )
)
